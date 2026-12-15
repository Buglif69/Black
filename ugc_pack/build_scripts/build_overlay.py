#!/usr/bin/env python3
"""
Build the transparent 1080x1920 text/logo overlay PNG for one clip:
brand tab, hook, red subline, CTA pill, footer, plus top/bottom darkening
gradients so white text stays legible over any background.

This overlay is a SEPARATE PNG composited onto the video in encode step —
never burn text directly into the base video — so copy can be re-generated
without re-encoding.

Usage:
    python3 build_overlay.py --hook "THIS VENT HAD A SURPRISE INSIDE" \
        --subline "Not a vent. A chewed rodent bait box." \
        --cta "FREE INSPECTION" --out overlay_vent.png

    python3 build_overlay.py --manifest manifest.json --outdir build/
"""
import argparse
import json
import os

from PIL import Image, ImageDraw, ImageFont, ImageFilter

from pipeline_lib import (
    CANVAS_W, CANVAS_H, RED, WHITE, GREY, BLACK,
    FONT_BOLD, FONT_REGULAR, BRAND_LINE, FOOTER_LINE, wrap_text,
)


def font(path, size):
    return ImageFont.truetype(path, size)


def text_size(draw, text, f):
    box = draw.textbbox((0, 0), text, font=f)
    return box[2] - box[0], box[3] - box[1]


def draw_centered(draw, y, text, f, fill, canvas_w=CANVAS_W, stroke=0):
    w, h = text_size(draw, text, f)
    draw.text(((canvas_w - w) / 2, y), text, font=f, fill=fill,
              stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
    return h


def add_gradient(img, at_top, height=420):
    """Feathered black-alpha gradient at top or bottom for text legibility."""
    grad = Image.new("L", (1, height), 0)
    for y in range(height):
        frac = y / height
        if at_top:  # hold dark behind hook + subline, then feather out
            alpha = 215 if frac < 0.6 else int(215 * (1 - (frac - 0.6) / 0.4))
        else:
            alpha = int(180 * frac)
        grad.putpixel((0, y), alpha)
    grad = grad.resize((CANVAS_W, height))
    black = Image.new("RGBA", (CANVAS_W, height), (0, 0, 0, 255))
    black.putalpha(grad)
    y_pos = 0 if at_top else CANVAS_H - height
    img.alpha_composite(black, (0, y_pos))


def build_overlay(hook, subline, cta, out_path, footer=FOOTER_LINE, brand=BRAND_LINE):
    img = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    add_gradient(img, at_top=True, height=700)
    add_gradient(img, at_top=False, height=380)
    draw = ImageDraw.Draw(img)

    # 1. Brand tab, top-left
    tab_font = font(FONT_BOLD, 34)
    pad_x, pad_y = 24, 14
    tw, th = text_size(draw, brand, tab_font)
    tab_w, tab_h = tw + pad_x * 2, th + pad_y * 2
    draw.rectangle([40, 50, 40 + tab_w, 50 + tab_h], fill=RED)
    draw.text((40 + pad_x, 50 + pad_y - 2), brand, font=tab_font, fill=WHITE)

    # 2. Hook — large white bold, centered, word-wrapped
    hook_font = font(FONT_BOLD, 74)
    lines = wrap_text(hook.upper(), 18)
    y = 210
    for line in lines:
        y += draw_centered(draw, y, line, hook_font, WHITE) + 14

    # 3. Red subline — smaller, centered
    y += 20
    sub_font = font(FONT_BOLD, 46)
    for line in wrap_text(subline, 30):
        y += draw_centered(draw, y, line, sub_font, RED, stroke=3) + 10

    # 5. CTA pill, ~150px from bottom
    cta_font = font(FONT_BOLD, 44)
    cta_text = cta.upper()
    cw, ch = text_size(draw, cta_text, cta_font)
    pill_pad_x, pill_pad_y = 46, 26
    pill_w, pill_h = cw + pill_pad_x * 2, ch + pill_pad_y * 2
    pill_y = CANVAS_H - 150 - pill_h
    pill_x = (CANVAS_W - pill_w) / 2
    draw.rounded_rectangle(
        [pill_x, pill_y, pill_x + pill_w, pill_y + pill_h], radius=pill_h / 2, fill=RED
    )
    draw.text((pill_x + pill_pad_x, pill_y + pill_pad_y - 4), cta_text, font=cta_font, fill=WHITE)

    # 6. Footer, centered at very bottom
    footer_font = font(FONT_REGULAR, 26)
    draw_centered(draw, CANVAS_H - 60, footer, footer_font, GREY)

    img.save(out_path)
    return out_path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hook")
    ap.add_argument("--subline")
    ap.add_argument("--cta")
    ap.add_argument("--out")
    ap.add_argument("--manifest")
    ap.add_argument("--outdir", default="build")
    args = ap.parse_args()

    if args.manifest:
        with open(args.manifest) as f:
            manifest = json.load(f)
        os.makedirs(args.outdir, exist_ok=True)
        for clip in manifest["clips"]:
            out = os.path.join(args.outdir, f"overlay_{clip['key']}.png")
            build_overlay(clip["hook"], clip["subline"], clip["cta"], out)
            print(f"OK  {out}")
    else:
        if not (args.hook and args.subline and args.cta and args.out):
            ap.error("Provide --manifest, or all of --hook/--subline/--cta/--out")
        build_overlay(args.hook, args.subline, args.cta, args.out)
        print(f"OK  {args.out}")


if __name__ == "__main__":
    main()
