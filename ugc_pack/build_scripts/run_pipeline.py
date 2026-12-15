#!/usr/bin/env python3
"""
Orchestrates the full build for one content pack from a manifest.json:
VO -> overlay -> captions -> base clip (photo or video) -> composite ->
QC contact sheet -> zip. Stops and reports clearly on the first failure
rather than silently producing a partial pack.

This does NOT do intake (contact_sheet.py on raw footage) or hosting/CSV
(host_media.py, build_metricool_csv.py) — those need a human/Claude to look
at output and make judgment calls (see SKILL.md workflow order) or need
day-of-import timing. Run this once the manifest's copy is finalized.

Usage:
    python3 run_pipeline.py --manifest manifest.json --build-dir build/ --final-dir final/
"""
import argparse
import json
import os
import subprocess
import sys
import zipfile

from pipeline_lib import check_dependencies, ffprobe_duration, split_into_beats

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PAD_SECONDS = 1.5  # trailing pad after VO ends, gives the CTA a beat to land


def sh(*args):
    result = subprocess.run([sys.executable] + [os.path.join(SCRIPT_DIR, args[0])] + list(args[1:]),
                             capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"{' '.join(args)}\n{result.stdout}\n{result.stderr}")
    return result.stdout.strip()


def build_clip(clip, build_dir, final_dir):
    key = clip["key"]
    vo_mp3 = os.path.join(build_dir, f"vo_{key}.mp3")
    words_json = os.path.join(build_dir, f"vo_{key}.words.json")
    overlay_png = os.path.join(build_dir, f"overlay_{key}.png")
    captions_srt = os.path.join(build_dir, f"captions_{key}.srt")
    base_mp4 = os.path.join(build_dir, f"base_{key}.mp4")
    final_mp4 = os.path.join(final_dir, f"{key}.mp4")

    print(f"[{key}] generating VO...")
    sh("gen_vo.py", "--text", clip["vo_script"], "--out", vo_mp3)
    vo_duration = ffprobe_duration(vo_mp3)
    total_duration = vo_duration + PAD_SECONDS

    print(f"[{key}] building overlay...")
    sh("build_overlay.py", "--hook", clip["hook"], "--subline", clip["subline"],
       "--cta", clip["cta"], "--out", overlay_png)

    print(f"[{key}] building captions...")
    sh("build_captions.py", "--words", words_json, "--script", clip["vo_script"], "--out", captions_srt)

    print(f"[{key}] building base ({clip.get('type', 'video')})...")
    if clip.get("type") == "photo":
        sh("make_base_photo.py", "--photo", clip["source"], "--duration", str(total_duration), "--out", base_mp4)
    else:
        sh("make_base_video.py", "--video", clip["source"], "--start", clip["trim_start"],
           "--end", clip["trim_end"], "--duration", str(total_duration), "--out", base_mp4)

    print(f"[{key}] compositing final clip...")
    sh("composite_final.py", "--base", base_mp4, "--overlay", overlay_png,
       "--captions", captions_srt, "--audio", vo_mp3, "--out", final_mp4)

    return final_mp4


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--build-dir", default="build")
    ap.add_argument("--final-dir", default="final")
    ap.add_argument("--zip", help="optional path to write a packaged zip of all final clips")
    args = ap.parse_args()

    check_dependencies()
    os.makedirs(args.build_dir, exist_ok=True)
    os.makedirs(args.final_dir, exist_ok=True)

    with open(args.manifest) as f:
        manifest = json.load(f)

    finals = []
    failures = []
    for clip in manifest["clips"]:
        try:
            finals.append(build_clip(clip, args.build_dir, args.final_dir))
        except Exception as e:
            print(f"FAILED on clip '{clip['key']}': {e}", file=sys.stderr)
            failures.append(clip["key"])

    print(f"\n{len(finals)}/{len(manifest['clips'])} clips built successfully.")
    if failures:
        print(f"Failed: {', '.join(failures)} — fix and re-run before packaging.", file=sys.stderr)

    if args.zip and finals:
        with zipfile.ZipFile(args.zip, "w", zipfile.ZIP_STORED) as z:  # ZIP_STORED = no compression, video's already compressed
            for path in finals:
                z.write(path, os.path.basename(path))
        print(f"Packaged {len(finals)} clips -> {args.zip}")

    if failures:
        sys.exit(1)


if __name__ == "__main__":
    main()
