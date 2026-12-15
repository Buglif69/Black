"""
Shared helpers for the Slug-A-Bug UGC Video Pipeline skill.
Pure functions used by the CLI scripts in this folder — import this module
rather than re-implementing overlay/caption/encode logic inline.
"""
import json
import math
import os
import shutil
import subprocess
import textwrap

# ---------------------------------------------------------------------------
# Brand constants — see references/brand-spec.md for the rationale.
# ---------------------------------------------------------------------------
CANVAS_W, CANVAS_H = 1080, 1920
RED = (220, 9, 8, 255)       # #dc0908 master red
WHITE = (255, 255, 255, 255)
GREY = (170, 170, 170, 255)   # #AAAAAA
BLACK = (0, 0, 0, 255)

FONT_DIR = "/usr/share/fonts/truetype/liberation"
FONT_BOLD = os.path.join(FONT_DIR, "LiberationSans-Bold.ttf")
FONT_REGULAR = os.path.join(FONT_DIR, "LiberationSans-Regular.ttf")

BRAND_LINE = "SLUG-A-BUG PEST CONTROL"
FOOTER_LINE = "slugabug.com.au  •  5-STAR GOOGLE RATED  •  QBCC 15315305  •  PMT 1004307814"


def run(cmd, **kw):
    """Run a shell command list, raising with full output on failure."""
    result = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if result.returncode != 0:
        raise RuntimeError(
            f"Command failed ({result.returncode}): {' '.join(cmd)}\n"
            f"STDOUT: {result.stdout}\nSTDERR: {result.stderr}"
        )
    return result


def ffprobe_duration(path):
    """Return duration in seconds (float) of a media file."""
    r = run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", path,
    ])
    return float(r.stdout.strip())


def check_dependencies():
    """Raise a clear error early if a required binary/font is missing."""
    missing = []
    for exe in ("ffmpeg", "ffprobe"):
        if not shutil.which(exe):
            missing.append(exe)
    if not os.path.exists(FONT_BOLD):
        missing.append(f"font: {FONT_BOLD}")
    try:
        import PIL  # noqa: F401
    except ImportError:
        missing.append("python package: Pillow")
    if missing:
        raise RuntimeError(
            "Missing pipeline dependencies: " + ", ".join(missing) +
            ". Install with e.g. `apt-get install -y ffmpeg fonts-liberation` "
            "and `pip install --break-system-packages Pillow`."
        )


def split_into_beats(script_text, max_beats=3):
    """
    Split a VO script into 2-3 caption 'beats' (not word-for-word captions).
    Splits on sentence terminators; if there's only one sentence but it's
    long, splits on the nearest comma/midpoint instead.
    """
    import re
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", script_text.strip()) if s.strip()]
    if len(sentences) >= 2:
        return sentences[:max_beats] if len(sentences) > max_beats else sentences
    # Single long sentence — split roughly in half on a comma or word boundary
    words = script_text.strip().split()
    if len(words) <= 6:
        return [script_text.strip()]
    mid = len(words) // 2
    return [" ".join(words[:mid]), " ".join(words[mid:])]


def wrap_text(text, width_chars):
    return textwrap.wrap(text, width=width_chars)
