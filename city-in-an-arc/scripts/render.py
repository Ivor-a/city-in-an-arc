#!/usr/bin/env python3
"""Render a 24 fps arc montage. All inputs are local and relative to the shot list."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1920, 1080, 24
FF = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin"]
MAC = Path("/System/Library/Fonts/Supplemental")


def font(lang, size):
    override = os.getenv("ARC_FONT_" + lang)
    if override:
        return ImageFont.truetype(override, size)
    if lang == "ZH":
        if (MAC / "Songti.ttc").exists():
            return ImageFont.truetype(str(MAC / "Songti.ttc"), size, index=1)
        return ImageFont.truetype("NotoSerifCJK-Bold.ttc", size, index=2)
    if (MAC / "Baskerville.ttc").exists():
        return ImageFont.truetype(str(MAC / "Baskerville.ttc"), size, index=4)
    return ImageFont.truetype("DejaVuSerif.ttf", size)


def lettering(shot, closing, path):
    """Draw a transparent type layer. The photographed contour remains unmarked."""
    dark = shot.get("ink") == "dark"
    color = "#211F1B" if dark else "#FFF8E7"
    layer = Image.new("RGBA", (W, 480))
    draw = ImageDraw.Draw(layer)

    def line(text, face, y, tracking):
        widths = [face.getlength(c) for c in text]
        total = sum(widths) + tracking * (len(text) - 1)
        if total > W * .86:
            raise ValueError(f"Shorten this caption: {text}")
        x = (W - total) / 2
        for c, width in zip(text, widths):
            draw.text((x, y), c, color, font=face, anchor="ls")
            x += width + tracking
        return int((W + total) / 2)

    end = line(shot["zh"], font("ZH", 150 if closing else 78),
               298 if closing else 258, 24 if closing else 9)
    line(shot["en"].upper(), font("EN", 32 if closing else 28),
         366 if closing else 316, 7 if closing else 3)
    if closing:
        x = end + 16
        draw.rounded_rectangle((x, 171, x+43, 240), 5, fill="#CA442C")
        draw.ellipse((x+15, 182, x+27, 194), fill=color)
        for y in (201, 210, 219):
            draw.arc((x+3, y, x+40, y+30), 201, 339, color, 3)
    if not dark:
        shadow = Image.new("RGBA", layer.size)
        shadow.putalpha(layer.getchannel("A").filter(ImageFilter.GaussianBlur(5)).point(lambda a: a*.82))
        layer = Image.alpha_composite(shadow, layer)
    layer.save(path)


def shot_filter(shot, closing):
    frames = shot["frames"]
    crest = shot.get("crest", .44)
    # Keep the physical crest on the same scanline even during the push-in.
    zoom = max(.44/crest, .56/(1-crest)) + .004
    if Path(shot["file"]).suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
        picture = (
            f"scale=6144:3456:flags=bicubic,format=yuv444p,"
            f"zoompan=z='{zoom}+.032*on/{frames}':x='(iw-iw/zoom)/2':"
            f"y='ih*({crest}-.44/zoom)':d={frames}:s={W}x{H}:fps={FPS}"
        )
    else:
        size = round(zoom * W / 16)
        picture = (
            f"fps={FPS},trim=end_frame={frames},setpts=PTS-STARTPTS,"
            f"scale={size*16}:{size*9}:flags=lanczos,"
            f"crop={W}:{H}:(iw-ow)/2:ih*{crest}-oh*.44,unsharp=5:5:0.42"
        )
    caption = "format=rgba"
    if closing:
        duration = frames / FPS
        picture += f",fade=out:st={duration*.42}:d={duration*.54}:color=0x080F18"
        caption += f",fade=in:st=0.15:d=0.48:alpha=1,fade=out:st={duration-.4}:d=0.38:alpha=1"
    return (f"[0:v]{picture},setsar=1[bg];[1:v]{caption}[type];"
            "[bg][type]overlay=shortest=1:format=yuv444,format=yuv420p")


def render(manifest, output, tmp):
    spec = json.loads(manifest.read_text(encoding="utf-8"))
    root = manifest.parent
    shots = spec["shots"]
    for shot in shots:
        if not isinstance(shot["frames"], int) or shot["frames"] < 1:
            raise ValueError("Shot lengths must be positive whole frames")
        if not 0 < shot.get("crest", .44) < 1:
            raise ValueError("crest must be a fraction of frame height")
    for name in [s["file"] for s in shots] + [spec["music"]]:
        if not (root / name).is_file():
            raise FileNotFoundError(root / name)
    duration = sum(s["frames"] for s in shots) / FPS
    mix = f"apad,atrim=duration={duration},afade=out:st={duration-.6}:d=0.6"
    encode = FF + [
        "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-i", str(root / spec["music"]),
        "-map", "0:v", "-map", "1:a", "-af", mix,
        "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", str(output)
    ]
    with subprocess.Popen(encode, stdin=subprocess.PIPE) as out:
        title = tmp / "type.png"
        for i, shot in enumerate(shots):
            last = i == len(shots) - 1
            lettering(shot, last, title)
            cmd = FF + [
                "-ss", str(shot.get("start", 0)), "-i", str(root / shot["file"]),
                "-loop", "1", "-framerate", str(FPS), "-i", str(title),
                "-filter_complex", shot_filter(shot, last), "-frames:v", str(shot["frames"]),
                "-an", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"
            ]
            # Stream into one encode. Reject a short source before it can shift later cuts.
            count = 0
            with subprocess.Popen(cmd, stdout=subprocess.PIPE) as clip:
                while chunk := clip.stdout.read(1024*1024):
                    count += len(chunk)
                    out.stdin.write(chunk)
            if clip.returncode or count != shot["frames"] * W * H * 3 // 2:
                raise ValueError(f"Insufficient frames for {shot['file']} at {shot.get('start', 0)}s")
        out.stdin.close()
        if out.wait():
            raise RuntimeError("FFmpeg encoding failed")
    return duration


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(dir=args.output.parent) as folder:
        temp = Path(folder) / "movie.mp4"
        duration = render(args.manifest, temp, Path(folder))
        temp.replace(args.output)
    print(f"{args.output}  {W}×{H}  {FPS} fps  {duration:.3f}s")
