#!/usr/bin/env python3
"""
Build a labeled contact sheet (grid of thumbnails, filename under each) so
a human/Claude can actually SEE every clip's real content before writing
copy (intake) or before packaging (QC). This step exists because filenames
lie — see references/pitfalls.md, "a vent turned out to be a chewed rodent
bait box."

Works on a mix of images and videos (grabs the video's mid-point frame via
ffprobe+ffmpeg automatically).

Usage:
    python3 contact_sheet.py --inputs raw/*.mov raw/*.jpg --out contact_sheet.png
    python3 contact_sheet.py --inputs build/*.mp4 --out qc_sheet.png --cols 4
"""
import argparse
import glob
import os
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont, ImageOps

from pipeline_lib import FONT_REGULAR, run, ffprobe_duration

VIDEO_EXT = {".mov", ".mp4", ".m4v", ".avi", ".mkv"}


def midpoint_frame(video_path, out_jpg):
    dur = ffprobe_duration(video_path)
    run([
        "ffmpeg", "-y", "-ss", str(dur / 2), "-i", video_path,
        "-frames:v", "1", "-q:v", "2", out_jpg,
    ])
    return out_jpg


def load_thumb(path, tmpdir, thumb_size=(300, 533)):
    ext = os.path.splitext(path)[1].lower()
    if ext in VIDEO_EXT:
        jpg = os.path.join(tmpdir, os.path.basename(path) + ".jpg")
        midpoint_frame(path, jpg)
        img = Image.open(jpg)
    else:
        img = Image.open(path)
        img = ImageOps.exif_transpose(img)
    return ImageOps.fit(img.convert("RGB"), thumb_size)


def build_contact_sheet(inputs, out_path, cols=3, thumb_size=(300, 533)):
    with tempfile.TemporaryDirectory() as tmpdir:
        thumbs = [(p, load_thumb(p, tmpdir, thumb_size)) for p in inputs]

        label_h = 34
        cell_w, cell_h = thumb_size[0] + 20, thumb_size[1] + label_h + 20
        rows = (len(thumbs) + cols - 1) // cols
        sheet = Image.new("RGB", (cell_w * cols, cell_h * rows), (30, 30, 30))
        draw = ImageDraw.Draw(sheet)
        f = ImageFont.truetype(FONT_REGULAR, 16)

        for i, (path, thumb) in enumerate(thumbs):
            r, c = divmod(i, cols)
            x, y = c * cell_w + 10, r * cell_h + 10
            sheet.paste(thumb, (x, y))
            label = os.path.basename(path)
            if len(label) > 34:
                label = label[:31] + "..."
            draw.text((x, y + thumb_size[1] + 6), label, font=f, fill=(255, 255, 255))

        sheet.save(out_path)
    return out_path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inputs", nargs="+", required=True, help="glob patterns or file paths")
    ap.add_argument("--out", required=True)
    ap.add_argument("--cols", type=int, default=3)
    args = ap.parse_args()

    files = []
    for pattern in args.inputs:
        matches = sorted(glob.glob(pattern))
        files.extend(matches if matches else [pattern])
    if not files:
        raise SystemExit("No input files matched.")

    build_contact_sheet(files, args.out, cols=args.cols)
    print(f"OK  {args.out}  ({len(files)} items — VIEW this before writing copy or packaging)")


if __name__ == "__main__":
    main()
