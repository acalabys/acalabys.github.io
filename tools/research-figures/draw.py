"""Flat figures for the ACA Lab Research page and home Research Highlights.

Writes SVGs for the overview (1800x1000) and the three area images (900x900), light and dark.
Render with rsvg-convert (needs the Space Grotesk font from assets/fonts installed), then save as webp:
  python3 draw.py OUTDIR
  for f in OUTDIR/*.svg; do rsvg-convert "$f" -o "${f%.svg}.png"; done
Outputs map to: research/aca-overview(-light).webp, index/area-<name>(-light).webp ("dark" = no suffix).
"""
import math
import os
import sys

THEMES = {
    "light": dict(bg="#f5f7fa", card="#ffffff", line="#d5dbe3", ink="#0f172a", sub="#4b5563",
                  fill="#eef2f7", accent="#2563eb", accent_soft="#dbe6fb", band="#1e3a8a",
                  band_ink="#ffffff", band_sub="#c7d4f2"),
    "dark": dict(bg="#0b1526", card="#111e33", line="#2a3a55", ink="#e8edf5", sub="#a3afc2",
                 fill="#17263f", accent="#5b8def", accent_soft="#1d3157", band="#1e3a8a",
                 band_ink="#ffffff", band_sub="#c7d4f2"),
}
FONT = "Space Grotesk"
DW, DH = 500, 330          # size of one pillar diagram
T_PANEL, T_LABEL = 23, 22  # panel title / inner label font sizes (at diagram scale 1)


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

    def rect(self, x, y, w, h, fill, r=3, stroke=None):
        st = f' stroke="{stroke}" stroke-width="1.5"' if stroke else ""
        self.raw(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"{st}/>')

    def line(self, x1, y1, x2, y2, color=None, w=2):
        self.raw(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color or self.c["sub"]}" stroke-width="{w}"/>')

    def arrow(self, x1, y1, x2, y2, color=None):
        col = color or self.c["sub"]
        self.line(x1, y1, x2, y2, col, 2.5)
        ang, L = math.atan2(y2 - y1, x2 - x1), 12
        p1 = (x2 - L * math.cos(ang - 0.45), y2 - L * math.sin(ang - 0.45))
        p2 = (x2 - L * math.cos(ang + 0.45), y2 - L * math.sin(ang + 0.45))
        self.raw(f'<polygon points="{x2},{y2} {p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}" fill="{col}"/>')

    def panel(self, x, y, w, h, title=None):
        self.box(x, y, w, h, fill=self.c["fill"], stroke=self.c["fill"], r=8)
        if title:
            self.text(x + w / 2, y + 38, title, T_PANEL, weight=500, anchor="middle")

    def svg(self, W, H):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
                f'font-family="{FONT}">' + "\n".join(self.o) + "</svg>")


# ---------- pillar diagrams, each drawn inside DW x DH at (x0, y0) ----------
def d_algorithm(k, x0, y0):
    c = k.c
    # Quantization: distribution -> low-bit
    w1 = 214
    k.panel(x0, y0, w1, DH, "Quantization")
    heights = [18, 40, 78, 120, 78, 40, 18]
    bw, gap = 22, 6
    bx = x0 + (w1 - (len(heights) * bw + (len(heights) - 1) * gap)) / 2
    base = y0 + 196
    for i, h in enumerate(heights):
        k.rect(bx + i * (bw + gap), base - h, bw, h, c["accent"] if i == 3 else c["accent_soft"])
    k.line(bx - 6, base, bx + len(heights) * (bw + gap), base, c["line"])
    k.arrow(x0 + w1 / 2, base + 10, x0 + w1 / 2, base + 46)
    k.text(x0 + w1 / 2, y0 + DH - 34, "16-bit → 4-bit", T_LABEL, weight=500, anchor="middle")
    # Efficient AI Serving: workloads -> hardware
    x2, w2 = x0 + w1 + 16, DW - w1 - 16
    k.panel(x2, y0, w2, DH, "Efficient AI Serving")
    for i, lab in enumerate(["Agentic AI", "RAG", "Physical AI"]):
        k.box(x2 + 18, y0 + 58 + i * 50, w2 - 36, 40, r=6)
        k.text(x2 + w2 / 2, y0 + 85 + i * 50, lab, T_LABEL - 2, weight=500, anchor="middle")
    k.arrow(x2 + w2 / 2, y0 + 212, x2 + w2 / 2, y0 + 246)
    hx, hw = x2 + w2 / 2 - 56, 112
    k.box(hx, y0 + 252, hw, 52, stroke=c["accent"], r=6, sw=2)
    for i in range(4):
        px = hx + 20 + i * 24
        k.line(px, y0 + 304, px, y0 + 314, c["accent"])
    k.text(hx + hw / 2, y0 + 285, "HW", T_LABEL, c["accent"], 500, "middle")


def d_circuits(k, x0, y0):
    c = k.c
    S = 306
    x1, y1 = x0 + (DW - S) / 2, y0 + 12
    for i in range(9):
        p = x1 + 33 + i * 30
        k.line(p, y1 - 12, p, y1)
        k.line(p, y1 + S, p, y1 + S + 12)
        q = y1 + 33 + i * 30
        k.line(x1 - 12, q, x1, q)
        k.line(x1 + S, q, x1 + S + 12, q)
    k.box(x1, y1, S, S, stroke=c["ink"], r=6, sw=2.5)
    k.box(x1 + 18, y1 + 18, 172, 196, fill=c["fill"], stroke=c["line"], r=4)
    for r_ in range(4):
        for q_ in range(4):
            on = (r_ + q_) % 3 == 0
            k.rect(x1 + 32 + q_ * 38, y1 + 30 + r_ * 36, 30, 28, c["accent"] if on else c["accent_soft"], 3)
    k.text(x1 + 104, y1 + 200, "MAC", T_LABEL, weight=500, anchor="middle")
    k.box(x1 + 202, y1 + 18, 86, 196, fill=c["fill"], stroke=c["line"], r=4)
    for i in range(6):
        k.line(x1 + 214, y1 + 36 + i * 22, x1 + 276, y1 + 36 + i * 22, c["line"])
    k.text(x1 + 245, y1 + 200, "SRAM", T_LABEL, weight=500, anchor="middle")
    k.box(x1 + 18, y1 + 228, 270, 60, fill=c["fill"], stroke=c["line"], r=4)
    k.text(x1 + 153, y1 + 266, "Control · I/O", T_LABEL, weight=500, anchor="middle")


def d_architecture(k, x0, y0):
    c = k.c
    w1 = 266
    k.panel(x0, y0, w1, DH, "Microarchitecture")
    k.box(x0 + 18, y0 + 62, 30, 246, r=4)
    k.raw(f'<text x="{x0 + 39}" y="{y0 + 185}" font-size="{T_LABEL - 4}" fill="{c["sub"]}" text-anchor="middle" '
          f'transform="rotate(-90 {x0 + 39} {y0 + 185})">Buffer</text>')
    lit = {(0, 2), (0, 3), (1, 1), (1, 2), (2, 0), (2, 1), (3, 0)}
    for r_ in range(4):
        for q_ in range(4):
            on = (r_, q_) in lit
            k.rect(x0 + 62 + q_ * 49, y0 + 62 + r_ * 63, 40, 54, c["accent"] if on else c["card"], 4,
                   c["accent"] if on else c["line"])
    x2, w2 = x0 + w1 + 16, DW - w1 - 16
    k.panel(x2, y0, w2, DH, "Memory-Centric")
    k.box(x2 + 18, y0 + 60, w2 - 36, 50, r=4)
    k.text(x2 + w2 / 2, y0 + 93, "DRAM", T_LABEL, weight=500, anchor="middle")
    k.line(x2 + w2 / 2, y0 + 112, x2 + w2 / 2, y0 + 134, w=2.5)
    k.box(x2 + 18, y0 + 136, w2 - 36, 176, r=4)
    k.text(x2 + 32, y0 + 166, "SSD", T_LABEL - 2, weight=500)
    cw_ = (w2 - 36 - 28 - 3 * 8) / 4
    for q_ in range(4):
        xx = x2 + 32 + q_ * (cw_ + 8)
        k.rect(xx, y0 + 180, cw_, 34, c["accent"], 3)
        for r_ in range(3):
            k.rect(xx, y0 + 224 + r_ * 26, cw_, 18, c["fill"], 2, c["line"])


PILLARS = [
    ("algorithm", "Algorithm", d_algorithm, ["Quantization", "Efficient AI Serving"]),
    ("circuits", "Circuits", d_circuits, ["ASIC", "FPGA"]),
    ("architecture", "Architecture", d_architecture, ["Microarchitecture", "Memory-Centric"]),
]


def overview(theme):
    c = THEMES[theme]
    k = Canvas(c)
    W, H = 1800, 1000
    k.raw(f'<rect width="{W}" height="{H}" fill="{c["bg"]}"/>')
    cw, ch, top, gap = 566, 560, 40, 17
    xs = [40 + i * (cw + gap) for i in range(3)]
    for i, (x, (_, title, draw, _tags)) in enumerate(zip(xs, PILLARS)):
        k.box(x, top, cw, ch, r=10)
        k.text(x + 33, top + 58, f"0{i + 1}", 24, c["accent"], 500, ls=1)
        k.text(x + 33, top + 118, title, 54, weight=500)
        draw(k, x + (cw - DW) / 2, top + 168)
    by = 700
    mid = [x + cw / 2 for x in xs]
    for m in mid:
        k.line(m, top + ch, m, by - 40, c["line"])
    k.line(mid[0], by - 40, mid[2], by - 40, c["line"])
    k.line(mid[1], by - 40, mid[1], by, c["line"])
    k.raw(f'<rect x="40" y="{by}" width="{W - 80}" height="260" rx="10" fill="{c["band"]}"/>')
    k.text(W / 2, by + 132, "Full-Stack AI Acceleration", 72, c["band_ink"], 500, "middle")
    k.text(W / 2, by + 194, "Algorithm  ·  Circuits  ·  Architecture", 32, c["band_sub"], 400, "middle", 1)
    return k.svg(W, H)


def area(theme, idx):
    c = THEMES[theme]
    key, title, draw, tags = PILLARS[idx]
    k = Canvas(c)
    W = H = 900
    k.raw(f'<rect width="{W}" height="{H}" fill="{c["bg"]}"/>')
    k.box(50, 50, 800, 540, r=12)
    s = 1.5
    gx, gy = (W - DW * s) / 2, 50 + (540 - DH * s) / 2
    k.raw(f'<g transform="translate({gx:.1f},{gy:.1f}) scale({s})">')
    draw(k, 0, 0)
    k.raw('</g>')
    k.text(54, 672, f"0{idx + 1}", 30, c["accent"], 500, ls=1)
    k.line(104, 662, 164, 662, c["accent"], 2.5)
    k.text(50, 768, title, 92, weight=500)
    k.text(54, 830, " &amp; ".join(t.upper() for t in tags), 28, c["sub"], 500, ls=2)
    return k.svg(W, H), key


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    for theme in THEMES:
        open(f"{out}/overview-{theme}.svg", "w").write(overview(theme))
        for i in range(3):
            svg, key = area(theme, i)
            open(f"{out}/area-{key}-{theme}.svg", "w").write(svg)
