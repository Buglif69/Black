#!/usr/bin/env python3
"""
Build the background clip for a VIDEO-based source: cut the chosen segment,
scale+crop to fill 1080x1920 (this also correctly resolves iPhone rotation
metadata — don't add manual rotation filters unless you've confirmed the
frame actually looks wrong after this step), and freeze-pad the tail if the
segment is shorter than the target duration (never loop/stretch — a frozen
last frame reads as intentional, a stretched one looks broken).

Usage:
    python3 make_base_video.py --video raw/clip.mov --start 00:00:02 --end 00:00:08 \
        --duration 6.8 --out build/base_clip.mp4
"""
import argparse

from pipeline_lib import run, ffprobe_duration, CANVAS_W, CANVAS_H


def make_base_video(video_path, start, end, target_duration_s, out_path):
    trimmed = out_path + ".trimmed.mp4"
    cmd = ["ffmpeg", "-y", "-ss", start, "-to", end, "-i", video_path]
    cmd += [
        "-vf", f"scale={CANVAS_W}:{CANVAS_H}:force_original_aspect_ratio=increase,"
               f"crop={CANVAS_W}:{CANVAS_H}",
        "-an", "-pix_fmt", "yuv420p", trimmed,
    ]
    run(cmd)

    segment_len = ffprobe_duration(trimmed)
    pad_needed = target_duration_s - segment_len

    if pad_needed > 0.05:
        pad_frames = int(round(pad_needed * 30))
        run([
            "ffmpeg", "-y", "-i", trimmed,
            "-vf", f"tpad=stop_mode=clone:stop_duration={pad_needed}",
            "-t", str(target_duration_s), "-pix_fmt", "yuv420p", out_path,
        ])
    else:
        # segment already >= target — just trim to exact target duration
        run(["ffmpeg", "-y", "-i", trimmed, "-t", str(target_duration_s),
             "-pix_fmt", "yuv420p", out_path])
    return out_path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--start", required=True, help="ffmpeg -ss timestamp, e.g. 00:00:02")
    ap.add_argument("--end", required=True, help="ffmpeg -to timestamp, e.g. 00:00:08")
    ap.add_argument("--duration", type=float, required=True, help="target total seconds")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    make_base_video(args.video, args.start, args.end, args.duration, args.out)
    print(f"OK  {args.out}")


if __name__ == "__main__":
    main()
