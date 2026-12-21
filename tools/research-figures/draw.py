"""Flat redraws of the ACA Lab research figures.

Usage: python3 draw.py OUTDIR   -> writes SVGs for overview + 3 area images, light and dark.
"""
import math
import os
import sys

THEMES = {
    "light": dict(bg="#f5f7fa", card="#ffffff", line="#d5dbe3", ink="#0f172a", sub="#5b6473",
                  fill="#eef2f7", accent="#2563eb", accent_soft="#dbe6fb", band="#1e3a8a",
                  band_ink="#ffffff", band_sub="#c7d4f2"),
    "dark": dict(bg="#0b1526", card="#111e33", line="#2a3a55", ink="#e8edf5", sub="#93a0b4",
                 fill="#17263f", accent="#5b8def", accent_soft="#1d3157", band="#1e3a8a",
                 band_ink="#ffffff", band_sub="#c7d4f2"),
}
FONT = "Space Grotesk"
DW, DH = 468, 300  # size of one pillar diagram


class Canvas:
    def __init__(self, c):
        self.c, self.o = c, []

    def raw(self, s):
        self.o.append(s)

    def text(self, x, y, s, size, color=None, weight=400, anchor="start", ls=0):
        self.raw(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color or self.c["ink"]}" '
                 f'text-anchor="{anchor}" letter-spacing="{ls}">{s}</text>')

    def box(self, x, y, w, h, fill=None, stroke=None, r=6, sw=1.5):
        self.raw(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill or self.c["card"]}" '
                 f'stroke="{stroke or self.c["line"]}" stroke-width="{sw}"/>')

    def line(self, x1, y1, x2, y2, color=None, w=2):
        self.raw(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color or self.c["sub"]}" stroke-width="{w}"/>')

    def arrow(self, x1, y1, x2, y2, color=None):
        col = color or self.c["sub"]
        self.line(x1, y1, x2, y2, col)
        ang, L = math.atan2(y2 - y1, x2 - x1), 9
        p1 = (x2 - L * math.cos(ang - 0.45), y2 - L * math.sin(ang - 0.45))
        p2 = (x2 - L * math.cos(ang + 0.45), y2 - L * math.sin(ang + 0.45))
        self.raw(f'<polygon points="{x2},{y2} {p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}" fill="{col}"/>')

    def chip(self, label, x, y):
        w = len(label) * 11 + 36
        self.box(x, y, w, 40, r=20)
        self.text(x + w / 2, y + 26, label, 17, weight=500, anchor="middle")
        return w

    def svg(self, W, H):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
                f'font-family="{FONT}">' + "\n".join(self.o) + "</svg>")


# ---------- pillar diagrams, each drawn inside a DW x DH box at (x0, y0) ----------
def d_algorithm(k, x0, y0):
    c = k.c
    k.box(x0, y0, DW, DH, fill=c["fill"], stroke=c["fill"], r=8)
    for lab, yy in zip(["Agentic AI", "RAG", "Physical AI"], [y0 + 40, y0 + 120, y0 + 200]):
        k.box(x0 + 20, yy, 150, 56, r=6)
        k.text(x0 + 95, yy + 35, lab, 17, weight=500, anchor="middle")
        k.arrow(x0 + 172, yy + 28, x0 + 228, y0 + 150)
    k.box(x0 + 232, y0 + 70, 120, 160, stroke=c["accent"], r=6, sw=2)
    for i in range(4):
        k.raw(f'<rect x="{x0 + 250}" y="{y0 + 92 + i * 32}" width="84" height="20" rx="3" fill="{c["accent_soft"]}"/>')
    k.text(x0 + 292, y0 + 255, "serving", 15, c["sub"], anchor="middle")
    k.arrow(x0 + 354, y0 + 150, x0 + 388, y0 + 150)
    k.box(x0 + 390, y0 + 105, 58, 90, r=4)
    for i in range(3):
        px = x0 + 404 + i * 15
        k.line(px, y0 + 97, px, y0 + 105)
        k.line(px, y0 + 195, px, y0 + 203)
    k.text(x0 + 419, y0 + 225, "HW", 15, c["sub"], anchor="middle")


def d_circuits(k, x0, y0):
    c = k.c
    S = 286
    x1, y1 = x0 + (DW - S) / 2, y0 + 7
    for i in range(9):
        p = x1 + 23 + i * 30
        k.line(p, y1 - 12, p, y1)
        k.line(p, y1 + S, p, y1 + S + 12)
        q = y1 + 23 + i * 30
        k.line(x1 - 12, q, x1, q)
        k.line(x1 + S, q, x1 + S + 12, q)
    k.box(x1, y1, S, S, stroke=c["ink"], r=6, sw=2)
    k.box(x1 + 20, y1 + 20, 166, 166, fill=c["fill"], stroke=c["line"], r=4)
    for r_ in range(5):
        for q_ in range(5):
            on = (r_ + q_) % 3 == 0
            k.raw(f'<rect x="{x1 + 31 + q_ * 30}" y="{y1 + 31 + r_ * 30}" width="24" height="24" rx="2" '
                  f'fill="{c["accent"] if on else c["accent_soft"]}"/>')
    k.text(x1 + 103, y1 + 207, "MAC array", 15, c["sub"], anchor="middle")
    k.box(x1 + 198, y1 + 20, 68, 166, fill=c["fill"], stroke=c["line"], r=4)
    for i in range(8):
        k.line(x1 + 208, y1 + 38 + i * 19, x1 + 256, y1 + 38 + i * 19, c["line"])
    k.text(x1 + 232, y1 + 207, "SRAM", 15, c["sub"], anchor="middle")
    k.box(x1 + 20, y1 + 222, 246, 44, fill=c["fill"], stroke=c["line"], r=4)
    k.text(x1 + 143, y1 + 250, "control · I/O", 15, c["sub"], anchor="middle")


def d_architecture(k, x0, y0):
    c = k.c
    k.box(x0, y0, 230, DH, fill=c["fill"], stroke=c["fill"], r=8)
    k.box(x0 + 16, y0 + 20, 30, 230, r=4)
    k.raw(f'<text x="{x0 + 36}" y="{y0 + 135}" font-size="14" fill="{c["sub"]}" text-anchor="middle" '
          f'transform="rotate(-90 {x0 + 36} {y0 + 135})">buffer</text>')
    lit = {(0, 2), (0, 3), (1, 1), (1, 2), (2, 0), (2, 1), (3, 0)}
    for r_ in range(4):
        for q_ in range(4):
            on = (r_, q_) in lit
            k.raw(f'<rect x="{x0 + 62 + q_ * 40}" y="{y0 + 26 + r_ * 56}" width="32" height="44" rx="3" '
                  f'fill="{c["accent"] if on else c["card"]}" stroke="{c["accent"] if on else c["line"]}" stroke-width="1.5"/>')
    k.text(x0 + 140, y0 + 280, "PE array", 15, c["sub"], anchor="middle")
    mx = x0 + 248
    k.box(mx, y0, 220, DH, fill=c["fill"], stroke=c["fill"], r=8)
    k.box(mx + 20, y0 + 22, 180, 52, r=4)
    k.text(mx + 110, y0 + 54, "DRAM", 16, weight=500, anchor="middle")
    k.line(mx + 110, y0 + 78, mx + 110, y0 + 104)
    k.box(mx + 20, y0 + 108, 180, 170, r=4)
    k.text(mx + 36, y0 + 134, "SSD", 15, c["sub"])
    for q_ in range(4):
        k.raw(f'<rect x="{mx + 34 + q_ * 40}" y="{y0 + 146}" width="32" height="30" rx="3" fill="{c["accent"]}"/>')
        for r_ in range(3):
            k.raw(f'<rect x="{mx + 34 + q_ * 40}" y="{y0 + 186 + r_ * 26}" width="32" height="18" rx="2" '
                  f'fill="{c["fill"]}" stroke="{c["line"]}"/>')


PILLARS = [
    ("algorithm", "Algorithm", d_algorithm, ["Efficient AI Serving"]),
    ("circuits", "Circuits", d_circuits, ["ASIC", "FPGA"]),
    ("architecture", "Architecture", d_architecture, ["Microarchitecture", "Memory-Centric"]),
]


def overview(theme):
    c = THEMES[theme]
    k = Canvas(c)
    W, H = 1800, 1000
    k.raw(f'<rect width="{W}" height="{H}" fill="{c["bg"]}"/>')
    cw, ch, top, gap = 540, 560, 60, 30
    xs = [60 + i * (cw + gap) for i in range(3)]
    for i, (x, (_, title, draw, tags)) in enumerate(zip(xs, PILLARS)):
        k.box(x, top, cw, ch, r=10)
        k.text(x + 36, top + 56, f"0{i + 1}", 18, c["accent"], 500, ls=1)
        k.text(x + 36, top + 108, title, 46, weight=500)
        draw(k, x + 36, top + 150)
        tx = x + 36
        for t in tags:
            tx += k.chip(t, tx, top + ch - 76) + 12
    by = 720
    mid = [x + cw / 2 for x in xs]
    for m in mid:
        k.line(m, top + ch, m, by - 40, c["line"])
    k.line(mid[0], by - 40, mid[2], by - 40, c["line"])
    k.line(mid[1], by - 40, mid[1], by, c["line"])
    k.raw(f'<rect x="60" y="{by}" width="{W - 120}" height="210" rx="10" fill="{c["band"]}"/>')
    k.text(W / 2, by + 108, "Full-Stack AI Acceleration", 58, c["band_ink"], 500, "middle")
    k.text(W / 2, by + 158, "Algorithm  ·  Circuits  ·  Architecture", 24, c["band_sub"], 400, "middle", 1)
    return k.svg(W, H)


def area(theme, idx):
    c = THEMES[theme]
    key, title, draw, tags = PILLARS[idx]
    k = Canvas(c)
    W = H = 900
    k.raw(f'<rect width="{W}" height="{H}" fill="{c["bg"]}"/>')
    # diagram card, scaled up to fill the upper part
    k.box(60, 60, 780, 500, r=12)
    s = 1.45
    gx, gy = (W - DW * s) / 2, 60 + (500 - DH * s) / 2
    k.raw(f'<g transform="translate({gx:.1f},{gy:.1f}) scale({s})">')
    draw(k, 0, 0)
    k.raw('</g>')
    # caption
    k.text(60, 660, f"0{idx + 1}", 26, c["accent"], 500, ls=1)
    k.line(104, 651, 160, 651, c["accent"])
    k.text(60, 750, title, 84, weight=500)
    k.text(62, 810, " &amp; ".join(t.upper() for t in tags), 24, c["sub"], 500, ls=3)
    return k.svg(W, H), key


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    for theme in THEMES:
        open(f"{out}/overview-{theme}.svg", "w").write(overview(theme))
        for i in range(3):
            svg, key = area(theme, i)
            open(f"{out}/area-{key}-{theme}.svg", "w").write(svg)
