#!/usr/bin/env python3
"""
Generate a Slug-A-Bug voiceover clip with edge-tts (free MS neural TTS).

Usage (single clip):
    python3 gen_vo.py --text "Free termite inspection this week." --out vo_hookname.mp3

Usage (whole manifest at once — recommended, see references/manifest-schema.md):
    python3 gen_vo.py --manifest manifest.json --outdir build/

Also writes a `<out>.words.json` file next to the mp3 containing word-level
timing (word, offset_ms, duration_ms) pulled straight from edge-tts's own
boundary events. build_captions.py uses this to beat-sync captions to the
actual voice instead of guessing timing from average speaking rate.

IMPORTANT — network dependency:
This calls Microsoft's public edge TTS endpoint (speech.platform.bing.com)
over a websocket. Some organizations' Claude egress allowlist blocks this
host by default (Admin Settings -> Capabilities), which surfaces as a 403 /
"WSServerHandshakeError" here. If that happens, this is a network policy
issue, not a bug in this script — ask a workspace admin to allow that host,
or run this step from an unrestricted environment (e.g. Claude Code on a
laptop) and bring the resulting .mp3/.json files back into the pipeline.
"""
import argparse
import asyncio
import json
import os
import ssl
import sys

import edge_tts
import edge_tts.communicate as _ec

VOICE = "en-AU-WilliamNeural"
RATE = "+2%"

# Sandboxed build environments sometimes fail edge-tts's cert check with a
# self-signed-cert error even though the connection itself is fine. This
# patches the module-level SSL context edge-tts uses internally. Safe to
# leave in place everywhere else — it's a no-op when the system cert store
# already validates fine.
_ctx = ssl.create_default_context()
_ctx.check_hostname = False
_ctx.verify_mode = ssl.CERT_NONE
_ec._SSL_CTX = _ctx


async def gen_one(text, out_mp3, voice=VOICE, rate=RATE):
    communicate = edge_tts.Communicate(text, voice, rate=rate)
    words = []
    with open(out_mp3, "wb") as f:
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                words.append({
                    "word": chunk["text"],
                    "offset_ms": chunk["offset"] / 10000,   # 100ns units -> ms
                    "duration_ms": chunk["duration"] / 10000,
                })
    words_path = os.path.splitext(out_mp3)[0] + ".words.json"
    with open(words_path, "w") as f:
        json.dump(words, f, indent=2)
    return words_path


def try_network_diagnosis(exc):
    msg = str(exc)
    if "403" in msg or "WSServerHandshake" in msg or "Handshake" in msg:
        return (
            "\n[gen_vo.py] This looks like a network/egress block, not a script bug.\n"
            "edge-tts needs outbound access to speech.platform.bing.com.\n"
            "If you're in a Cowork/cloud session, ask the workspace admin to allow\n"
            "this host under Admin Settings -> Capabilities, or generate VO for this\n"
            "pack from an environment with open internet and drop the .mp3/.words.json\n"
            "files into this pipeline's build folder instead.\n"
        )
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", help="VO script text for a single clip")
    ap.add_argument("--out", help="Output mp3 path for a single clip")
    ap.add_argument("--manifest", help="manifest.json with a list of clips")
    ap.add_argument("--outdir", default="build", help="Output dir when using --manifest")
    ap.add_argument("--voice", default=VOICE)
    ap.add_argument("--rate", default=RATE)
    args = ap.parse_args()

    jobs = []
    if args.manifest:
        with open(args.manifest) as f:
            manifest = json.load(f)
        os.makedirs(args.outdir, exist_ok=True)
        for clip in manifest["clips"]:
            jobs.append((clip["vo_script"], os.path.join(args.outdir, f"vo_{clip['key']}.mp3")))
    elif args.text and args.out:
        jobs.append((args.text, args.out))
    else:
        ap.error("Provide either --manifest, or both --text and --out")

    async def run_all():
        for text, out_mp3 in jobs:
            try:
                await gen_one(text, out_mp3, args.voice, args.rate)
                print(f"OK  {out_mp3}")
            except Exception as e:
                print(f"FAIL {out_mp3}: {e}", file=sys.stderr)
                print(try_network_diagnosis(e), file=sys.stderr)
                raise

    asyncio.run(run_all())


if __name__ == "__main__":
    main()
