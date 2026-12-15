#!/usr/bin/env python3
"""
Build a beat-synced SRT caption file from a VO script + the word-timing
JSON that gen_vo.py produces (real word offsets from edge-tts, not a guess).

Captions are 2-3 short BEATS (matching split_into_beats), not word-for-word
subtitles — this reads as a bold statement-style caption, not a transcript.

Usage:
    python3 build_captions.py --words vo_hookname.words.json \
        --script "This looked like a vent. It was actually a bait box." \
        --out captions_hookname.srt
"""
import argparse

from pipeline_lib import split_into_beats
import json


def ms_to_srt_time(ms):
    h = int(ms // 3600000)
    ms %= 3600000
    m = int(ms // 60000)
    ms %= 60000
    s = int(ms // 1000)
    msec = int(ms % 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{msec:03d}"


def build_captions(script_text, words, out_srt, tail_pad_ms=300):
    """
    words: list of {"word": str, "offset_ms": float, "duration_ms": float}
    from edge-tts word-boundary events, in spoken order.
    """
    beats = split_into_beats(script_text)
    # Distribute words across beats by proportional word-count, matching
    # the same split points split_into_beats used on the text.
    total_words = sum(len(b.split()) for b in beats)
    if total_words == 0 or not words:
        raise RuntimeError("No words/beats to caption")

    entries = []
    w_idx = 0
    for beat in beats:
        n = max(1, len(beat.split()))
        chunk = words[w_idx: w_idx + n] if w_idx < len(words) else []
        if not chunk:
            # ran out of word timings (script/VO mismatch) — fall back to
            # spacing evenly after the last known timestamp
            last_end = entries[-1][1] if entries else 0
            start, end = last_end, last_end + 1500
        else:
            start = chunk[0]["offset_ms"]
            end = chunk[-1]["offset_ms"] + chunk[-1]["duration_ms"] + tail_pad_ms
        entries.append([start, end, beat])
        w_idx += n

    # Only the LAST beat gets the trailing pad — an intermediate beat's
    # padded end previously overran the next beat's real start, producing
    # overlapping SRT cues. Clamp each non-final beat to end just before
    # the next one begins.
    gap_ms = 60
    for i in range(len(entries) - 1):
        next_start = entries[i + 1][0]
        entries[i][1] = min(entries[i][1] - tail_pad_ms, next_start - gap_ms)
        if entries[i][1] <= entries[i][0]:
            entries[i][1] = entries[i][0] + 200  # pathological ultra-short beat, keep it visible
    entries[-1][1] += 0  # last beat already carries its own tail_pad_ms from above

    with open(out_srt, "w") as f:
        for i, (start, end, text) in enumerate(entries, 1):
            f.write(f"{i}\n{ms_to_srt_time(start)} --> {ms_to_srt_time(end)}\n{text}\n\n")
    return out_srt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--words", required=True, help="path to *.words.json from gen_vo.py")
    ap.add_argument("--script", required=True, help="the VO script text")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    with open(args.words) as f:
        words = json.load(f)
    build_captions(args.script, words, args.out)
    print(f"OK  {args.out}")


if __name__ == "__main__":
    main()
