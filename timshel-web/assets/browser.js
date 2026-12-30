// Host bindings for Blood. Views into linear memory expire after each call.
const objects=[document,window,matchMedia('(prefers-reduced-motion: reduce)')];
// Read motion preferences once per change. Polling .matches from an active
// animation frame can observe a new value before its change event is delivered.
let reduced=objects[2].matches;
const free=[];
const ids=new WeakMap(), frames=new Set(), decoder=new TextDecoder();
let wasm, state;
const painters=new Map();
const movies=new WeakMap();
const pondPoster=document.querySelector('#cover img').src;
let movieRequest, attachedMovie, streamsMovies=false;
async function movieSource(link,signal){
  if(movies.has(link))return movies.get(link);
  const url=link.href;
  let source={url};
  // Decode only the film the visitor actually selects.
  const prefix='data:video/mp4;base64,';
  if(url.startsWith(prefix)){
    const raw=atob(url.slice(prefix.length));
    const bytes=new Uint8Array(raw.length);
    for(let i=0;i<bytes.length;i++)bytes[i]=raw.charCodeAt(i);
    source={bytes};
  }else if(!streamsMovies){
    // A static host may ignore byte ranges. If it sends the entire clip,
    // keep that response as a seekable source so it only downloads once.
    const reply=await fetch(url,{headers:{Range:'bytes=0-0'},signal});
    if(reply.status===206)streamsMovies=true;
    else if(reply.status===200){
      const bytes=await reply.arrayBuffer();
      if(signal.aborted)return;
      source={bytes};
    }else return source;
  }
  movies.set(link,source);
  return source;
}
// WebKit can lose a range while seeking inside a local Blob. Give it all
// the fragments together. Other browsers can use a plain object URL.
function playBuffer(player,bytes,type){
  let media;
  try{
    if(!globalThis.MediaSource?.isTypeSupported(type))return false;
    media=new MediaSource();
    player.srcObject=media;
  }catch{return false}
  media.addEventListener('sourceopen',()=>{
    if(player.srcObject!==media||media.readyState!=='open')return;
    try{
      const buffer=media.addSourceBuffer(type);
      buffer.addEventListener('updateend',()=>{
        if(media.readyState==='open'&&!player.error)media.endOfStream();
      },{once:true});
      buffer.appendBuffer(bytes);
    }catch{if(media.readyState==='open')media.endOfStream('decode')}
  },{once:true});
  return true;
}
const asset=(url,signal)=>fetch(url,{signal}).then(r=>{if(!r.ok)throw Error('Asset unavailable');return r});
// Blood produces complete interleaved stereo effects. Keep device access
// behind the sound button, and discard any pending mix on pause or restart.
function hush(slot,close=true){
  slot.listen=false;
  const output=slot.output;
  if(!output)return;
  for(const voice of output.active)voice.stop();
  output.active.clear();
  if(close){
    slot.output=null;
    output.device?.close().catch(()=>{});
  }
}
function emit(output,{pcm,rate}){
  const {device,active}=output;
  const clip=device.createBuffer(2,pcm.length/2,rate);
  for(let side=0;side<2;side++){
    const channel=clip.getChannelData(side);
    for(let i=0;i<channel.length;i++)channel[i]=pcm[2*i+side];
  }
  const voice=device.createBufferSource();
  voice.buffer=clip;
  voice.connect(output.gain);
  voice.onended=()=>active.delete(voice);
  voice.start();
  active.add(voice);
}
function releasePainter(id){
  const slot=painters.get(id);
  if(!slot)return;
  painters.delete(id);
  slot.worker?.terminate();
  slot.controller.abort();
  hush(slot);
}
function paint(id,data){
  const slot=painters.get(id);
  if(!slot?.worker)return;
  const recycle=slot.recycle;
  slot.recycle=undefined;
  const transfer=recycle?[recycle.buffer]:[];
  if(data.action===17&&slot.input){
    data.input=slot.input;
    transfer.push(slot.input);
    slot.input=undefined;
  }
  slot.listen=!!slot.output;
  slot.worker.postMessage({...data,recycle,listen:slot.listen},transfer);
}
function hold(value){
  if(!value)return 0;
  if(!ids.has(value)){const i=free.pop()??objects.length;ids.set(value,i);objects[i]=value}
  return ids.get(value);
}
const text=(p,n)=>decoder.decode(new Uint8Array(wasm.memory.buffer,p,n));
const numbers=(p,n)=>new Float64Array(wasm.memory.buffer,p,n);
const svg=tag=>document.createElementNS('http://www.w3.org/2000/svg',tag);
const send=(code,id=0,value=0,dy=0)=>{if(state)wasm.web_event(state,code,id,value,dy,performance.now())};
// A cached page from an older release may lack the early click listener.
const earlyDemo=typeof pendingDemo==='undefined'?null:pendingDemo;
// A game has a shareable fragment. Back dismisses a game opened on this
// page, and following a shared link uses the regular Play or Edit action.
function linkDialog(dialog,closed){
  let address,leaving=false;
  function follow(opener){
    if(address){
      if(location.hash!==address){
        leaving=true;
        dialog.close();
      }
      return;
    }
    const row=document.getElementById(location.hash.slice(1));
    const button=row?.querySelector(':scope > .play-here');
    if(!button||button.hidden)return;
    // A click before startup already created a same-document history entry.
    // Mark that entry in place. A shared URL has no opener and stays unmarked.
    if(opener?.hash===location.hash){
      try{history.replaceState({timshel:true},'')}catch{}
    }else opener=button;
    opener.focus({preventScroll:true});
    button.click();
  }
  dialog.openAt=hash=>{
    if(!dialog.open)dialog.showModal();
    if(location.hash!==hash){
      try{
        // Switching between the pond and its editor keeps the same visit.
        if(address)history.replaceState(history.state,'',hash);
        else history.pushState({timshel:true},'',hash);
      }catch{} // A restricted local preview can still run the scene.
    }
    address=hash;
  };
  // Finish the history traversal before closing. Otherwise the browser's
  // fragment jump can undo the native dialog's return of keyboard focus.
  dialog.oncancel=dialog.onsubmit=event=>{
    if(!history.state?.timshel||location.hash!==address)return;
    event.preventDefault();
    if(!leaving){leaving=true;history.back()}
  };
  dialog.onclose=()=>{
    const moved=leaving||location.hash!==address;
    address=undefined;
    leaving=false;
    closed();
    if(moved){
      follow();
      // A fragment jump to the top of a tall section can leave keyboard
      // focus below the screen. Respect jumps to a different section.
      const link=document.activeElement;
      const section=document.getElementById(location.hash.slice(1));
      if(link?.matches('a[data-play]')&&(!location.hash||section?.contains(link))){
        link.scrollIntoView({block:'nearest',behavior:'instant'});
      }
    }else if(history.state?.timshel)history.back();
    else try{history.replaceState(history.state,'','#examples')}catch{}
  };
  window.addEventListener('hashchange',()=>follow());
  const opener=earlyDemo?.link;
  queueMicrotask(()=>follow(opener));
}
const env={
  web_speaker(id,mode,failed){
    const slot=painters.get(id);
    if(!slot)return;
    if(mode!==1)return hush(slot,mode===0);
    if(slot.output)return;
    const output=slot.output={active:new Set()};
    output.fail=()=>queueMicrotask(()=>{
      if(slot.output!==output||painters.get(id)!==slot)return;
      hush(slot);
      send(failed,id);
    });
    try{
      const device=output.device=new AudioContext();
      output.gain=device.createGain();
      output.gain.gain.value=0.36;
      output.gain.connect(device.destination);
      device.resume().catch(output.fail);
    }catch{output.fail()}
  },
  async web_worker(id,ready,drawn,failed,mode){
    releasePainter(id);
    const canvas=objects[id], {worker,model,module}=canvas.dataset;
    const slot={controller:new AbortController()};
    painters.set(id,slot);
    const current=()=>painters.get(id)===slot;
    const fail=()=>{if(current()){releasePainter(id);queueMicrotask(()=>send(failed,id))}};
    try{
      const ctx=canvas.getContext('2d',{alpha:false});
      if(!ctx)throw Error('Canvas unavailable');
      const files=mode>=2?[module,canvas.dataset.garden,document.querySelector(canvas.dataset.actor).dataset.model]:[module,model];
      const [binary,file,actor]=await Promise.all(files.map(async url=>(await asset(url,slot.controller.signal)).arrayBuffer()));
      if(!current())return;
      const artist=slot.worker=new Worker(worker);
      artist.onerror=artist.onmessageerror=fail;
      artist.onmessage=({data})=>{
        if(!current())return;
        if(!data)return fail();
        if(data.ready)return send(ready,id);
        const {pixels,width,height,info,scene}=data;
        if(scene){
          const file=document.createElement('a');
          file.href=URL.createObjectURL(new Blob([scene],{type:'application/json'}));
          file.download='pond.json';
          file.click();
          setTimeout(()=>URL.revokeObjectURL(file.href),30000);
        }
        ctx.putImageData(new ImageData(pixels,width,height),0,0);
        if(data.audio&&slot.listen&&slot.output){
          try{emit(slot.output,data.audio)}catch{slot.output.fail()}
        }
        canvas.info=info;
        slot.recycle=pixels;
        send(drawn,id);
      };
      artist.postMessage({binary,file,actor,mode},actor?[binary,file,actor]:[binary,file]);
    }catch{fail()}
  },
  web_pose:(id,time,blend,joints)=>paint(id,{time,blend,joints}),
  web_tick:(id,time,action,x,y)=>paint(id,{time,action,x,y}),
  web_choose(id,code,limit){
    const slot=painters.get(id);
    if(!slot?.worker)return;
    const picker=document.createElement('input');
    picker.type='file';
    picker.accept='.json,application/json';
    picker.onchange=async()=>{
      const file=picker.files[0];
      if(!file)return;
      let input;
      try{if(file.size<=limit)input=await file.arrayBuffer()}catch{}
      if(painters.get(id)!==slot)return;
      slot.input=input;
      send(code,id);
    };
    picker.click();
  },
  web_end:releasePainter,
  web_find(root,p,n,i){
    const parent=objects[root], selector=text(p,n);
    if(selector==='@vector')return hold(parent.vector);
    if(!selector)return hold(parent.children[i]);
    return hold(i?parent.querySelectorAll(selector)[i]:parent.querySelector(selector));
  },
  web_node(root,p,n){
    const node=svg(text(p,n));
    if(root)objects[root].append(node);
    return hold(node);
  },
  web_get(id,p,n){
    const obj=objects[id],key=text(p,n);
    if(key==='reduced')return reduced;
    if(key==='canPlay')return typeof globalThis.HTMLDialogElement?.prototype.showModal==='function'&&typeof Worker!=='undefined';
    if(key==='canListen')return typeof AudioContext==='function';
    if(key==='canResume')return attachedMovie===movieRequest&&obj.readyState>0&&!obj.error;
    if(key.startsWith('info.'))return obj.info?.[Number(key.slice(5))]??0;
    if(key==='now')return performance.now();
    if(key==='points')return obj.getAttribute('points').length;
    if(key==='length')return obj.getTotalLength();
    if(key==='animations')return obj.getAnimations({subtree:true}).length;
    if(key.startsWith('rect.'))return obj.getBoundingClientRect()[key.slice(5)];
    if(key.startsWith('bbox.'))return obj.getBBox()[key.slice(5)];
    if(key.startsWith('css.'))return parseFloat(getComputedStyle(obj)[key.slice(4)])||0;
    if(key.startsWith('data-'))return Number(obj.getAttribute(key));
    return Number(obj[key]);
  },
  web_matches:(id,p,n)=>objects[id].matches(text(p,n)),
  web_set(id,p,n,q,m){
    const obj=objects[id],key=text(p,n),v=text(q,m);
    if(key.startsWith('style.'))obj.style.setProperty(key.slice(6),v);
    else if(key.startsWith('class.'))obj.classList.toggle(key.slice(6),v==='1');
    else if(key.startsWith('.'))obj[key.slice(1)]=v;
    else if(key.startsWith('?'))obj[key.slice(1)]=v==='1';
    else if(key==='cancel')obj.getAnimations({subtree:true}).forEach(a=>a.cancel());
    else if(key==='modal')obj.openAt(v);
    else if(key==='focus')obj.focus({preventScroll:true});
    else if(key==='pause'){movieRequest?.abort();obj.pause()}
    else if(v==='')obj.removeAttribute(key);
    else obj.setAttribute(key,v);
  },
  web_listen(id,p,n,code){
    const target=objects[id],event=text(p,n);
    if(event==='dialog-close')return linkDialog(target,()=>send(code,id));
    if(target===objects[2]&&event==='change'){
      reduced=target.matches;
      target.onchange=e=>{reduced=e.matches;send(code,id)};
      return;
    }
    if(event==='error'&&target.tagName==='VIDEO'){
      // Only guard clips already in memory. Network streams can legitimately
      // take longer. Pausing, switching, or opening a game cancels the retry.
      const local=()=>!!target.srcObject||target.src.startsWith('blob:');
      target.onloadstart=()=>{
        const request=movieRequest;
        if(!request||request!==attachedMovie||!local())return;
        setTimeout(()=>{
          if(!request.signal.aborted&&!target.paused&&!target.error&&target.readyState===0)send(code,id,1);
        },1500);
      };
      target.onerror=()=>{
        if(target.error&&movieRequest===attachedMovie&&!movieRequest?.signal.aborted)send(code,id,+local());
      };
      return;
    }
    if(event==='link'){
      target.onclick=e=>{
        if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey||e.button!==0)return;
        if(target.hasAttribute('data-play')||target.id==='cover'||!target.getAttribute('href').startsWith('#'))e.preventDefault();
        send(code,id);
      };
      return;
    }
    if(event==='canvas-click'){
      let drag;
      const point=(e,what)=>{
        const r=target.getBoundingClientRect();
        send(what,id,(e.clientX-r.left)*target.width/r.width,(e.clientY-r.top)*target.height/r.height);
      };
      target.onclick=e=>{if(!target.hasAttribute('data-move'))point(e,code)};
      target.onpointerdown=e=>{
        if(!target.hasAttribute('data-move')||!e.isPrimary||e.button!==0)return;
        drag={pointer:e.pointerId,x:e.clientX,y:e.clientY,moved:false};
        target.setPointerCapture(e.pointerId);
        point(e,115);
      };
      target.onpointermove=e=>{
        if(drag?.pointer!==e.pointerId)return;
        drag.moved ||= Math.hypot(e.clientX-drag.x,e.clientY-drag.y)>3;
        if(drag.moved)point(e,116);
      };
      target.onpointerup=e=>{
        if(drag?.pointer!==e.pointerId)return;
        if(drag.moved)point(e,117);
        drag=undefined;
      };
      target.onpointercancel=target.onlostpointercapture=e=>{
        if(drag?.pointer!==e.pointerId)return;
        drag=undefined;
        send(118,id);
      };
      return;
    }
    if(event==='game-keys'){
      const keys=['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','Space','Enter','KeyA','KeyD','KeyR','KeyP',
        'KeyE','KeyZ','Digit1','Digit2','Digit3','Backspace','KeyM','KeyY'];
      target.onkeydown=e=>{
        const key=keys.indexOf(e.code);
        if(key<0||e.ctrlKey||e.metaKey||e.altKey)return;
        if((key===4||key===5)&&e.target.tagName==='BUTTON')return;
        e.preventDefault();
        if(key<4||!e.repeat)send(code,id,key,e.shiftKey?1:0);
      };
      return;
    }
    if(event==='drag-xy'){
      let pointer,origin,top;
      target.onpointerdown=e=>{
        if(pointer!==undefined||!e.isPrimary||e.button!==0)return;
        pointer=e.pointerId;
        origin=e.clientX;top=e.clientY;
        target.setPointerCapture(pointer);
        send(code,id,0);
      };
      target.onpointermove=e=>{
        if(e.pointerId===pointer)send(code+1,id,e.clientX-origin,e.clientY-top);
      };
      target.onpointerup=e=>{
        if(e.pointerId!==pointer)return;
        pointer=undefined;
        send(code+2,id,e.clientX-origin,e.clientY-top);
      };
      target.onpointercancel=target.onlostpointercapture=e=>{
        if(e.pointerId!==pointer)return;
        pointer=undefined;
        send(code+3,id);
      };
      target.onclick=e=>{if(e.detail===0&&pointer===undefined)send(code+5,id)};
      target.onkeydown=e=>{
        if(e.key==='Escape'){
          if(pointer!==undefined)target.releasePointerCapture(pointer);
          pointer=undefined;
          send(code+3,id);
        }else if(['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key)){
          e.preventDefault();
          if(pointer===undefined)send(code+4,id,
            Number(e.key==='ArrowRight')-Number(e.key==='ArrowLeft'),
            Number(e.key==='ArrowDown')-Number(e.key==='ArrowUp'));

        }
      };
      return;
    }
    if(event==='resize-box')return void new ResizeObserver(()=>send(code,id)).observe(target);
    if(event.startsWith('visible:')){
      const threshold=Number(event.slice(8));
      const watch=new IntersectionObserver(entries=>{
        const entry=entries.at(-1);
        const visible=entry.isIntersecting&&entry.intersectionRatio>=threshold;
        if(threshold&&visible)watch.disconnect();
        send(code,id,+visible);
      },{threshold});
      watch.observe(target);
      return;
    }
    target['on'+event]=e=>{if(event!=='pointerenter'||e.pointerType==='mouse')send(code,id)};
  },
  web_cover(id,link){
    const cover=objects[id],choice=objects[link],img=cover.querySelector('img');
    cover.dataset.index=choice.dataset.index;
    cover.setAttribute('aria-label',choice.getAttribute('aria-label'));
    // In the portable edition the title already holds the entire MP4.
    if(!choice.download)cover.href=choice.href;
    img.alt='';
    img.src=choice.dataset.poster||pondPoster;
  },
  async web_play(video,link,retry){
    const player=objects[video],choice=objects[link];
    movieRequest?.abort();
    const request=movieRequest=new AbortController();
    player.pause();
    player.poster=choice.dataset.poster||pondPoster;
    const rect=player.getBoundingClientRect();
    if(rect.top<0||rect.bottom>innerHeight)player.scrollIntoView({block:'nearest'});
    let source;
    try{source=await movieSource(choice,request.signal)}catch{source={url:choice.href}}
    if(request.signal.aborted)return;
    // While a new film is being fetched the element can still contain the
    // previous title. Only the attached request can be resumed or retried.
    attachedMovie=request;
    player.preload='auto';
    if(!source.bytes||retry||!playBuffer(player,source.bytes,choice.dataset.type)){
      if(player.srcObject)player.srcObject=null;
      if(!source.url){
        source.url=URL.createObjectURL(new Blob([source.bytes],{type:'video/mp4'}));
        delete source.bytes;
      }
      if(player.src!==source.url)player.src=source.url;
      else if(player.error||player.readyState===0)player.load();
      else player.currentTime=0;
    }
    player.play().catch(()=>{}); // Native controls remain available if autoplay is blocked.
  },
  web_frame(code){
    if(frames.has(code))return;
    frames.add(code);
    requestAnimationFrame(()=>{frames.delete(code);send(code)});
  },
  web_animate(id,p,n,duration,delay,iterations){
    objects[id].animate(JSON.parse(text(p,n)),{duration,delay,iterations,fill:'backwards'});
  },
  web_surface(id,w,h){
    const canvas=id?(objects[id].canvas||objects[id]):document.createElement('canvas');
    canvas.width=w;canvas.height=h;
    return hold(canvas.getContext('2d'));
  },
  web_path(id,p,n){
    const node=objects[id];
    return hold(new Path2D(id?(node.getAttribute('d')||'M'+node.getAttribute('points')+'Z'):text(p,n)));
  },
  web_line:(id,x,y)=>objects[id].lineTo(x,y),
  web_cut(id,p,n){
    const ctx=objects[id],coords=numbers(p,n);
    ctx.moveTo(coords[0],coords[1]);
    for(let i=2;i<n;i+=2)ctx.lineTo(coords[i],coords[i+1]);
    ctx.closePath();
  },
  web_call(id,p,n,other,ptr,len){
    const ctx=objects[id],name=text(p,n),args=numbers(ptr,len);
    if(name==='setLineDash')ctx.setLineDash(args);
    else if(other)ctx[name](objects[other].canvas||objects[other],...args);
    else ctx[name](...args);
  },
  web_point:(id,d,y)=>objects[id].getPointAtLength(d)[y?'y':'x'],
  web_release(id){ids.delete(objects[id]);objects[id]=null;free.push(id)}
};

try{
  const module=asset('press.wasm').then(r=>r.arrayBuffer()).then(bytes=>WebAssembly.instantiate(bytes,{env}));
  const vectors=Array.from(document.querySelectorAll('[data-vector]'),async img=>{
    const xml=await (await asset(img.src)).text();
    const root=new DOMParser().parseFromString(xml,'image/svg+xml').documentElement;
    if(root.localName!=='svg')throw Error(img.src);
    return {img,root};
  });
  const [{instance},...illustrations]=await Promise.all([module,...vectors]);
  wasm=instance.exports;
  wasm.__wasm_call_ctors?.();
  for(const {img,root} of illustrations){
    const name=img.dataset.vector;
    if(name){
      root.id=name;
      root.setAttribute('role','img');
      root.setAttribute('aria-label',img.alt);
      img.after(root);
      img.hidden=true;
    }else img.vector=root;
  }
  state=wasm.web_start(performance.now());
  // Inline SVGs can change layout after the browser's initial fragment jump.
  if(location.hash)document.getElementById(location.hash.slice(1))?.scrollIntoView({behavior:'instant'});
}catch(error){
  document.documentElement.classList.remove('inking');
  document.querySelectorAll('[data-vector]').forEach(img=>{
    if(img.dataset.vector)document.getElementById(img.dataset.vector)?.remove();
    img.hidden=false;
  });
  console.warn('Static edition',error);
}finally{
  if(earlyDemo){
    document.removeEventListener('click',earlyDemo);
    delete earlyDemo.link;
  }
}
