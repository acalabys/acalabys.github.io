"""Research overview + area images built from real figures of the lab's papers (no generated art).

  python3 compose.py            # run from the repository root; writes the webp files in place

Figures used (all already in assets/img):
  Algorithm    : SERQ (Quantization), Q-VESA (Efficient AI Serving)
  Circuits     : die photo of the lab's AI processor chip (ASIC)
  Architecture : MERSIT number format (Microarchitecture), LOHA (Memory-Centric)
Needs the Space Grotesk font from assets/fonts.
"""
from PIL import Image, ImageDraw, ImageFont

FONT_DIR = "assets/fonts"
THEMES = {
    "light": dict(bg="#f5f7fa", card="#ffffff", line="#d5dbe3", ink="#0f172a", sub="#4b5563",
                  accent="#2563eb", band="#1e3a8a", band_ink="#ffffff", band_sub="#c7d4f2", fig_line="#d5dbe3"),
    "dark": dict(bg="#0b1526", card="#111e33", line="#2a3a55", ink="#e8edf5", sub="#a3afc2",
                 accent="#5b8def", band="#1e3a8a", band_ink="#ffffff", band_sub="#c7d4f2", fig_line="#2a3a55"),
}


def font(size, weight=500):
    return ImageFont.truetype(f"{FONT_DIR}/space-grotesk-{weight}.ttf", size)


def flat(path, box=None):
    im = Image.open(path).convert("RGBA")
    if box:
        im = im.crop(box)
    bg = Image.new("RGB", im.size, "white")
    bg.paste(im, mask=im.split()[3])
    return bg


def figures():
    die = flat("assets/img/research_1/dataflow_accelerator.png", (2054, 2041, 2796, 2776))
    serq = flat("assets/img/research_1/serq.png", (0, 0, 2763, 1180))
    return {
        "algorithm": [("Quantization", serq),
                      ("Efficient AI Serving", flat("assets/img/research_papers/qvesa.webp"))],
        "circuits": [("ASIC · silicon-proven AI processor", die)],
        "architecture": [("Microarchitecture", flat("assets/img/research_papers/mersit.webp")),
                         ("Memory-Centric", flat("assets/img/research_papers/loha.webp"))],
    }


def fit(im, w, h):
    s = min(w / im.width, h / im.height)
    return im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)


def panels(canvas, draw, c, items, x, y, w, h, label_size):
    """Stack figure boxes (label above each) inside the area (x, y, w, h)."""
    gap, lab_h = 18, label_size + 14
    n = len(items)
    box_h = (h - n * lab_h - (n - 1) * gap) / n
    yy = y
    for label, im in items:
        draw.text((x + 2, yy), label, font=font(label_size), fill=c["ink"])
        by = yy + lab_h
        draw.rounded_rectangle((x, by, x + w, by + box_h), radius=8, fill="#ffffff", outline=c["fig_line"], width=2)
        pad = 12
        f = fit(im, w - 2 * pad, box_h - 2 * pad)
        canvas.paste(f, (round(x + (w - f.width) / 2), round(by + (box_h - f.height) / 2)))
        yy = by + box_h + gap


ORDER = [("algorithm", "Algorithm", "QUANTIZATION & EFFICIENT AI SERVING"),
         ("circuits", "Circuits", "ASIC & FPGA"),
         ("architecture", "Architecture", "MICROARCHITECTURE & MEMORY-CENTRIC")]


def overview(theme, figs):
    c = THEMES[theme]
    W, H = 1800, 1000
    im = Image.new("RGB", (W, H), c["bg"])
    d = ImageDraw.Draw(im)
    cw, ch, top, gap = 566, 690, 30, 17
    xs = [40 + i * (cw + gap) for i in range(3)]
    for i, (x, (key, title, _)) in enumerate(zip(xs, ORDER)):
        d.rounded_rectangle((x, top, x + cw, top + ch), radius=12, fill=c["card"], outline=c["line"], width=2)
        d.text((x + 32, top + 26), f"0{i + 1}", font=font(24), fill=c["accent"])
        d.text((x + 32, top + 56), title, font=font(52), fill=c["ink"])
        panels(im, d, c, figs[key], x + 32, top + 142, cw - 64, ch - 142 - 30, 24)
    by = 760
    mid = [x + cw / 2 for x in xs]
    for m in mid:
        d.line((m, top + ch, m, by - 22), fill=c["line"], width=2)
    d.line((mid[0], by - 22, mid[2], by - 22), fill=c["line"], width=2)
    d.line((mid[1], by - 22, mid[1], by), fill=c["line"], width=2)
    d.rounded_rectangle((40, by, W - 40, H - 30), radius=12, fill=c["band"])
    d.text((W / 2, by + 88), "Full-Stack AI Acceleration", font=font(64), fill=c["band_ink"], anchor="mm")
    d.text((W / 2, by + 152), "Algorithm  ·  Circuits  ·  Architecture", font=font(30, 400), fill=c["band_sub"], anchor="mm")
    return im


def area(theme, figs, idx):
    c = THEMES[theme]
    key, title, sub = ORDER[idx]
    W = H = 900
    im = Image.new("RGB", (W, H), c["bg"])
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 40, W - 40, 620), radius=14, fill=c["card"], outline=c["line"], width=2)
    panels(im, d, c, figs[key], 70, 66, W - 140, 620 - 66 - 28, 30)
    d.text((44, 660), f"0{idx + 1}", font=font(30), fill=c["accent"])
    d.line((96, 678, 156, 678), fill=c["accent"], width=3)
    d.text((40, 700), title, font=font(90), fill=c["ink"])
    d.text((44, 822), sub, font=font(26), fill=c["sub"])
    return im


if __name__ == "__main__":
    figs = figures()
    for theme in THEMES:
        sfx = "-light" if theme == "light" else ""
        overview(theme, figs).save(f"assets/img/research/aca-overview{sfx}.webp", "WEBP", quality=90, method=6)
        for i, (key, _, _) in enumerate(ORDER):
            area(theme, figs, i).save(f"assets/img/index/area-{key}{sfx}.webp", "WEBP", quality=90, method=6)
    print("ok")
