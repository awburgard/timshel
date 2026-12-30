# Timshel on the web

> [!WARNING]
> **Do not use Timshel in production.** This is a hobby experiment built with an early version of Blood. The browser demos use a software renderer and require no driver installation. Open only trusted garden files and save a copy before closing the demo. [Read the safety notes](../SECURITY.md).

[Play at timshel.build](https://timshel.build/#examples) · [Desktop engine](../blood-engine/README.md) · [Project overview](../README.md)

Run `./dev` from this directory and open http://127.0.0.1:4173. The local Blood server binds to IPv4 loopback. Set PORT to change the port. Run `./dev build` in another terminal after edits, then refresh. Restart the server after editing its source.

## Play the demos

Choose [Play demos](http://127.0.0.1:4173/#examples) in the main navigation. Each title plays a short film rendered with the native AMD driver. The Guard and Avalanche films include the original stereo effects and start muted. The Play and Edit buttons run the scenes in the browser. The browser versions use a 960 × 540 software renderer in a worker, simplified lighting and a fixed-height orbit camera.

Expand the note under a film to see how that example works. The page builder extracts the Blood function directly from the matching game source. Each section of **Inside a frame** links to a playable example. Opening a game selects its notes and poster without starting a film. If you were already watching that title, the player keeps your place.

Use the speaker button in Guard or Avalanche to enable stereo game sounds. Each session starts muted. The pond and editor are silent. The desktop versions support free camera movement and send the sound to PulseAudio or PipeWire.

Copy the address while a demo is open to link directly to it. Use the same fragments on the hosted site and in the single-file edition. The link identifies the demo. Save a garden separately to keep your edits.

| Demo | URL fragment |
| --- | --- |
| Koi Pond | `#play-pond` |
| Garden editor | `#play-garden` |
| Guard the Avocado | `#play-guard` |
| Avalanche | `#play-avalanche` |

- **Koi Pond** switches between Swim and Dart with a tap or Space. Press E to edit.
- **Garden editor** lets you plant, drag, erase, undo and redo. Choose Move and drag an object, or tap it and then its destination. Save downloads a `pond.json` file. Open reads one from the device. Save before closing the dialog.
- **Guard the Avocado** gives you ten throws to knock every red crate off the pedestal. Hitting the avocado with a thrown box loses the round.
- **Avalanche** starts with 300 tumbling boxes. Throw up to 40 more before restarting.

Use A and D to turn, P to pause and Escape to close. In the box games, click or tap to throw, or aim with the arrow keys and press Space. R restarts. In the editor, press 1, 2 or 3 for a lily, pad or stone. M moves, Backspace erases, Z undoes and Y redoes.

Browser gardens support version 1 JSON up to 64 KiB and 128 objects. Each object must be a lily, pad or stone with height between −2 and 2 and positive scale up to 2. Opening a file counts as one edit. An invalid file leaves the scene and both history stacks intact. To use a downloaded file on Linux, run `./dev pond --portable --garden ~/Downloads/pond.json` from the desktop engine directory.

## Build

Use [Blood 0.0.26 on `PATH` and a compatible Clang](../docs/build.md). Provide LLVM wasm-ld on PATH or set BLOOD_WASM_LD. The launcher can also locate the linker distributed with stable Rust on Linux.

- `./dev build` compiles three WebAssembly modules, generates the artwork and koi still, and writes the complete static site to `dist/`.
- `./dev test` typechecks the browser modules and tests the shared engine, game logic, solver, drawing, generated site and preview server.
- `./dev offline` builds a standalone page for local review. Set `TIMSHEL_FILE` to choose a path. The default is `Timshel.html`.
- `tools/package` delegates to the [repository packager](../tools/package). It tests the complete committed project and builds `Timshel.html`, `site.zip`, `source.zip` and `SHA256SUMS` in `../output/timshel-web/`. See [Publishing](../docs/publishing.md) for all requirements.
- `./dev art` also creates editable VectorCraft documents under `proofs/`. This optional step uses VectorCraft CLI 0.27.0 on PATH or the path supplied via VC. The normal build uses the Blood toolchain, a compatible Clang, a linker and the shell launcher.
- `./dev serve` builds and runs `preview/main.blood`. This is a local preview server for trusted project files. It closes connections after each request.

[Cloudflare Pages](../docs/publishing.md#update-cloudflare-pages) hosts the live demos. For other hosts, extract `site.zip` with `index.html` at the site root. Preserve relative paths and `notices.txt`. Serve WebAssembly as `application/wasm`, JavaScript as `text/javascript`, binary glTF as `model/gltf-binary` and MP4 as `video/mp4`. Enable byte ranges for streaming. If a server sends the complete movie on a range request, the player reuses that response for seeking.

The single-file edition embeds all four recordings. It decodes each film on demand. Where supported, the player feeds the MP4 fragments to a MediaSource and falls back to a local Blob if playback stalls. Film titles also work as direct links on the hosted page and downloads in the offline copy.

The field guide’s desktop commands run in `../blood-engine/`. The website includes the shared code and models and builds independently. [Timshel’s license](LICENSE) and [third-party notices](../THIRD_PARTY.md) accompany the sources. `delivery/policy.blood` calculates the hashes for the hosted and offline security policies. The preview serves only known site files to loopback hostnames.

### Refresh the examples

Run `tools/import` after changing the desktop engine, garden or models. It reads `../blood-engine` by default and accepts another trusted engine checkout as its last argument. It exports models with `dev props` and `dev garden`, then refreshes the shared Blood files, dependencies and notices. Use `tools/import --check` to compare instead of updating the web snapshot. Both modes build on the CPU.

To replace the films, first generate the woodcut masters with the desktop commands `./dev film`, `./dev film-pond` and `./dev web-clips` on supported hardware. Read the [AMD driver warning](../SECURITY.md#desktop-and-driver-safety) before recording. Then run `tools/import --films` here. This optional step transcodes excerpts with FFmpeg, ffprobe and ImageMagick. Follow with `./dev test` and `./dev build`.

### Rebuild the lettering

The web and desktop builds share Alder and Blackthorn. Web links use a third face, Alder Italic, with diamond dots, curved feet and a 12° slant. [The Blood drawing code](studio/links.blood) makes the red underline. CSS stretches a fresh copy under each line when a link wraps. Print and forced colors use a standard underline.

To recreate the original outlines, use Python 3.12 with the packages in [design/requirements.txt](design/requirements.txt) in a separate environment. Run `python design/typefaces.py` to write both TTF and WOFF2 files under `proofs/fonts/`. Compare the generated WOFF2s with `assets/` before replacing anything. [The desktop import tool](../blood-engine/tools/import-brand) reads the two upright faces and generated artwork.

### Rebuild the link preview

Run `./dev build` and open `dist/assets/timshel-social.png`. The [share print](studio/share.blood) reuses the wordmark outlines, mountain ridges, bridge stones and carved seal. [Blood rasterizes the drawing](studio/raster.blood) with 16 samples per pixel and writes a 1200 × 630 PNG. Check that the wordmark, sun and arch all fit inside the central 630 × 630 square for apps that crop the sides.

[The sharing tags](delivery/sharing.blood) give Open Graph and X readers the title, description, image and alt text in the initial HTML. Both hosts point to [the same print](https://timshel.build/assets/timshel-social.png). A visit to the page does not need to download it. The offline edition omits the tags and PNG.

## Source

- `studio/` draws the valley, ledge, crossing, seal and four instruments in Blood. It writes SVG for the web and command files for ArtCraft from the same shapes. The generator uses seeded grain, contour subdivision, half-plane clipping, insets, winding and scan lines. The seal and keystone share one set of contours. The new cuts differ slightly in grain and hatching from the original hand-edited edition kept in `design/`. Treat `proofs/` as generated output. Save any manual edits elsewhere.
- [The footer artwork](studio/links.blood) uses the same ink, paper and vermilion as the seal. A Git branch marks the repository and a drop over two ripples marks the Blood language. The inline field guide arrows live in `site/main.blood`. All three shapes travel with the page and leave the link names to the visible text.
- `site/main.blood` builds the HTML, embeds the instrument SVGs and the source of the throw, and assembles the distribution. The fonts, wordmark, favicon and CSS are source assets in `assets/`.
- `press/app.blood` owns page state and dispatches events. `press/host.blood` declares the browser interface. The compiler exports a startup function and an event handler from `press.wasm`. Blood owns playback state between calls via std.hot. The browser owns opaque DOM, Canvas and Path2D handles.
- `press/koi.blood` connects the stone's last splash to the model in `swimmer/`. The animation and skinning code also runs in the desktop engine. `plate/` draws the still used before the worker starts.
- `press/games.blood` owns the dialog controls. `arcade/` and `live/` run the games in a worker. The browser shares the desktop game rules in `guard/`, physics in `demo/`, fish movement in `pond/` and scene editing in `engine/`. The paths in the import script's `shared` array are refreshed from the native engine.
- `sound/` contains the engine's 48 kHz mixer and synthesis. `live/listen.blood` positions noises relative to the orbit camera and `sound/batch.blood` finishes each frame's sounds in the worker. Web Audio plays the overlapping stereo buffers, including their decay after a picture stops moving. No external audio files or desktop sound libraries are needed.
- `assets/browser.js` and `assets/worker.js` load WebAssembly and media, forward events, transfer pixel buffers and handle local files. The HTML includes a short boot guard for the first impression. No package manager or browser framework is required.
- `flight/main.blood` steps a spinning disc in bbox3d at 240 Hz and records every fourth step. Drag length sets release speed and direction sets the launch angle between −40° and 40°. Vertical travel also moves the release point above the water. Spin starts at 32 radians per second. A custom impulse approximates planing lift on shallow impacts. When the stone can no longer skip, bbox3d applies water drag and buoyancy. The side view exaggerates height and stone size for readability. `press/throw.blood` draws a separate wake and spray for each contact, including the final plunge, which does not count as a skip. The browser runs the solver, not the engine's native Linux graphics stack. The local copy of bbox3d 0.2.3 comes from blood-engine/third_party/systole/bbox3d. Keep its LICENSE and THIRD-PARTY-NOTICES.md with any updates. Both ship in notices.txt.

## Motion and fallback checks

1. Open the root page with motion enabled. Check the seven letterforms, the six valley silhouettes, the rising sun and the birds. Use the round skip and replay control. `press/print.blood` releases the temporary drawing surfaces after each impression.
2. Scroll in both directions. `press/bridge.blood` registers the same cut on each piece and its reflection. The timbers vanish after construction. A direct visit to #bridge should land on the completed span.
3. At rest, check the tapered ink strokes from row 260 through the arch to the throw diagram. `press/water.blood` measures the final channel against the diagram. Check pause and resume, including a resize while paused. Motion stops offscreen and in hidden tabs.
4. Drag the red stone and release. Drag farther for speed, up for a lob or down for a low throw. When the stone has focus, left and right adjust speed and up and down adjust angle. Enter or Space launches it and Escape cancels a drag. Try all speeds and step to the last frame. Each contact should leave a wake. At 12 m/s and 0° there should be four skips, followed by a plunge. Exercise all four instruments and repeat with reduced motion. `press/tools.blood` switches the controls to still poses.
5. Change the koi’s pace, show its joints and try both ends of the slider. Check that a real plunge triggers Dart when automatic motion is on.
6. Play every film and seek near the end. Open each demo from the program, try a pointer and the keyboard, then close it. A game should pause the film and stop its own worker when dismissed.
7. Save a garden, reopen it, undo and redo. A malformed JSON file should leave the edits intact. Repeat in the single-file edition with networking disabled.
8. Disable JavaScript or block press.wasm. The finished illustration, still koi, direct film links, source and field guide remain accessible. Interactive controls require JavaScript and WebAssembly.
9. Visit each demo fragment directly, then try Back, Forward, Escape and Close from an inline link. Check that focus returns to the launcher. Switching between the pond and its editor updates the link without adding a history step. Block live.wasm, choose Watch film and check that the chosen demo’s movie starts.
10. Enable sound, throw at each tower, pause, restart, mute and close. Open Avalanche and check that it starts muted again. With Web Audio unavailable the games still run.
11. Open each game, close it and check its selected title, poster, explanation and Blood function. Click the poster to play that title. Start the same game during playback and check that the film stays paused at the same frame. Repeat while the first request is pending and check that the poster remains clickable.
12. With motion enabled and a cold cache, open `#experiment` directly on a throttled connection. The production warning should stay in view when the bridge finishes loading. Check the heading again via the link beside the demos, with reduced motion and with JavaScript disabled.
13. Delay `press.wasm` or the browser module and visit `#engine`. Follow a game link before the Play buttons appear. Once the game opens, press Escape. The page should return to the original link with keyboard focus. Opening a shared game URL in a fresh tab should still return to the demo list.
