# Timshel films

Timshel draws its games in ink and vermilion. Its game engine, shader compiler and AMD graphics driver are written in Blood. These clips come from the native renderer on Linux. Each one can play in an ordinary video element independent of the interactive browser games.

Each MP4 is silent H.264 at 1280 × 720 and 30 frames per second. Each WebP has the same dimensions. Koi Pond is the seamless loop. The other three have a beginning and an end.

| File stem | Duration | Suggested caption |
| --- | --- | --- |
| `pond-web` | 12 s | Three koi swim under the lilies. Blood generates the model, bends its ten-joint skeleton and draws the ripples and shadows. |
| `pond-editor-web` | 10 s | Place a lily pad, move it, add a flower and see the fish swim past. The demo uses the same controls as the live editor. |
| `guard-web` | 11 s | Clear the crates in ten throws without hitting the avocado. The game plays itself through its regular physics and scoring rules. |
| `avalanche-web` | 8 s | Three hundred boxes fall onto an avocado. The physics engine handles collisions with the fruit, the ground and the other boxes. |

## Using a clip

Copy the selected MP4 and WebP to the site's public media folder. The player below lets visitors choose when to start and stop. Change both filenames and the label for another clip, and remove `loop` for the three demonstrations.

```html
<video controls muted playsinline loop preload="none"
       width="1280" height="720" style="max-width:100%;height:auto"
       poster="/media/pond-web.webp" aria-label="Three koi swim among lily pads">
  <source src="/media/pond-web.mp4" type="video/mp4">
  <a href="/media/pond-web.mp4">Watch Koi Pond</a>
</video>
```

The koi and garden are original procedural assets. The avocado is the Khronos Avocado glTF sample (CC0). The bridge seal, valley, Alder and Blackthorn typefaces come from the Timshel site. This archive contains the rendered lettering and artwork.
