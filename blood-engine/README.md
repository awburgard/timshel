# Timshel

> [!WARNING]
> **Do not use Timshel in production.** This is a hobby experiment built with an early version of Blood. Use trusted files, keep backups and expect breaking changes.
>
> Start with the browser demos or the default Vulkan commands below. **Save work in every application before testing the custom AMD driver.** It can hang the GPU, reset your desktop and lose unsaved changes. Read the [safety notes](../SECURITY.md#desktop-and-driver-safety) first.

A small 3D engine and three examples written in [Blood](https://blood-lang.org/). On supported Linux systems, the experimental native path compiles WGSL into AMD machine code, submits work to the Linux kernel and shares finished pictures with Wayland. The portable path renders the same scenes with Vulkan.

[![Three woodcut koi among lily pads, ripples and vermilion water lilies](../timshel-web/assets/films/pond-web.webp)](https://awburgard.github.io/timshel/#play-pond)

## Try it

Run these commands from this directory. The launcher uses [Blood 0.0.26 on your `PATH`](../docs/build.md). Desktop play defaults to the portable bgpu renderer, normally Vulkan on Linux. A compatible Clang driver is also required. Blood warns about a vectorizer bug in Clang 23.1.5. Prefer 23.1.8 or newer, or set `BLOOD_CC` to another compatible Clang 16+.

| Example | Linux with Vulkan | Experimental AMD driver |
| --- | --- | --- |
| Koi Pond | `./dev pond` | `./dev pond --native` |
| Guard the Avocado | `./dev guard` | `./dev guard --native` |
| Avalanche | `./dev run` | `./dev run --native` |

All three scenes and the garden editor open in Timshel’s woodcut style. The river, bridge seal, vermilion sun, type and carved edges follow the landing page. In [the printed materials](engine/woodcut.blood), stroke direction and ink coverage follow the actual 3D surfaces. The [lettering](engine/letterpress.blood) combines two typefaces and the seal in one sheet.

For the original full-color scenes, put `classic` before the command, as in `./dev classic guard --portable`, `./dev classic pond` or `./dev classic portable`. A built executable also accepts `TIMSHEL_STYLE=classic`. The two styles share the same game rules, simulation and level files.

The **native driver is experimental**. It needs Linux, a GFX 11.5 AMD GPU at `/dev/dri/renderD128`, and a Wayland compositor that accepts linear XRGB8888 DMA-BUFs. The games print a warning to standard error and continue immediately. Save your work **before** running a command. The Vulkan path uses the system graphics and window libraries. The movies below work without either setup.

### Koi Pond

Three koi swim through a pond of water lilies, stones and bubbles. Each fish has its own clock and skin. The model, rig, texture and two animation clips are generated in Blood. `./dev koi` rebuilds [the binary glTF file](assets/koi.glb) from [the generator](pond/breed.blood). The live scene and the film load that file through the public engine API.

- Move the mouse to orbit and tilt. A and D orbit, W and S zoom.
- Click to blend between **Swim** and **Dart**. Enter pauses or resumes the action. R resets the camera and swim cycle. Escape exits.
- Press Tab to freeze the scene and edit the garden. Press Tab again for a live preview. Koi Pond is silent.

#### Edit the garden

[Watch a ten-second demonstration](../timshel-web/assets/films/pond-editor-web.mp4) of placing a lily pad, dragging it, adding a flower and resuming the simulation. The [script](pond/tour.blood) sends the same inputs as a player. It never saves the changes.

| Action | Controls |
| --- | --- |
| Pick an object | Click near its center, or use Left and Right |
| Place at the crosshair | 1 for a lily, 2 for a pad, 3 for a stone |
| Move | Drag on a horizontal plane or use WASD |
| Raise or lower | Space or Shift |
| Resize or turn | Q and E change size, Enter turns 15 degrees |
| Copy or remove | N or Backspace |
| Undo or redo | Z or Y. A continuous drag or key movement counts as one edit |
| Save or reload | P writes the file, R reloads it |

Edits stay in memory until P saves them to [assets/pond.json](assets/pond.json) or your selected file. The editor remembers up to 32 changes. With unsaved edits, press R twice to discard and reload, or Escape twice to quit without saving. Use P before closing the window through the desktop.

To open a garden saved on the landing page, pass the downloaded file as an argument. This makes that file the target for editing and live reload, leaving the stock pond alone. The same option works with either graphics driver and with offscreen captures. `TIMSHEL_POND` selects a path when launching the binary directly.

```sh
./dev pond --portable --garden ~/Downloads/pond.json
./dev pond --garden ~/Downloads/pond.json --vulkan 0 build/my-pond.png
```

A text editor works too. The game polls the file every 300 ms, keeps the last valid scene through partial writes, and refuses to save over a detected disk change. Tab shows status and errors. Saving uses an atomic file replacement. A successful reload clears undo history. The editor reads regular UTF-8 files of up to 4 MiB, rejects a symlink at the final component and saves into the selected directory. Use a trusted directory and keep a backup of custom gardens. The stock garden accepts up to 16,351 objects, reserving 33 of the renderer's 16,384 slots for the fish, floor, water and particles.

A minimal garden looks like this.

```json
{
  "version": 1,
  "objects": [
    {"asset": "pad", "x": 1.6, "y": 0.87, "z": -1.2, "scale": 0.64},
    {"asset": "lily", "x": 1.6, "y": 0.93, "z": -1.2, "yaw": 0.3, "scale": 0.42}
  ]
}
```

`asset`, `x` and `z` are required. Height `y` and rotation `yaw` in radians default to zero. Uniform `scale` defaults to one and must be positive. Each game defines its own palette. The pond exposes `lily`, `pad` and `stone`. Fish movement, water and lights are defined in the [example](pond/main.blood).

### Guard the Avocado

Knock every red crate off the pedestal in ten throws. A direct hit on the avocado by one of your throws loses the round. Falling target crates can touch it safely. A row of red skipping stones marks your remaining throws. Play advances to a taller or more crowded arrangement when you clear a round.

Aim with the mouse, move with WASD and click or press F to throw. R restarts the current level. Escape pauses. Use the mouse or arrow keys and Enter for the menus. The game has positional impacts, throw sounds and win and loss cues. The [rules](guard/rules.blood) run independently of rendering.

### Avalanche

Watch 300 boxes fall on a giant avocado. Fly with WASD, Space and Shift, look with the mouse and click to throw another box. R resets the pile while keeping the camera in place. Escape exits. The four strongest impact sounds per frame are positioned at the physics contacts.

## Media for the web

The [website films and posters](../timshel-web/assets/films/) in the repository are 960 × 540 at 30 fps. Guard and Avalanche include the synchronized stereo mix. Koi Pond and the editor are silent.

| Example | Film | Poster |
| --- | --- | --- |
| Koi Pond | [12 s loop](../timshel-web/assets/films/pond-web.mp4) | [WebP](../timshel-web/assets/films/pond-web.webp) |
| Garden editor | [10 s](../timshel-web/assets/films/pond-editor-web.mp4) | [WebP](../timshel-web/assets/films/pond-editor-web.webp) |
| Guard the Avocado | [11 s](../timshel-web/assets/films/guard-web.mp4) | [WebP](../timshel-web/assets/films/guard-web.webp) |
| Avalanche | [8 s](../timshel-web/assets/films/avalanche-web.mp4) | [WebP](../timshel-web/assets/films/avalanche-web.webp) |

### Optional high-resolution recordings

The larger masters are generated locally. On supported AMD hardware, `./dev film` and `./dev film-pond` render the games through the experimental driver. `./dev web-clips` then generates silent 720p previews and a 720p Guard clip with sound. `./dev web-pack` collects the silent previews, posters and [embed examples](media/WEB.md) into `build/blood-engine-web.zip`. The two packaging commands require the local recordings, FFmpeg for transcoding and zip and unzip for packaging and do not draw on the GPU.

The woodcut recordings go into `media/`. To record the original full-color style, put `classic` before each of these four commands. Those recordings go into `media/classic/` with a [separate guide](media/classic/WEB.md).

### Play on the web

The [Timshel landing page](../timshel-web/README.md) compiles Blood to WebAssembly. Its software renderer runs in a browser worker at 960 × 540. The games share desktop rules, physics, meshes, animation and editor code, with a fixed-height camera, simpler shading and a 128-object garden. Guard and Avalanche also use the Blood synthesizer and stereo mixer. Turn on the speaker in either game to hear the impacts. The pond and its editor are silent. The films show the native Linux renderer.

Use `#examples` for the full program, or link directly to `#play-pond`, `#play-garden`, `#play-guard` or `#play-avalanche`. The website's short 540p Guard and Avalanche films include the original stereo mix and start muted. The separate 720p pack above remains silent.

| Command | What it refreshes |
| --- | --- |
| `tools/import-brand [SITE_DIRECTORY]` | Read the site's generated `proofs/Seal.svg` and `proofs/Valley.svg` plus the WOFF2 fonts. Update only `assets/timshel/`. Defaults to `../timshel-web` and needs woff2_decompress, rsvg-convert and ImageMagick |
| `./dev props` | Write the shared avocado, crate, pedestal and valley to `build/props.glb` |
| `./dev garden` | Write the stock plant and stone placements, meshes, pond floor and three skin prints to `build/garden.glb`. The animated fish itself lives in `assets/koi.glb` |

The two [glTF exports](engine/prints.blood) check their results with the desktop loader and require no GPU. Run `tools/import` in the landing page edition to refresh code and models. Use `tools/import --films` to also rebuild the website excerpts from freshly rendered woodcut recordings.

## Build on the engine

Use [pond/main.blood](pond/main.blood) for a scene with animation or [demo/main.blood](demo/main.blood) for physics. A program supplies a loader for `Assets` and a function that turns input, elapsed nanoseconds and a window size into a `Shown` frame. The same callbacks work in `engine.play_direct`, `engine.play`, offscreen rendering and `engine.film`.

### Scenes and animation

- [Assets.add_glb](engine/scene.blood) imports the default or selected scene from a self-contained binary glTF 2.0 file. Each reachable mesh primitive is uploaded once. Instances share geometry and materials. The smaller `engine.read_glb` helper reads the first primitive for uses such as a rigid collider.
- `Scene.draw` appends an actor with a transform, optional `Playback`, tint and material override. It returns counts for the camera, sun and skipped primitives. `Scene.pose` gives world transforms in file node order for attachments. Look up names and times with `node_name`, `clip_name` and `duration`.
- [Playback](engine/animation.blood) accepts seconds, looping or clamping, and an optional `Crossfade` with an independent clock. Step, linear and cubic spline tracks animate translation, rotation and scale. Rotations take the short arc on linear tracks. Fades blend local transforms before composing the hierarchy.
- [Skinning](engine/skin.blood) runs on the CPU. Inverse bind matrices and up to four normalized weights drive positions, normals and tangents. The same posed vertex data feeds the shadow and color passes. Conservative bounds for each joint let the renderer skip invisible geometry before deforming it.
- [Visibility](engine/visibility.blood) is checked independently for the camera and shadow map. An object behind the camera can still cast a shadow. `Camera.frame` takes a center and radius for the sun's orthographic view.

The importer covers triangle lists, indexed or explicit, one UV set, embedded PNG or JPEG textures, material factors, double-sided sheets, and `OPAQUE` and `BLEND` materials. It generates tangent directions from the UVs. Treat glTF as a supported subset. External buffers, sparse accessors, morph animation, `MASK` materials and required extensions are outside this subset. Check exported assets with a glTF validator.

### Graphics, interaction and sound

- [Materials](engine/assets.blood) pair sRGB color with a surface texture containing normal XY, roughness and metallic strength. The [material shader](engine/shader.blood) includes sunlight, soft shadows, sky, haze and tone mapping. Set `Assets.local_lights` before upload for two additional point lights and colored fog. Only the sun casts shadows.
- [Transparent layers](engine/layers.blood) use premultiplied alpha and test against solid depth without writing depth or casting shadows. Sorting is by object depth. Intersecting sheets can need separate draws. [Particles](engine/particles.blood) use a position, velocity, acceleration and age to draw billboards or flat ripples.
- [LevelFile](engine/level.blood) handles versioned JSON, validation and live reload. [Editor](engine/editor.blood) handles picking, drag projection, operations and history. The host decides how to draw each asset. Use `Scene.instance_count()` to budget for all nodes sharing a mesh, and pass the remaining object capacity to `LevelFile.open`. The editor and file reader use the same limit.
- [Text](engine/font.blood) uses a TrueType reader and a signed distance atlas. [Overlays](engine/overlay.blood) use a 1080-unit reference height. [Menus](engine/menu.blood) support keyboard, mouse and gamepad. Text is printable ASCII without kerning.
- [Sound](sound/) mixes procedural samples at 48 kHz. The [listener](engine/hearing.blood) applies stereo panning and distance attenuation. Both live backends connect directly to the PulseAudio protocol, including PipeWire's compatible server. `PULSE_SINK` selects an output. Silent scenes open no stream.

### How a native frame reaches the screen

[shade](shade/) compiles WGSL parsed by `bnaga` to AMD instructions. The compiler fuses multiply-adds, pairs independent instructions, shares uniform loads and emits dependency hints. It combines adjacent buffer reads into loads of up to four words when the register layout allows it. It supports compute and vertex/fragment pairs, buffers and a subset of texture operations. Atomics, barriers and workgroup memory remain unsupported. Loops have a shared per-wave iteration budget. Set a smaller one for expensive loop bodies.

[amdgpu](amdgpu/) manages memory, GPU queues and command buffers using Linux DRM ioctls. Both the GPU and the CPU emulator read 32-bit index buffers, allowing adjacent triangles to reuse mesh vertices. [Bare](engine/bare.blood) draws shadows and four samples per pixel with compressed color and depth, finishes opaque geometry before blended draws, and resolves the samples with a procedural sky. It draws the overlay and prepares the next frame's compression tables. A completion timestamp is polled in memory with a timeout and a kernel fallback. Polling uses CPU while waiting.

[wayland](wayland/) hands the finished linear buffer to the compositor. The native window uses physical key positions on a US layout. The running native examples load `libc` and `libm` plus the system loader. The Linux kernel, firmware, compositor, compiler toolchain and desktop sound server are external.

**Known issue on Linux.** After a native window closes, shutting down the temporary headless Sway compositor can produce an AMD kernel warning that reads `VM memory stats for proc sway … is non-zero when fini`. Repeated open and close tests completed without GPU faults or resets. The cause of the nonzero counters remains unresolved. The offscreen picture and film tests do not start a compositor.

## Checks and recording

```sh
./dev test
BLOOD_NO_VERDICT_CACHE=1 ./dev test
./dev koi
```

`./dev test` runs Blood tests, builds the programs, compares native instructions with `llvm-mc` and checks register values against recordings in [reference](reference/). It needs Python 3 and LLVM with AMDGPU support. It submits no graphics work. Keep the LLVM and Mesa checks, then compare the emulator before trying changed shaders or register settings on hardware.

**Hardware caution.** Native compares, timings, film capture, `--shot`, `bare`, `test-pictures` and `test-pond` submit commands through the experimental AMD driver. So do the `shader` and `live` examples and the GPU modes of `first` and `loops`. Use the [security guide](../SECURITY.md) before trying these. The `--emulate` comparisons use a Vulkan reference.

| Command | Result |
| --- | --- |
| `./dev test-pictures` | Run the offline checks, compare the CPU emulator with Vulkan, then compare native frames of all three examples. PNG pairs are in `build/pictures/` |
| `./dev emulate 5` | CPU emulation of a small demo frame with a Vulkan reference |
| `./dev pond --emulate 165 build/koi-small.png` | Same comparison with the animated scene |
| `./dev bench` | 600 offscreen frames of Avalanche through Vulkan |
| `./dev bench-scenes [FRAMES]` | Compare all three scenes at 1080p on Vulkan and the native driver. Defaults to 200 measured frames after 30 warmup frames per renderer |
| `./dev bare 200` | 200 offscreen frames on each driver, timings and a pixel comparison |
| `./dev pond --compare 165 build/koi.png` | Matching 1080p frames from both drivers with a difference count |
| `./dev guard --compare 1 build/title.png title` | Compare the title screen. Use `paused` for the pause menu or omit the last argument for gameplay |
| `./dev pond --shot 165 build/pond.png` | Native still at a frame number, starting at zero |
| `./dev pond --vulkan 165 build/portable.png` | The same still via Vulkan |
| `./dev test-pond 3` | Compare raw checksums across three complete native loops. Require 720 distinct frames per lap |
| `./dev tune 300 4` | Time the physics of 300 boxes with four solver substeps |
| `./dev film-pond` | Rebuild the pond loop at both sizes, the editor demonstration and all three posters |
| `./dev film` | Record Guard and Avalanche with sound for 28 and 15 seconds. An optional positive frame count overrides both lengths |
| `./dev web-clips` | Derive the silent Guard and Avalanche previews, their posters and the full-length 720p Guard clip for chat |
| `./dev web-pack` | Package the web assets in a tested ZIP archive |

Image comparisons measure the largest absolute RGB channel difference in each pixel. On hardware, the check fails if more than 0.1% of pixels differ by over 8 levels out of 255, or the mean error exceeds 0.25 levels. The CPU emulator approximates texture filtering, so its limits are 5% and 3 levels. It draws triangles in batches and reuses the same bounded attribute ring between batches. Both PNGs are saved even on a failed comparison. Before replacing a Guard or Avalanche recording, the film tool [checks every frame](tools/check-counter) for the seal, label and red count in the woodcut style, or the white counter in classic.

`./dev bench-scenes` starts both renderers with the same deterministic inputs. It checks their final pictures against the hardware error limits before reporting the median (p50), 95th percentile (p95) and maximum in microseconds. The native report also includes preparation, shadows, scene rendering and the final resolve with any overlay. Individual pass medians need not add up to the frame median.

Timings include drawing and the wait for completion. They exclude game logic, physics, animation, readback and presentation. Compare repeated runs on the same idle machine. The timings say little about a different game or GPU.

Film commands require the native GPU and FFmpeg with H.264 and AAC support. Web previews also use WebP. `ffprobe` checks movie lengths. For a lower-level walkthrough, `./dev hello` opens a shared-memory Wayland window, `./dev first ask` queries the device, `./dev shader squares` runs a compute shader, `./dev triangle` emulates rasterization, and `./dev live` runs a ray tracing demo. `./dev reference` records Mesa diagnostics with optional `depth`, `texture`, `shadow`, `smooth`, `blend` and `glass` variants.

## Sources

The engine and examples are Blood source. Shell scripts, Python, LLVM and FFmpeg are development tools. Vendored sources and licenses live in [third_party](third_party/).

- `bgpu` provides the Vulkan path, shader frontend and portable window bindings from Systole commit `621523a`.
- `systole` includes `bbox3d` physics and gamepad support from the same commit. The live mixer and desktop client are in this project's `sound/` package.
- `blood` contains `math`, `image` and `verify` from Blood 0.0.26.
- The Timshel website supplies Alder and Blackthorn, the bridge seal and the valley. The classic style uses Noto Sans Black under the [SIL Open Font License](assets/fonts/OFL.txt).
- Microsoft’s Avocado sample via Khronos is CC0. The [pond example](pond/) generates the koi, plants, rocks and water textures.
