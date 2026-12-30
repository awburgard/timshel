// The page sends a model once and reuses one transferable pixel buffer.
// All geometry, animation and ink are computed by the Blood module.
let wasm, state, rgba, picture, scene, input, audio;
onmessage=async ({data})=>{
  try{
    if(data.binary){
      const env={
        web_read(p,n,index){new Uint8Array(wasm.memory.buffer,p,n).set(new Uint8Array(index===2?input:index?data.actor:data.file))},
        web_save(p,n){scene=wasm.memory.buffer.slice(p,p+n)},
        web_audio(p,n,rate){audio={pcm:new Float32Array(wasm.memory.buffer,p,n).slice(),rate}},
        web_pixels(p,n,width,height,...info){
          rgba??=new Uint8ClampedArray(n*4);
          rgba.set(new Uint8Array(wasm.memory.buffer,p,n*4));
          picture={pixels:rgba,width,height,info};
        }
      };
      wasm=(await WebAssembly.instantiate(data.binary,{env})).instance.exports;
      wasm.__wasm_call_ctors?.();
      state=wasm.web_open(data.file.byteLength,data.mode,data.actor?.byteLength||0);
      data.actor=data.file=data.binary=null;
      postMessage(state?{ready:true}:null);
      return;
    }
    rgba=data.recycle;
    input=data.input;
    const result=wasm.web_tick
      ?wasm.web_tick(state,data.time,data.action,data.x,data.y,input?.byteLength||0,data.listen?1:0)
      :wasm.web_draw(state,data.time,data.blend,data.joints);
    input=undefined;
    if(!result||!picture)return postMessage(null);
    picture.info.push(result);
    const transfer=[rgba.buffer];
    if(scene){picture.scene=scene;transfer.push(scene)}
    if(audio){picture.audio=audio;transfer.push(audio.pcm.buffer)}
    postMessage(picture,transfer);
    rgba=picture=scene=audio=undefined;
  }catch{postMessage(null)}
};
