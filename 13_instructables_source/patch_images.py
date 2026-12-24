"""Fix images whose callouts no longer match the as-built tunnel (run after collect_images.py / collect_more_images.py).

- S03_04: keep only the two profile panels (the right-hand heat map is the discarded 1.0 mm empty-tunnel run)
- S15_01: replace the 'DRY-FIT ONLY NOW - glue in step C7' banner and the CAD-coordinate label
- S13_01: replace 'bolted DRY - no gasket' with the as-built note
- S07_02, S07_03, S11_01, S13_02: redraw coloured labels that named assembly-manual steps (A2, C1, C7, C4-C7)
  with the guide's step numbers, in the renderer's own label styles (12_source_tools/manual/annot.py)
Labels use the guide's monochrome style (white box, black border, Arial Bold).
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

IMG = Path(__file__).resolve().parent / "images"
FONT = r"C:\Windows\Fonts\arialbd.ttf"


def relabel(im, box, text, size=18):
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = box
    d.rectangle(box, fill="white")
    f = ImageFont.truetype(FONT, size)
    lines = text.split("\n")
    w = max(d.textlength(t, font=f) for t in lines)
    h = size * 1.2 * len(lines)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    bx0, by0 = cx - w / 2 - 8, cy - h / 2 - 5
    d.rectangle([bx0, by0, cx + w / 2 + 8, cy + h / 2 + 5], fill="white", outline="black", width=2)
    for k, t in enumerate(lines):
        d.text((cx - d.textlength(t, font=f) / 2, by0 + 5 + k * size * 1.2), t, fill="black", font=f)


p = IMG / "S03_04_cfd_uniformity.png"
im = Image.open(p)
if im.width > 1500:                       # not yet cropped
    im.crop((0, 0, int(im.width * 0.615), im.height)).save(p)

p = IMG / "S15_01_box_dry_fit.png"
im = Image.open(p).convert("RGB")
relabel(im, (355, 8, 1140, 58), "Balance-box panels: glue them after the force balance (Step 16)", 20)
relabel(im, (862, 655, 1258, 692), "M28 front side", 17)
im.save(p)

p = IMG / "S13_01_screens_joints.png"
im = Image.open(p).convert("RGB")
relabel(im, (505, 748, 893, 812), "Design: 32 × M3 × 12 bolts per joint set.\nI glued every joint instead.", 17)
im.save(p)
# Coloured labels, redrawn like annot.py draws them (Arial Bold, rounded box, 4x supersampled), on the same
# centre and never smaller than the old label. span = the old text's width and height in px, size = its font px.
STYLE = {"warn": ((255, 255, 255), (200, 40, 40), (120, 0, 0)),
         "note": ((25, 25, 30), (255, 248, 225), (200, 150, 40)),
         "acr": ((25, 25, 30), (215, 238, 252), (40, 120, 170))}


def redraw(im, kind, fill_box, span, size, old_lines, text, ss=4):
    fg, bg, border = STYLE[kind]
    x0, y0, x1, y1 = fill_box
    ox0, oy0, ox1, oy1 = x0 - 3, y0 - 3, x1 + 3, y1 + 3
    span_w, span_h = span
    f = ImageFont.truetype(FONT, size * ss)
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    lines = text.split("\n")
    lh = (span_h / old_lines) * ss
    tw = max(d.textlength(t, font=f) for t in lines)
    padx = ((ox1 - ox0) - span_w) / 2 * ss
    w = max(tw + 2 * padx, (ox1 - ox0) * ss)
    h = max((oy1 - oy0) * ss, len(lines) * lh + ((oy1 - oy0) - span_h) * ss)
    cx, cy = (ox0 + ox1) / 2, (oy0 + oy1) / 2
    W, H = int(np.ceil(w / ss)) + 2, int(np.ceil(h / ss)) + 2
    bx0 = int(round(min(max(cx - W / 2, 1), im.width - W - 1)))
    by0 = int(round(min(max(cy - H / 2, 1), im.height - H - 1)))
    ov = Image.new("RGBA", (W * ss, H * ss), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    rx0, ry0 = (W * ss - w) / 2, (H * ss - h) / 2
    od.rounded_rectangle([rx0, ry0, rx0 + w, ry0 + h], radius=6 * ss, fill=bg + (255,), outline=border + (255,), width=2 * ss)
    ty = ry0 + (h - len(lines) * lh) / 2
    for i, t in enumerate(lines):
        bb = od.textbbox((0, 0), t, font=f)
        tx = rx0 + (w - (bb[2] - bb[0])) / 2 - bb[0]
        od.text((tx, ty + i * lh + (lh - (bb[3] - bb[1])) / 2 - bb[1]), t, font=f, fill=fg + (255,))
    ov = ov.resize((W, H), Image.LANCZOS)
    base = im.convert("RGBA")
    base.alpha_composite(ov, (bx0, by0))
    return base.convert("RGB")


COLOURED = {
    "S07_02_feet.png": [("note", (554, 655, 764, 698), (200, 37), 18, 2, "8 splice-plate nuts:\nkeep the feet clear")],
    "S07_03_saddles.png": [("warn", (776, 597, 964, 640), (181, 37), 18, 2, "slot for M20 - LATER\n(Step 17)"),
                           ("warn", (393, 630, 582, 673), (181, 36), 18, 2, "slot for M20 - LATER\n(Step 17)")],
    "S11_01_test_section.png": [("acr", (546, 18, 798, 67), (243, 43), 22, 2, "M15  lid - DO NOT GLUE\n(screw or tape it on)")],
    "S13_02_duct_on_saddles.png": [("warn", (916, 791, 1268, 840), (343, 42), 21, 2,
                                    "Do NOT hot-glue the duct yet:\nit comes off again in Steps 16 and 17")],
}
for name, jobs in COLOURED.items():
    p = IMG / name
    im = Image.open(p).convert("RGB")
    for kind, box, span, size, n_old, text in jobs:
        im = redraw(im, kind, box, span, size, n_old, text)
    im.save(p)
print("patched")
