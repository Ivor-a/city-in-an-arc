---
name: city-in-an-arc
description: Create a short place portrait with arc match cuts, an original score and Chinese/English captions. Use for 一条弧线看城市、圆弧美学、城市弧度、Claude 风格城市宣传片 or a travel film that matches one contour across landscapes, food and everyday objects.
---

# City in an Arc

Make a sequence of original shots where a different physical edge lands at the same point on every cut. Deliver the rendered film, a contact sheet and the editable shot list. The bundled renderer works locally. It does not buy generations or publish anything.

## Design the cuts

1. Pick an opening that could only belong to the place. Follow a local material across changes of scale. For Yunnan, a tea hill becomes a leaf, then a pressed cake and a cup. For the Netherlands, a dike leads to a bicycle rim, a petal and a flower field.
2. Build a short table of shot, edge, action, caption pair and cut time. Name the actual edge in each brief. A generic prompt for a circular composition often produces a floating ball or circular matte. Use an overhead bend for infrastructure, a low rim for food and a long lens for hills. Reserve quiet space above the crest.
3. A useful starting rhythm at 24 fps is 36, 36, 24 frames to establish the shape, then 12–18 frames per cut, with one longer action before a run of quick details. Give the final place name about 4 seconds. At 120 BPM a beat spans 12 frames. A 20 s film has 480 frames, with the final shot starting at frame 384. Fit the actual score. For a paired edition, share cut times and pair related subjects, such as a tea bowl with a coffee cup.
4. Use original or cleared music. With generated imagery, describe the result as an interpretation. Check place names and cultural details. Avoid invented precise landmark claims when the image only suggests a region.

## Generate or select plates

Attach [guide.png](assets/guide.png) to each image generation as a composition reference. The editable [guide.svg](assets/guide.svg) shows the same geometry. Use the provider's current reference syntax. Reuse the geometry, not a previous scene's colors or contents.

**Image prompt**

> Make one full-bleed 16:9 photograph. Use the attached two-tone guide only for framing, replacing both fields with the photograph. The upper edge of [specific object] rises from 74% of frame height at the left border to 44% at center and descends to 74% at right. Crop it beyond both sides and the bottom. [Scale, surface detail, local cue, light and background.] Keep the upper center quiet. No printed guide, text, logo, planet effect or circular border.

**中文画面模板**

> 生成一张铺满横屏的 16:9 摄影画面。参考图只规定构图，用真实场景填满两个色块。[具体物体] 的上沿从左侧画高 74% 处升到中央 44%，再落至右侧 74% 处。主体延伸出左右和底边。[景别、材质、当地细节、光线和背景]。上方中央留白，去掉辅助线、文字、标识和圆形边框。

Start with contrasting wide and macro shots. Inspect the apex, edge heights and text clearance before making the set. If using Renoise, check live model support and price against the current user's budget. Sum all batches including retries. This skill carries no credit allowance. The examples used GPT Image 2.6 Sunburst for plates, Seedance 2.5 Flash for motion and Suno V6 for instrumentals. Equivalent tools or existing local media work too.

Animate the anchors where movement matters. For each one, use its approved image as the first frame. Prompt only the physical action and camera constraint, for example “One cyclist pedals left across the bridge. Wheels turn, coat flutters. Locked camera, preserve the contour, no cuts or titles.” Scrub the result and trim before drift. Use high-detail stills for the short texture cuts.

## Assemble

Use Python 3.10+, Pillow, FFmpeg with libx264 and ffprobe. On macOS the renderer uses Songti and Baskerville. On Linux use Noto Serif CJK Bold and DejaVu Serif. Alternatively set ARC_FONT_ZH and ARC_FONT_EN to the full paths of single-face font files. Check the rendered glyphs.

Write cut.json next to the 16:9 assets and the mixed music. Paths resolve from that JSON. Use positive integer frame counts. The final row receives the larger title, seal and fade.

```json
{
  "music": "score.wav",
  "shots": [
    {"file":"hill.mp4","frames":36,"zh":"茶山","en":"Tea hills","start":0.25,"ink":"dark"},
    {"file":"leaf.png","frames":18,"zh":"春芽","en":"First flush","crest":0.42},
    {"file":"night.mp4","frames":96,"zh":"云南","en":"Yunnan"}
  ]
}
```

- `start` is the source in-point in seconds for video. Allow enough footage for the requested frames. The renderer uses only the mixed soundtrack.
- `crest` is the measured height of the apex divided by source height, default 0.44. The renderer crops around it to keep the apex at 44%. Reframe or replace badly mismatched shots.
- Set `ink` to `dark` on bright backgrounds. Otherwise text is ivory. Keep both lines short. Inspect accents and punctuation.
- Pass a fresh output path. The renderer overwrites its output and produces 1920×1080 H.264 with 48 kHz stereo AAC.

Run these commands from the skill directory, substituting the project paths.

```sh
python3 scripts/render.py /path/to/cut.json /path/to/film.mp4
ffmpeg -v error -xerror -i /path/to/film.mp4 -f null -
ffprobe -v error -show_entries stream=codec_name,duration,nb_frames,width,height /path/to/film.mp4
ffmpeg -v error -i /path/to/film.mp4 -vf 'fps=4,scale=320:-2,tile=5x4' -q:v 2 /path/to/check-%02d.jpg
```

Watch the cuts at normal speed, then compare frames across the shortest transitions. Fix jumping edges, unreadable labels and clips that lose the intended motion. Listen through the end. Check the actual duration against the sum of frames divided by 24, and disclose upscaled sources or unresolved visual issues.
