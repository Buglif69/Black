#!/usr/bin/env python3
"""
Temp-host finished clips so Metricool's CSV importer can fetch them by URL.

uguu.se links expire in 48 hours — see references/pitfalls.md. The hard
rule this script exists to make easy to follow: whatever you host, import
the CSV into Metricool THE SAME DAY. Metricool copies media to its own
servers at import time; once that happens the temp link no longer matters.
If import is delayed past the expiry window, every affected post shows a
dead-media warning and won't publish.

Google Drive is the no-expiry alternative but has no write API here — it
needs a human to drag files into the shared Drive folder. If that's the
plan, skip this script and just collect the Drive share links manually
into the same urls.json shape this script produces.

Usage:
    python3 host_media.py --files final/*.mp4 --out urls.json
"""
import argparse
import glob
import json
import os
import subprocess


def upload_one(path):
    result = subprocess.run(
        ["curl", "-s", "-F", f"files[]=@{path}", "https://uguu.se/upload"],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"curl failed for {path}: {result.stderr}")
    data = json.loads(result.stdout)
    return data["files"][0]["url"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--files", nargs="+", required=True, help="glob patterns or file paths")
    ap.add_argument("--out", required=True, help="urls.json output, keyed by clip filename stem")
    args = ap.parse_args()

    files = []
    for pattern in args.files:
        matches = sorted(glob.glob(pattern))
        files.extend(matches if matches else [pattern])
    if not files:
        raise SystemExit("No files matched.")

    urls = {}
    for path in files:
        key = os.path.splitext(os.path.basename(path))[0]
        try:
            url = upload_one(path)
            urls[key] = url
            print(f"OK  {key} -> {url}")
        except Exception as e:
            print(f"FAIL {key}: {e}")

    with open(args.out, "w") as f:
        json.dump(urls, f, indent=2)
    print(f"\nWrote {args.out} — REMINDER: import into Metricool TODAY, this link dies in 48h.")


if __name__ == "__main__":
    main()
