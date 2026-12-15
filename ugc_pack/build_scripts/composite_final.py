#!/usr/bin/env python3
"""
Shared finishing step for both photo- and video-based clips: composite the
text overlay PNG, burn in the SRT captions, and mux the VO audio track onto
a pre-built base clip (from make_base_photo.py or make_base_video.py).

Captions are burned white with a black outline in the bottom-third safe
zone (MarginV=64) so they never collide with the CTA pill above them.

Usage:
    python3 composite_final.py --base build/base_vent.mp4 --overlay build/overlay_vent.png \
        --captions build/captions_vent.srt --audio build/vo_vent.mp3 --out final/vent.mp4
"""
import argparse
import os

from pipeline_lib import run, ffprobe_duration

SUBTITLE_STYLE = (
    "FontName=Liberation Sans,Bold=1,Fontsize=13,"
    "PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,"
    "BorderStyle=1,Outline=2,Shadow=0,MarginV=64,Alignment=2"
)


def composite_final(base_video, overlay_png, captions_srt, vo_audio, out_path):
    # subtitles filter treats ':' as an option separator, so escape any in
    # the path (rare on linux, but cheap insurance) by using an absolute
    # path with no colons and passing it via the `filename=` kwarg.
    srt_arg = os.path.abspath(captions_srt).replace(":", "\\:")

    filter_complex = (
        f"[0:v][1:v]overlay=0:0[ov];"
        f"[ov]subtitles=filename='{srt_arg}':force_style='{SUBTITLE_STYLE}'[vout]"
    )

    run([
        "ffmpeg", "-y",
        "-i", base_video, "-i", overlay_png, "-i", vo_audio,
        "-filter_complex", filter_complex,
        "-map", "[vout]", "-map", "2:a",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
        "-shortest", out_path,
    ])
    return out_path


def qc_check(video_path, expected_audio_path):
    v_dur = ffprobe_duration(video_path)
    a_dur = ffprobe_duration(expected_audio_path)
    diff = abs(v_dur - a_dur)
    return {"video_duration": v_dur, "audio_duration": a_dur, "diff_seconds": diff, "ok": diff < 1.0}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--overlay", required=True)
    ap.add_argument("--captions", required=True)
    ap.add_argument("--audio", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    composite_final(args.base, args.overlay, args.captions, args.audio, args.out)
    qc = qc_check(args.out, args.audio)
    print(f"OK  {args.out}  duration={qc['video_duration']:.2f}s "
          f"(audio={qc['audio_duration']:.2f}s, diff={qc['diff_seconds']:.2f}s) "
          f"{'PASS' if qc['ok'] else 'CHECK MANUALLY'}")


if __name__ == "__main__":
    main()
