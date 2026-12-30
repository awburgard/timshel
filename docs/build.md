# Building Timshel

> [!WARNING]
> **Do not use Timshel in production.** This is a hobby experiment built with an early version of Blood. Use a separate checkout, trusted inputs and an ordinary user account. Back up saved work. Read the [driver precautions](../SECURITY.md#desktop-and-driver-safety) before running any custom GPU commands.

The example commands assume a Linux shell at the root of the checkout. The two Blood workspaces build separately. You can play the [published demos](https://awburgard.github.io/timshel/#examples) without installing a compiler.

## Tools

| Use | Requirements |
| --- | --- |
| Both workspaces | Bash, [Blood 0.0.26](https://github.com/anomalyco/blood/releases/tag/v0.0.26), Clang 16+ and normal native linking tools |
| Browser builds | LLVM `wasm-ld`, commonly packaged with LLD |
| Desktop play | Vulkan loader and driver, X11 or Wayland client libraries, keyboard support and optionally PulseAudio or PipeWire’s PulseAudio service |
| Desktop checks | Python 3 and `llvm-mc` with support for the AMD target used by [check-shaders](../blood-engine/tools/check-shaders) |
| Packaging | All build and check tools, Git, zip, unzip and GNU coreutils |
| Recording films | Supported AMD hardware, FFmpeg with H.264, AAC and WebP, ffprobe and ImageMagick for the website excerpts |

Blood is pre-release software. Both [desktop](../blood-engine/workspace.blood) and [web](../timshel-web/workspace.blood) pin the language version. Use the official archive for your system. For the Linux x86-64 release the published SHA-256 can be checked from the directory containing the download.

```sh
printf '%s  %s\n' 48d8559540831112ae35d5699db990eec5176566eee8e3ac29505fd34e62c1e6 blood-0.0.26-linux-x86_64.tar.gz | sha256sum --check
```

Compare the digest with the one on the official release before extracting it. The Linux archive contains the compiler at its root, alongside `std-store/` and `share/`. Extract into a new directory outside the repository and add that directory to your shell’s `PATH`.

```sh
compiler=$(mktemp -d "$HOME/blood-0.0.26.XXXXXXXX")
tar -xzf blood-0.0.26-linux-x86_64.tar.gz -C "$compiler"
export PATH="$compiler:$PATH"
blood --version
```

Check for `blood 0.0.26`. Keep the directory intact. There is no need for administrator access, an API key or a project-specific environment file.

The launchers set `BLOOD_OFFLINE=1`. If more than one Clang is installed, select a compatible one with `BLOOD_CC`. Avoid Clang 23.1.5 because of Blood’s loop-vectorization warning. If `wasm-ld` is absent from `PATH` the web launcher also checks the linker shipped with stable Rust on Linux. Use `BLOOD_WASM_LD` to specify a trusted absolute path.

## Verify a checkout

```sh
BLOOD_NO_VERDICT_CACHE=1 blood-engine/dev test
timshel-web/tools/import --check
BLOOD_NO_VERDICT_CACHE=1 timshel-web/dev test
timshel-web/dev build
tools/check-site timshel-web/dist
```

The first command runs the desktop tests and builds example binaries. It compares the assembler with LLVM and the drawing setup with recorded Mesa register values. The second regenerates the two shared scene files in the desktop build directory and compares them and the imported sources with the web copies. It leaves the checked-in web assets unchanged. These checks do not open a window or submit GPU work.

`timshel-web/dev serve` builds the site and listens on `127.0.0.1:4173`. If that port is busy use `PORT=4180 timshel-web/dev serve` and visit the matching loopback URL. Press Ctrl+C to stop it. The server reads the latest build on each request. Rerun `timshel-web/dev build` after changing sources.

## Common problems

- **No compiler or linker found** — check `command -v blood`, `clang --version` and `wasm-ld --version` or the linker override. The repository contains source code and assets. It does not bundle host executables.
- **Unknown AMD instructions** — inspect `llvm-mc --version` for the AMDGPU target. Older LLVM releases may lack the instruction forms used by the tests. The browser examples can still be built independently.
- **No Vulkan adapter or display** — try the browser demos on a headless or incompatible system. The experimental driver has narrower hardware and compositor requirements.
- **Editor changes disappeared** — use Save before closing the browser game. A shared URL selects a demo. Only the downloaded JSON contains your edits.
- **Stale web snapshot** — after an intentional change to a shared module, run `timshel-web/tools/import`, inspect the diff and rerun both test suites. See [Contributing](../CONTRIBUTING.md).
- **Page opens without interactivity** — use the preview server for `dist/`. A browser may block WebAssembly and workers when opening `dist/index.html` as a local file. For double-click use, generate `timshel-web/Timshel.html` with `timshel-web/dev offline`.
