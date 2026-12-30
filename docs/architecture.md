# How Timshel works

[Play Guard the Avocado](https://timshel.build/#play-guard). Aim at a red crate and click. That one throw exercises input, a camera, rigid-body physics, the game rules, drawing and sound. Following it through the project is a useful way to find the boundaries between the engine, game and host.

[![Three towers flank the avocado on its pedestal](../timshel-web/assets/films/guard-web.webp)](https://timshel.build/#play-guard)

## From a click to a collision

1. **Aim.** In the browser, [press/games.blood](../timshel-web/press/games.blood) handles the dialog and queues actions. The [worker](../timshel-web/assets/worker.js) passes the pointer position to [web_tick](../timshel-web/arcade/main.blood). The [camera](../timshel-web/live/camera.blood) converts that position to a target in the scene. On Linux, [guard/main.blood](../blood-engine/guard/main.blood) gets a view direction from the desktop controls.
2. **Throw.** [guard.aimed](../blood-engine/guard/rules.blood) estimates flight time from distance and a speed of 20 metres per second. Raising the aim by `4.9 × time²` compensates for gravity. `Game.throw` spends one of ten throws, adds a rigid body, marks it as a player projectile and queues a sound.
3. **Simulate.** `Game.step` runs [bbox3d](../blood-engine/third_party/systole/bbox3d/) at 60 steps per second with four substeps. Each box keeps its previous and current transform so drawing can interpolate between steps. The [desktop clock](../blood-engine/engine/clock.blood) caps catch-up work after a stall.
4. **Decide the round.** A contact between the avocado and a player projectile loses the round. A falling target crate can touch the fruit safely. The game checks for a direct hit before checking whether every target has fallen. After the last throw it allows up to four seconds for the pile to settle.
5. **Draw and listen.** [The web game](../timshel-web/live/game.blood) restores cached scenery, draws the moving boxes and returns pixels, counts and the result to the page. The desktop game submits a frame with the same box poses to its renderer. Both editions translate impact position and speed into stereo placement and loudness.

For a first experiment, change `THROW_SPEED` in [the desktop rules](../blood-engine/guard/rules.blood). Run `timshel-web/tools/import`, then `timshel-web/dev serve`. Compare a close shot with one from the far side of the pedestal. A speed change also changes the flight time used in aiming. Run the tests before keeping the change because the scripted players depend on the trajectories.

## One simulation, three drawing paths

| | Browser | Linux by default | Experimental Linux |
| --- | --- | --- | --- |
| Scene | Printed models and a fixed-height orbit camera | Desktop assets and free camera controls | Same desktop assets and controls |
| Drawing | [Blood software rasterizer](../timshel-web/live/print.blood) in a Web Worker | [Renderer](../blood-engine/engine/renderer.blood) using bgpu and Vulkan | [Bare](../blood-engine/engine/bare.blood) using Timshel’s shader compiler and AMD driver |
| Presentation | Transferable pixel buffers and Canvas | System window libraries via bgpu | [Wayland client](../blood-engine/wayland/) and shared DMA-BUFs |
| Sound | Web Audio plays synthesized stereo buffers on request | [PulseAudio protocol](../blood-engine/sound/pulse.blood) | Same desktop sound client |

Desktop games supply two callbacks to [the engine](../blood-engine/engine/stage.blood). The loader builds assets once. Each turn consumes elapsed time and input and returns a `Shown` frame containing the camera, draw list, instance data, posed vertices, sounds and overlay. The same interface drives [direct presentation](../blood-engine/engine/direct.blood) and deterministic recordings.

A desktop frame first renders a sun shadow map. Camera and shadow visibility are tested independently, so a crate just outside the camera can cast a shadow into view. The main pass draws opaque objects and then [transparent layers](../blood-engine/engine/layers.blood). The renderer resolves the multisampled picture and adds [text and menus](../blood-engine/engine/overlay.blood). [Woodcut materials](../blood-engine/engine/woodcut.blood) attach marks to the surfaces so the grain turns with the crates.

### From WGSL to the Linux kernel

On the opt-in path, [bnaga](../blood-engine/third_party/bgpu/bnaga/) reads the [shaders](../blood-engine/engine/shader.blood). [shade](../blood-engine/shade/) lowers the supported instructions, arranges values in registers, fuses operations and emits AMD instructions. [amdgpu](../blood-engine/amdgpu/) allocates buffers, builds command streams and submits work through Linux DRM. A completion signal lets the engine hand a finished buffer to the compositor.

The compiler handles the subset used by the engine. Atomics, barriers and workgroup memory remain unsupported. The driver targets AMD GFX 11.5. The kernel, firmware, compositor, system loader, `libc` and `libm` remain external. A driver or compiler bug can interrupt the desktop. See [Security](../SECURITY.md) before experimenting.

[Offline checks](../blood-engine/tools/check-shaders) compare the assembler with LLVM. [Register checks](../blood-engine/tools/check-drawing) compare graphics state with [Mesa recordings](../blood-engine/reference/). Image comparisons and timings are separate opt-in commands described in the [desktop guide](../blood-engine/README.md#checks-and-recording). Rendering time alone leaves out simulation, input and presentation.

## Koi, water and editing

[![A lily can be placed, moved and saved while the pond is paused](../timshel-web/assets/films/pond-editor-web.webp)](https://timshel.build/#play-garden)

- [breed.blood](../blood-engine/pond/breed.blood) generates a binary glTF model with a ten-joint skeleton and two clips. [school.blood](../blood-engine/pond/school.blood) chooses each fish’s clock, path and blend between Swim and Dart.
- [Animation](../blood-engine/engine/animation.blood) samples local transforms. [Skinning](../blood-engine/engine/skin.blood) applies joint matrices and weights to the mesh. The desktop color and shadow passes share posed geometry.
- [Editor changes](../blood-engine/engine/changes.blood) turn a screen point into a ray, intersect the garden plane and apply a placement or drag. Undo and redo operate on [level documents](../blood-engine/engine/document.blood), which store asset names and transforms. Files cannot select arbitrary models or scripts.
- [The browser editor](../timshel-web/live/pool.blood) accepts UTF-8 JSON up to 64 KiB with at most 128 objects. Assets are `lily`, `pad` or `stone`. Height is between −2 and 2, and scale is greater than zero and at most 2. A failed import leaves the last scene and its edit history intact. [The desktop editor](../blood-engine/engine/level.blood) supports larger files and watches the selected document for changes.

## How the website starts

The [studio](../timshel-web/studio/) generates vector artwork in Blood. The [site builder](../timshel-web/site/main.blood) assembles those drawings, source excerpts, controls, credits and links. Scripts and styles are covered by a [content security policy](../timshel-web/delivery/policy.blood). The [offline builder](../timshel-web/offline/main.blood) embeds the same assets and calculates new hashes for the embedded code.

| Module | Work it does |
| --- | --- |
| [press.wasm](../timshel-web/press/) | Animates the bridge, current and two fish in the shallows, handles the demo controls and starts workers |
| [swimmer.wasm](../timshel-web/swimmer/) | Draws the interactive fish study and its skeleton |
| [live.wasm](../timshel-web/arcade/) | Runs the games and editor, including their physics, software drawing and sound |

The [riverbanks](../timshel-web/studio/shallows.blood) are a transparent print over the moving water. A tap sends its position within the pool to [the simulation](../timshel-web/shallows/current.blood). The fish tighten their paths around the latest ripple, then drift back. [Each spine](../timshel-web/shallows/pose.blood) keeps its length through turns. The [drawing code](../timshel-web/press/shallows.blood) places the fins and markings along it. The separate fish study below uses the desktop 3D model.

[The browser adapter](../timshel-web/assets/browser.js) provides DOM, Canvas, media, file and Web Audio operations. A worker returns a transferable pixel buffer to the main thread. Closing a game terminates its worker. The four MP4s are desktop recordings and load when a visitor chooses a film. With scripting disabled the illustration, stills, source excerpts, film links and field guide remain available.

## Where shared code lives

The desktop workspace owns the shared gameplay, physics integration, animation, editor and mixer sources. The web workspace includes a snapshot so it can build independently. [tools/import](../timshel-web/tools/import) lists those files, checks the shared packages and regenerates `props.glb` and `garden.glb` with the desktop loader. Use `--check` to detect drift without changing the web copies. Browser-only adaptations live in [live/](../timshel-web/live/) and [press/](../timshel-web/press/).
