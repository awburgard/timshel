# Timshel

I built Timshel for fun to see how much of a 3D game engine I could write in [Blood](https://blood-lang.org/). I got as far as animating a koi, making a game about protecting an avocado and writing a shader compiler and an AMD graphics driver.

> [!WARNING]
> **Do not use Timshel in production.** This is an experiment. Blood is still in early development. Builds can break, APIs and file formats may change, and a crash can cost you work. There are no guarantees of stability, compatibility or support.
>
> Try the browser demos first. They use a software renderer. The optional Linux driver can freeze your desktop or reset the GPU. Save your work and read the [safety notes](SECURITY.md) before trying it.

[Play the demos](https://awburgard.github.io/timshel/#examples) · [Offline download](https://github.com/awburgard/timshel/releases/latest) · [How it works](docs/architecture.md) · [Build locally](#build-locally) · [Contribute](CONTRIBUTING.md)

[![Three koi in black ink and vermilion swim among lilies in the editable garden](timshel-web/assets/films/pond-web.webp)](https://awburgard.github.io/timshel/#play-pond)

## Try it

| Open a live demo | What to try | Where to look in the code |
| --- | --- | --- |
| [Koi Pond](https://awburgard.github.io/timshel/#play-pond) | Tap to change the swimming stroke. Press E to edit. | [Blending the animation](blood-engine/pond/school.blood) |
| [Garden editor](https://awburgard.github.io/timshel/#play-garden) | Plant a lily, move it, undo and save `pond.json`. | [Projecting a pointer onto the water](blood-engine/engine/changes.blood) |
| [Guard the Avocado](https://awburgard.github.io/timshel/#play-guard) | Clear every red crate in ten throws. Keep your own boxes off the avocado. | [Aiming, collisions and scoring](blood-engine/guard/rules.blood) |
| [Avalanche](https://awburgard.github.io/timshel/#play-avalanche) | Drop 300 crates, turn on sound and throw 40 more. | [Building the pile](blood-engine/demo/world.blood) and [choosing impacts](timshel-web/demo/impacts.blood) |

To play offline, download **Timshel.html** from the [latest release](https://github.com/awburgard/timshel/releases/latest) and open it in a browser. It includes the games, models, sounds and films in one file.

The [interactive field guide](https://awburgard.github.io/timshel/#demo) starts with a smaller experiment. Skip a stone across the river, step one frame at a time and see how the final splash changes the koi’s stroke. Each example includes a short recording from the desktop engine and a function taken directly from its source.

## What runs where

- **Browser** — Blood compiles to WebAssembly. A worker draws the games in software at 960 × 540. Two JavaScript files connect the page, pixels, input, local files and Web Audio to the browser. The site is static. It has no login, upload endpoint or analytics.
- **Linux with Vulkan** — the default desktop path draws the same examples with higher detail, dynamic shadows, particles, positional audio and full camera controls.
- **Linux with Timshel’s AMD driver** — a WGSL compiler emits GPU machine code. A userspace driver submits commands through the kernel and a Wayland client presents the result. This experimental path produced the films. It targets AMD GFX 11.5 and can reset a GPU. Read the [safety notes](SECURITY.md) before opting in.

The engine and gameplay are written in Blood. The project also uses existing Blood packages, shaders, a system toolchain and Linux services. The [architecture tour](docs/architecture.md) follows a throw from click to frame and explains how the two editions share code.

## Build locally

Use a trusted [Blood 0.0.26 release](https://github.com/anomalyco/blood/releases/tag/v0.0.26) on `PATH` and a compatible Clang 16 or later. Blood warns about Clang 23.1.5. Choose another compatible version, such as 23.1.8 or later, using `BLOOD_CC` if needed. The [build guide](docs/build.md) covers toolchain verification and troubleshooting. The launchers use the vendored packages offline.

```sh
git clone https://github.com/awburgard/timshel.git
cd timshel
blood --version
```

### Website

Install LLVM’s `wasm-ld` or set `BLOOD_WASM_LD`. Run these commands from the repository root.

```sh
timshel-web/dev test
timshel-web/dev serve
```

Open [the local preview](http://127.0.0.1:4173/). The server listens on loopback. Use `timshel-web/dev build` for the static site or `timshel-web/dev offline` for a single HTML file containing the games and films.

### Desktop games

Use Linux with a working Vulkan driver and a Wayland or X11 session. These commands use the system graphics driver. Run as an ordinary user and stick to trusted assets. Audio uses PulseAudio or a compatible PipeWire server.

```sh
blood-engine/dev pond
blood-engine/dev guard
blood-engine/dev run
```

Run one command at a time. To load your saved garden, use `blood-engine/dev pond --garden "$HOME/Downloads/pond.json"`. Press Tab to edit and P to save. **Keep a backup.** Saving replaces the selected file.

For the engine tests, install Python 3 and LLVM with an AMDGPU-capable `llvm-mc`. Run `blood-engine/dev test`. This checks instruction encodings and recorded graphics state without submitting work to a GPU.

## Project guide

| Path | Contents |
| --- | --- |
| [blood-engine/](blood-engine/README.md) | Desktop examples, controls, renderer, animation, sound, editor, shader compiler and driver |
| [timshel-web/](timshel-web/README.md) | Landing page, artwork, browser games, WebAssembly builds and offline edition |
| [docs/architecture.md](docs/architecture.md) | Walkthroughs of the game, rendering, sound and level formats |
| [docs/publishing.md](docs/publishing.md) | How to check and package a release and host only the static site |
| [SECURITY.md](SECURITY.md) | Supported use, privacy, experimental hardware and private reports |

## License

Timshel’s original code, artwork, typefaces and examples are available under the [MIT License](LICENSE). Bundled software, the Noto font and the sample avocado retain their [own terms and credits](THIRD_PARTY.md).
