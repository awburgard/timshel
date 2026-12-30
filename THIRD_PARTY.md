# Licenses and credits

The [MIT License](LICENSE) covers the original Timshel code, documentation, games, artwork, recordings and typefaces. The original lettering, Alder and Blackthorn, is generated from [these outlines](timshel-web/design/typefaces.py). The matching website license is included so the web workspace can build independently. The following materials retain their own terms.

| Component | Source and license | Included material |
| --- | --- | --- |
| Blood packages and runtime | [Blood 0.0.26](https://github.com/anomalyco/blood/tree/v0.0.26), [MIT](blood-engine/third_party/blood/LICENSE) with [additional notices](blood-engine/third_party/blood/THIRD-PARTY-NOTICES.md) and [Unicode License V3](blood-engine/third_party/blood/UNICODE-LICENSE.txt) | `math`, `image`, `verify` and their fixtures, mirrored under [web vendor](timshel-web/vendor/) |
| Systole | [Fixed revision](https://github.com/gensprite-org/systole/tree/621523a81e51e6d31d1a1f080c1e72122bca181e), [MIT](blood-engine/third_party/systole/LICENSE) | Gamepad support and dependency snapshot |
| bbox3d 0.2.3 | [MIT](blood-engine/third_party/systole/bbox3d/LICENSE) and [Box3D and rapidhash notices](blood-engine/third_party/systole/bbox3d/THIRD-PARTY-NOTICES.md) | Rigid-body physics. The same code and licenses are included in [the web copy](timshel-web/vendor/bbox3d/) |
| bgpu and bnaga | [bgpu revision](https://github.com/Joseluk/bgpu/tree/276f63c6d5ae) with [Systole changes](blood-engine/third_party/bgpu/README.md), [MIT](blood-engine/third_party/bgpu/LICENSE), [bgpu notices](blood-engine/third_party/bgpu/THIRD-PARTY-NOTICES.md), [bnaga license](blood-engine/third_party/bgpu/bnaga/LICENSE) and [notices](blood-engine/third_party/bgpu/bnaga/THIRD-PARTY-NOTICES.md) | Graphics backends, generated bindings, window support and shader parsing. See also the [OpenGL bindings license](blood-engine/third_party/bgpu/bgpu-gl/gen/LICENSE-APACHE) |
| Avocado | Microsoft, 2017, via [Khronos glTF Sample Assets](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/Avocado), [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | [Binary model](blood-engine/assets/avocado.glb), rendered appearances and the processed fruit in the web props |
| Noto Sans Black | [Noto Project](https://github.com/notofonts/latin-greek-cyrillic), [SIL Open Font License 1.1](blood-engine/assets/fonts/OFL.txt) | [Unmodified font](blood-engine/assets/fonts/NotoSans-Black.ttf) used by the classic desktop style |

Keep upstream copyright notices and license files with redistributed copies. Both the static website and the single-file edition include software credits generated from the web workspace’s license files. The desktop source tree also contains test fixtures of register values recorded from Mesa.

The Blood compiler, Clang, LLVM, the Linux kernel, system graphics and audio libraries, FFmpeg, ImageMagick and optional artwork tools are external. This repository does not distribute those tools.
