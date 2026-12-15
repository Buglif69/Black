#!/usr/bin/env python3
"""
Build the Metricool bulk-import CSV from a manifest.json plus a mapping of
clip key -> publicly hosted media URL (from host_media.py or a manual
Google Drive link the user pasted in).

Encodes every rule in references/metricool-csv-schema.md so nobody has to
remember them by hand:
  - TikTok is always FALSE unless the manifest explicitly says a TikTok
    Business account is connected (force-drafts the whole row otherwise)
  - video rows get "Instagram Post Type" = REEL (IG's API rejects a plain
    video POST)
  - image rows must be hosted as JPEG, not PNG (checked, not silently fixed
    — fix the source file and re-host if this fails)

Usage:
    python3 build_metricool_csv.py --manifest manifest.json --urls urls.json --out import.csv
"""
import argparse
import csv
import json
import os


def build_rows(manifest, urls, tiktok_connected=False):
    rows = []
    for clip in manifest["clips"]:
        key = clip["key"]
        if key not in urls:
            raise SystemExit(f"No hosted URL for clip '{key}' — host it first (see host_media.py)")
        url = urls[key]
        clip_type = clip.get("type", "video")

        if clip_type == "photo" and not url.lower().endswith((".jpg", ".jpeg")):
            raise SystemExit(
                f"Clip '{key}' is a photo post but its hosted URL isn't a .jpg/.jpeg "
                f"({url}). Instagram's API rejects PNG — convert and re-host."
            )

        networks = clip.get("networks", {"facebook": True, "instagram": True, "linkedin": True, "gbp": False})
        row = {
            "Text": clip.get("caption", clip.get("hook", "")),
            "Date": clip["schedule_date"],
            "Time": clip["schedule_time"],
            "Draft": "FALSE",
            "Facebook": "TRUE" if networks.get("facebook") else "FALSE",
            "Instagram": "TRUE" if networks.get("instagram") else "FALSE",
            "TikTok": "TRUE" if (networks.get("tiktok") and tiktok_connected) else "FALSE",
            "LinkedIn": "TRUE" if networks.get("linkedin") else "FALSE",
            "GBP": "TRUE" if networks.get("gbp") else "FALSE",
            "Picture Url 1": url,
        }
        if clip_type == "video":
            row["Instagram Post Type"] = "REEL"
        rows.append(row)
    return rows


def write_csv(rows, out_path):
    # Union of fieldnames across rows, keeping a stable preferred order,
    # since photo rows omit "Instagram Post Type" and video rows include it.
    preferred = ["Text", "Date", "Time", "Draft", "Facebook", "Instagram",
                 "TikTok", "LinkedIn", "GBP", "Picture Url 1", "Instagram Post Type"]
    fieldnames = [f for f in preferred if any(f in r for r in rows)]
    with open(out_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows:
            writer.writerow(r)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--urls", required=True, help="JSON file: {\"clip_key\": \"https://...\", ...}")
    ap.add_argument("--out", required=True)
    ap.add_argument("--tiktok-connected", action="store_true",
                     help="Only set if a TikTok Business account is actually connected in Metricool")
    args = ap.parse_args()

    with open(args.manifest) as f:
        manifest = json.load(f)
    with open(args.urls) as f:
        urls = json.load(f)

    rows = build_rows(manifest, urls, tiktok_connected=args.tiktok_connected)
    write_csv(rows, args.out)
    print(f"OK  {args.out}  ({len(rows)} rows)")


if __name__ == "__main__":
    main()
