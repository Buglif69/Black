#!/usr/bin/env python3
"""
Build the background clip for a PHOTO-based source: center-crop to 9:16 at
high resolution, then a slow Ken Burns push-in via ffmpeg zoompan. No text,
captions or audio yet — composite_final.py adds those next.

Usage:
    python3 make_base_photo.py --photo raw/vent1.jpg --duration 6.8 --out build/base_vent.mp4
"""
import argparse

from PIL import Image, ImageOps

from pipeline_lib import run, CANVAS_W, CANVAS_H

HI_RES = (CANVAS_W * 2, CANVAS_H * 2)  # 2160x3840 — crop at 2x for a crisp zoom
FPS = 30


def crop_photo(src, out_jpg, size=HI_RES):
    img = Image.open(src)
    img = ImageOps.exif_transpose(img)  # respect EXIF rotation
    img = ImageOps.fit(img.convert("RGB"), size)  # center-crop to exact 9:16
    img.save(out_jpg, quality=95)
    return out_jpg


def make_base_photo(photo_path, duration_s, out_path, cropped_jpg=None, zoom_rate=0.0006):
    cropped_jpg = cropped_jpg or (out_path + ".cropped.jpg")
    crop_photo(photo_path, cropped_jpg)

    frames = max(1, int(round(duration_s * FPS)))
    run([
        "ffmpeg", "-y", "-loop", "1", "-i", cropped_jpg,
        "-vf", f"zoompan=z='1+{zoom_rate}*on':d={frames}:s={CANVAS_W}x{CANVAS_H}:fps={FPS}",
        "-t", str(duration_s), "-pix_fmt", "yuv420p", out_path,
    ])
    return out_path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--photo", required=True)
    ap.add_argument("--duration", type=float, required=True, help="seconds")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    make_base_photo(args.photo, args.duration, args.out)
    print(f"OK  {args.out}")


if __name__ == "__main__":
    main()
