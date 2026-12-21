"""Hand-drawn (flat, vector) figures for the Research overview and the three area images.

  python3 tools/research-figures/draw.py OUTDIR      # from the repository root
  for f in OUTDIR/*.svg; do rsvg-convert "$f" -o "${f%.svg}.png"; done
Needs the Space Grotesk font (assets/fonts) installed for rsvg-convert.
Outputs map to research/aca-overview(-light).webp and index/area-<name>(-light).webp ("dark" = no suffix).
Research item pictures (popups) are real paper figures (assets/img/research_papers) and are not drawn here.
"""
import base64
import math
import os
import sys

THEMES = {
    "light": dict(bg="#f5f7fa", card="#ffffff", line="#cfd7e2", ink="#0f172a", sub="#4b5563", panel="#eef2f7",
                  accent="#2563eb", a2="#93b4f5", a3="#d6e2fb", warm="#f59e0b", warm_soft="#fde7c2",
                  band="#1e3a8a", band_ink="#ffffff", band_sub="#c7d4f2"),
    "dark": dict(bg="#0b1526", card="#111e33", line="#2c3d59", ink="#e8edf5", sub="#a3afc2", panel="#17263f",
                 accent="#5b8def", a2="#3d64b8", a3="#22396a", warm="#f5a524", warm_soft="#5a4417",
                 band="#1e3a8a", band_ink="#ffffff", band_sub="#c7d4f2"),
}
FONT = "Space Grotesk"
DW, DH = 500, 380
TT = 23  # panel title size


class K:
    def __init__(self, c):
        self.c, self.o = c, []

    def raw(self, s):
        self.o.append(s)

    def t(self, x, y, s, size=18, color=None, w=500, anchor="middle", rot=None):
        tr = f' transform="rotate({rot} {x} {y})"' if rot is not None else ""
        self.raw(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{w}" fill="{color or self.c["ink"]}" '
                 f'text-anchor="{anchor}" dominant-baseline="middle"{tr}>{s}</text>')

    def r(self, x, y, w, h, fill=None, stroke=None, rx=4, sw=1.5):
        st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        self.raw(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill or "none"}"{st}/>')

    def l(self, x1, y1, x2, y2, color=None, w=2, dash=None):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.raw(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color or self.c["sub"]}" '
                 f'stroke-width="{w}" stroke-linecap="round"{da}/>')

    def path(self, d, color=None, w=2, fill="none"):
        self.raw(f'<path d="{d}" fill="{fill}" stroke="{color or self.c["sub"]}" stroke-width="{w}" '
                 f'stroke-linecap="round" stroke-linejoin="round"/>')

    def circ(self, x, y, rad, fill=None, stroke=None, sw=2):
        st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        self.raw(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rad}" fill="{fill or "none"}"{st}/>')

    def arrow(self, x1, y1, x2, y2, color=None, w=2.2):
        col = color or self.c["sub"]
        self.l(x1, y1, x2, y2, col, w)
        a, L = math.atan2(y2 - y1, x2 - x1), 10
        p1 = (x2 - L * math.cos(a - 0.42), y2 - L * math.sin(a - 0.42))
        p2 = (x2 - L * math.cos(a + 0.42), y2 - L * math.sin(a + 0.42))
        self.raw(f'<polygon points="{x2:.1f},{y2:.1f} {p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}" fill="{col}"/>')

    def panel(self, x, y, w, h, title):
        self.r(x, y, w, h, self.c["panel"], rx=10)
        self.t(x + w / 2, y + 30, title, TT)

    def svg(self, W, H):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" '
                f'viewBox="0 0 {W} {H}" font-family="{FONT}">' + "\n".join(self.o) + "</svg>")


# --------------------------------------------------------------------------- Algorithm
def d_algorithm(k, x0, y0):
    c = k.c
    # Quantization: FP16 weight matrix -> 4-bit matrix, outlier channel kept in high precision
    w1 = 244
    k.panel(x0, y0, w1, DH, "Quantization")
    shades16 = [c["a3"], c["a2"], c["accent"], "#1e40af" if c is THEMES["light"] else "#7fa6f2"]
    vals = [[(i * 7 + j * 5 + (i * j) % 4) % 9 for j in range(6)] for i in range(6)]
    cs, mx, my = 15, x0 + 17, y0 + 64
    for i in range(6):
        for j in range(6):
            v = vals[i][j]
            col = c["warm"] if j == 4 else [c["a3"], c["a3"], c["a2"], c["a2"], c["a2"], c["accent"], c["accent"], shades16[3], shades16[3]][v]
            # FP16: finer shading via opacity
            k.raw(f'<rect x="{mx + j * cs}" y="{my + i * cs}" width="{cs - 1.5}" height="{cs - 1.5}" rx="2" fill="{col}" '
                  f'opacity="{0.55 + 0.05 * v if j != 4 else 1}"/>')
    k.t(mx + 3 * cs, my + 6 * cs + 18, "FP16", 17, c["sub"])
    k.arrow(mx + 6 * cs + 6, my + 3 * cs, mx + 6 * cs + 26, my + 3 * cs)
    qx = mx + 6 * cs + 32
    for i in range(6):
        for j in range(6):
            lvl = min(3, vals[i][j] // 2 - 1) if vals[i][j] > 1 else 0
            col = c["warm"] if j == 4 else shades16[lvl]
            k.r(qx + j * cs, my + i * cs, cs - 1.5, cs - 1.5, col, rx=2)
    k.t(qx + 3 * cs, my + 6 * cs + 18, "INT4", 17, c["sub"])
    # distribution + 4-bit levels
    by, bx, bw = y0 + 262, x0 + 18, w1 - 36
    pts = []
    for i in range(41):
        u = -2.6 + 5.2 * i / 40
        pts.append((bx + bw * i / 40, by + 46 - 70 * math.exp(-u * u / 1.1)))
    k.path("M" + " L".join(f"{p[0]:.1f},{p[1]:.1f}" for p in pts), c["accent"], 2.5)
    k.l(bx, by + 48, bx + bw, by + 48, c["line"], 2)
    for i in range(16):
        u = -2.2 + 4.4 * i / 15
        xx = bx + bw * (u + 2.6) / 5.2
        k.l(xx, by + 54, xx, by + 64, c["sub"], 2)
    k.raw(f'<rect x="{x0 + 18}" y="{y0 + 344}" width="12" height="12" rx="2" fill="{c["warm"]}"/>')
    k.t(x0 + 38, y0 + 351, "outlier channel", 15, c["sub"], 400, "start")

    # Efficient AI Serving: workloads -> serving runtime -> accelerator
    x2, w2 = x0 + w1 + 16, DW - w1 - 16
    k.panel(x2, y0, w2, DH, "Efficient AI Serving")
    labels = ["Agentic AI", "RAG", "Physical AI"]
    for i, lab in enumerate(labels):
        yy = y0 + 56 + i * 52
        k.r(x2 + 14, yy, w2 - 28, 42, c["card"], c["line"], rx=6)
        ix, iy = x2 + 36, yy + 21
        if i == 0:   # chat bubble with dots
            k.path(f"M{ix - 12},{iy - 10} h24 a4,4 0 0 1 4,4 v10 a4,4 0 0 1 -4,4 h-14 l-7,6 v-6 h-3 a4,4 0 0 1 -4,-4 v-10 a4,4 0 0 1 4,-4 z", c["accent"], 2)
            for d in (-6, 0, 6):
                k.circ(ix + d, iy - 1, 1.8, c["accent"])
        elif i == 1:  # documents + magnifier
            k.r(ix - 13, iy - 11, 16, 20, c["card"], c["accent"], rx=2, sw=2)
            k.r(ix - 9, iy - 14, 16, 20, c["card"], c["accent"], rx=2, sw=2)
            k.circ(ix + 6, iy + 3, 6, c["card"], c["accent"], 2)
            k.l(ix + 10, iy + 7, ix + 15, iy + 12, c["accent"], 2.5)
        else:         # robot arm
            k.path(f"M{ix - 12},{iy + 12} h16 M{ix - 4},{iy + 12} L{ix - 4},{iy + 2} L{ix + 6},{iy - 8} L{ix + 13},{iy - 3}", c["accent"], 2.5)
            k.circ(ix - 4, iy + 2, 3, c["card"], c["accent"], 2)
            k.circ(ix + 6, iy - 8, 3, c["card"], c["accent"], 2)
        k.t(x2 + 58, yy + 22, lab, 18, anchor="start")
    k.path(f"M{x2 + w2 / 2},{y0 + 214} L{x2 + w2 / 2},{y0 + 230}", c["sub"], 2)
    k.arrow(x2 + w2 / 2, y0 + 214, x2 + w2 / 2, y0 + 234)
    rx_, rw = x2 + 14, w2 - 28
    k.r(rx_, y0 + 238, rw, 60, c["card"], c["accent"], rx=6, sw=2)
    k.t(rx_ + rw / 2, y0 + 256, "serving runtime", 16, c["sub"], 400)
    for i, lab in enumerate(["batch", "KV", "search"]):
        bw_ = (rw - 24 - 12) / 3
        bx_ = rx_ + 12 + i * (bw_ + 6)
        k.r(bx_, y0 + 268, bw_, 22, c["a3"], rx=3)
        k.t(bx_ + bw_ / 2, y0 + 279.5, lab, 13, c["ink"])
    k.arrow(x2 + w2 / 2, y0 + 300, x2 + w2 / 2, y0 + 318)
    hx, hw = x2 + w2 / 2 - 52, 104
    k.r(hx, y0 + 322, hw, 38, c["accent"], rx=5)
    for i in range(5):
        px = hx + 14 + i * 19
        k.l(px, y0 + 360, px, y0 + 368, c["accent"], 2)
    k.t(hx + hw / 2, y0 + 341.5, "NPU / GPU", 15, "#ffffff")


# --------------------------------------------------------------------------- Circuits
def d_circuits(k, x0, y0):
    c = k.c
    w1 = 300
    k.panel(x0, y0, w1, DH, "ASIC")
    S = 262
    dx, dy = x0 + (w1 - S) / 2, y0 + 58
    k.r(dx, dy, S, S + 40, c["card"], c["ink"], rx=4, sw=2.5)  # die
    # pad ring
    n = 13
    for i in range(n):
        px = dx + 14 + i * (S - 28) / (n - 1)
        k.r(px - 4, dy + 5, 8, 9, c["warm"], rx=1)
        k.r(px - 4, dy + S + 40 - 14, 8, 9, c["warm"], rx=1)
    for i in range(n + 2):
        py = dy + 16 + i * (S + 40 - 32) / (n + 1)
        k.r(dx + 5, py - 4, 9, 8, c["warm"], rx=1)
        k.r(dx + S - 14, py - 4, 9, 8, c["warm"], rx=1)
    cx, cy, cw, ch = dx + 22, dy + 22, S - 44, S - 4
    # 4 PE clusters
    pw = (cw - 74 - 8) / 2
    for a in range(2):
        for b in range(2):
            px, py = cx + a * (pw + 8), cy + b * (pw + 8)
            k.r(px, py, pw, pw, c["a3"], c["accent"], rx=3, sw=1.5)
            g = (pw - 16) / 4
            for i in range(4):
                for j in range(4):
                    k.r(px + 8 + j * g + 1, py + 8 + i * g + 1, g - 3, g - 3,
                        c["accent"] if (i + j + a + b) % 3 == 0 else c["a2"], rx=1)
    k.t(cx + pw + 4, cy + 2 * pw + 8 + 14, "PE clusters", 15, c["sub"], 400)
    sx = cx + 2 * pw + 16
    k.r(sx, cy, cw - (sx - cx), 2 * pw + 8, c["panel"], c["line"], rx=3)
    for i in range(7):
        yy = cy + 14 + i * (2 * pw - 20) / 6
        k.l(sx + 8, yy, sx + cw - (sx - cx) - 8, yy, c["line"], 2)
    k.t(sx + (cw - (sx - cx)) / 2, cy + pw + 4, "SRAM", 16, rot=-90)
    by_ = cy + 2 * pw + 32
    bot = dy + S + 40 - 22
    k.r(cx, by_, cw * 0.46, bot - by_, c["panel"], c["line"], rx=3)
    k.t(cx + cw * 0.23, (by_ + bot) / 2, "CTRL", 15)
    k.r(cx + cw * 0.5, by_, cw * 0.5, bot - by_, c["panel"], c["line"], rx=3)
    k.t(cx + cw * 0.75, (by_ + bot) / 2, "NoC · I/O", 15)

    # FPGA fabric
    x2, w2 = x0 + w1 + 16, DW - w1 - 16
    k.panel(x2, y0, w2, DH, "FPGA")
    cols, rows, s, gap = 4, 6, 26, 12
    fx = x2 + (w2 - (cols * s + (cols - 1) * gap)) / 2
    fy = y0 + 66
    mapped = {(1, 1), (1, 2), (2, 1), (2, 2), (3, 1), (3, 2), (4, 2)}
    for i in range(rows + 1):  # routing channels
        yy = fy - gap / 2 + i * (s + gap)
        k.l(fx - 6, yy, fx + cols * (s + gap) - gap + 6, yy, c["line"], 1.5)
    for j in range(cols + 1):
        xx = fx - gap / 2 + j * (s + gap)
        k.l(xx, fy - 6, xx, fy + rows * (s + gap) - gap + 6, c["line"], 1.5)
    for i in range(rows + 1):
        for j in range(cols + 1):
            k.r(fx - gap / 2 + j * (s + gap) - 3, fy - gap / 2 + i * (s + gap) - 3, 6, 6, c["sub"], rx=1)
    for i in range(rows):
        for j in range(cols):
            on = (i, j) in mapped
            k.r(fx + j * (s + gap), fy + i * (s + gap), s, s, c["accent"] if on else c["card"],
                c["accent"] if on else c["line"], rx=3)
    k.t(x2 + w2 / 2, y0 + DH - 22, "accelerator on fabric", 14, c["sub"], 400)


# --------------------------------------------------------------------------- Architecture
def d_architecture(k, x0, y0):
    c = k.c
    w1 = 276
    k.panel(x0, y0, w1, DH, "Microarchitecture")
    k.r(x0 + 14, y0 + 54, w1 - 28, 32, c["card"], c["line"], rx=5)
    k.t(x0 + w1 / 2, y0 + 70, "Controller", 16)
    # memory hierarchy
    for i, lab in enumerate(["GLB", "L2", "L1"]):
        k.r(x0 + 14, y0 + 100 + i * 58, 52, 48, c["card"], c["line"], rx=5)
        k.t(x0 + 40, y0 + 124 + i * 58, lab, 16)
    # PE array (systolic): row/column arrows
    px, py, s, g = x0 + 84, y0 + 100, 36, 8
    for i in range(4):
        for j in range(4):
            on = (i + j) in (2, 3)
            k.r(px + j * (s + g), py + i * (s + g), s, s, c["accent"] if on else c["card"],
                c["accent"] if on else c["line"], rx=4)
            k.t(px + j * (s + g) + s / 2, py + i * (s + g) + s / 2 + 1, "PE", 12, "#ffffff" if on else c["sub"])
    for i in range(4):
        k.arrow(x0 + 68, py + i * (s + g) + s / 2, px - 4, py + i * (s + g) + s / 2, c["sub"], 1.8)
    k.r(x0 + 14, y0 + 300, w1 - 28, 32, c["card"], c["line"], rx=5)
    k.t(x0 + w1 / 2, y0 + 316, "On-chip NoC", 16)
    for j in range(4):
        xx = px + j * (s + g) + s / 2
        k.l(xx, py + 4 * (s + g) - g, xx, y0 + 300, c["line"], 1.8)
    k.t(x0 + w1 / 2, y0 + 356, "dataflow · number formats", 14, c["sub"], 400)

    # Memory-centric: DRAM with PIM + SSD with in-storage accelerators
    x2, w2 = x0 + w1 + 16, DW - w1 - 16
    k.panel(x2, y0, w2, DH, "Memory-Centric")
    iw = w2 - 28
    k.r(x2 + 14, y0 + 54, iw, 128, c["card"], c["line"], rx=6)
    k.t(x2 + 26, y0 + 70, "DRAM", 15, anchor="start")
    bw = (iw - 16 - 12) / 3
    for i in range(3):
        bx = x2 + 22 + i * (bw + 6)
        k.r(bx, y0 + 84, bw, 42, c["panel"], c["line"], rx=3)
        k.t(bx + bw / 2, y0 + 105, "Bank", 13, c["sub"])
        k.r(bx, y0 + 132, bw, 40, c["warm"], rx=3)
        k.t(bx + bw / 2, y0 + 152, "PIM", 13, "#3b2a05" if c is THEMES["light"] else "#1a1203")
    k.l(x2 + w2 / 2, y0 + 184, x2 + w2 / 2, y0 + 200, c["sub"], 2.5)
    k.r(x2 + 14, y0 + 202, iw, 162, c["card"], c["line"], rx=6)
    k.t(x2 + 26, y0 + 218, "SSD", 15, anchor="start")
    aw = (iw - 16 - 12) / 3
    for i in range(3):
        ax = x2 + 22 + i * (aw + 6)
        k.r(ax, y0 + 232, aw, 30, c["accent"], rx=3)
        k.t(ax + aw / 2, y0 + 247.5, "ACC", 13, "#ffffff")
        k.l(ax + aw / 2, y0 + 262, ax + aw / 2, y0 + 272, c["sub"], 2)
        for r_ in range(3):
            k.r(ax + 4, y0 + 274 + r_ * 26, aw - 8, 20, c["panel"], c["line"], rx=2)
    k.t(x2 + w2 / 2, y0 + 372, "", 1)


PILLARS = [
    ("algorithm", "Algorithm", d_algorithm, "QUANTIZATION &amp; EFFICIENT AI SERVING"),
    ("circuits", "Circuits", d_circuits, "ASIC &amp; FPGA"),
    ("architecture", "Architecture", d_architecture, "MICROARCHITECTURE &amp; MEMORY-CENTRIC"),
]


def logo_href():
    p = "assets/img/acalab-logo-header.png"
    return "data:image/png;base64," + base64.b64encode(open(p, "rb").read()).decode()


def overview(theme):
    c = THEMES[theme]
    k = K(c)
    W, H = 1800, 1000
    k.r(0, 0, W, H, c["bg"], rx=0)
    cw, ch, top, gap = 566, 590, 30, 17
    xs = [40 + i * (cw + gap) for i in range(3)]
    for i, (x, (_, title, draw, _)) in enumerate(zip(xs, PILLARS)):
        k.r(x, top, cw, ch, c["card"], c["line"], rx=12, sw=2)
        k.t(x + 33, top + 42, f"0{i + 1}", 24, c["accent"], anchor="start")
        k.t(x + 33, top + 96, title, 54, anchor="start")
        sc = 1.06
        k.raw(f'<g transform="translate({x + (cw - DW * sc) / 2:.1f},{top + 150}) scale({sc})">')
        draw(k, 0, 0)
        k.raw("</g>")
    by = 670
    mid = [x + cw / 2 for x in xs]
    for m in mid:
        k.l(m, top + ch, m, by - 22, c["line"], 2)
    k.l(mid[0], by - 22, mid[2], by - 22, c["line"], 2)
    k.l(mid[1], by - 22, mid[1], by, c["line"], 2)
    k.r(40, by, W - 80, H - by - 30, c["band"], rx=12)
    lh = 150
    lw = lh * 480 / 223
    k.raw(f'<image x="120" y="{by + (H - by - 30 - lh) / 2:.1f}" width="{lw:.1f}" height="{lh}" xlink:href="{logo_href()}"/>')
    sx = 120 + lw + 60
    k.l(sx, by + 70, sx, H - 100, "#ffffff55" if False else c["band_sub"], 1.5)
    k.t(sx + 60, by + 128, "Full-Stack AI Acceleration", 68, c["band_ink"], anchor="start")
    k.t(sx + 62, by + 196, "Algorithm  ·  Circuits  ·  Architecture", 32, c["band_sub"], 400, anchor="start")
    return k.svg(W, H)


# --------------------------------------------------------------------------- area images (own scenes)
MONO = "DejaVu Sans Mono"


def a_algorithm(k):
    """Bold spot illustration: bit-width ladder (quantization) + the three serving workloads."""
    c = k.c
    k.t(120, 92, "bit-width", 30, c["sub"], 400, anchor="start")
    cell, x0 = 33, 250
    for i, (lab, n) in enumerate([("16-bit", 16), ("8-bit", 8), ("4-bit", 4)]):
        y = 128 + i * 96
        k.t(226, y + 36, lab, 38, anchor="end")
        last = i == 2
        for j in range(n):
            k.r(x0 + j * cell, y, cell - 5, 72, c["accent"] if last else (c["a2"] if i == 1 else c["a3"]), rx=5)
    k.arrow(x0 + 4 * cell + 24, 128 + 2 * 96 + 36, x0 + 4 * cell + 120, 128 + 2 * 96 + 36, c["accent"], 4)
    k.t(x0 + 4 * cell + 140, 128 + 2 * 96 + 37, "4× smaller", 36, c["accent"], anchor="start")
    # workloads
    k.l(100, 448, 800, 448, c["line"], 2)
    names = ["Agentic AI", "RAG", "Physical AI"]
    for i, nm in enumerate(names):
        cx, cy = 200 + i * 250, 528
        s_ = 2.2
        k.raw(f'<g transform="translate({cx},{cy}) scale({s_})">')
        ix, iy = 0, 0
        if i == 0:
            k.path("M-13,-11 h26 a4,4 0 0 1 4,4 v11 a4,4 0 0 1 -4,4 h-15 l-8,7 v-7 h-3 a4,4 0 0 1 -4,-4 v-11 a4,4 0 0 1 4,-4 z", c["accent"], 2.2)
            for d in (-7, 0, 7):
                k.circ(d, -1, 2, c["accent"])
        elif i == 1:
            k.r(-14, -12, 17, 22, c["card"], c["accent"], rx=2, sw=2.2)
            k.r(-10, -16, 17, 22, c["card"], c["accent"], rx=2, sw=2.2)
            k.circ(7, 4, 6.5, c["card"], c["accent"], 2.2)
            k.l(12, 9, 17, 14, c["accent"], 2.6)
        else:
            k.path("M-13,13 h18 M-4,13 L-4,2 L7,-9 L15,-3", c["accent"], 2.6)
            k.circ(-4, 2, 3.2, c["card"], c["accent"], 2)
            k.circ(7, -9, 3.2, c["card"], c["accent"], 2)
        k.raw("</g>")
        k.t(cx, cy + 74, nm, 30)


def a_circuits(k):
    """Bold spot illustration: an ASIC die next to an FPGA fabric."""
    c = k.c
    # ASIC
    S, x, y = 330, 100, 150
    for i in range(8):
        p_ = x + 30 + i * (S - 60) / 7
        q_ = y + 30 + i * (S - 60) / 7
        k.r(p_ - 7, y - 26, 14, 26, c["sub"], rx=2)
        k.r(p_ - 7, y + S, 14, 26, c["sub"], rx=2)
        k.r(x - 26, q_ - 7, 26, 14, c["sub"], rx=2)
        k.r(x + S, q_ - 7, 26, 14, c["sub"], rx=2)
    k.r(x, y, S, S, c["ink"], rx=14)
    k.r(x + 26, y + 26, S - 52, S - 52, c["card"], rx=6)
    g = (S - 52 - 24 - 3 * 10) / 4
    for i in range(4):
        for j in range(3):
            k.r(x + 38 + j * (g + 10), y + 38 + i * (g + 10), g, g, c["accent"] if (i + j) % 2 == 0 else c["a2"], rx=4)
    k.r(x + 38 + 3 * (g + 10), y + 38, g, 4 * g + 30, c["warm"], rx=4)
    k.t(x + S / 2, y + S + 76, "ASIC", 40)
    # FPGA
    fx, fy, n, s2, gap = 506, 167, 4, 56, 24
    span = n * s2 + (n - 1) * gap
    for i in range(n + 1):
        yy = fy - gap / 2 + i * (s2 + gap)
        k.l(fx - 14, yy, fx + span + 14, yy, c["line"], 3)
        xx = fx - gap / 2 + i * (s2 + gap)
        k.l(xx, fy - 14, xx, fy + span + 14, c["line"], 3)
    lit = {(0, 1), (1, 1), (1, 2), (2, 2), (2, 1), (3, 2)}
    for i in range(n):
        for j in range(n):
            on = (i, j) in lit
            k.r(fx + j * (s2 + gap), fy + i * (s2 + gap), s2, s2, c["accent"] if on else c["card"],
                c["accent"] if on else c["line"], rx=6, sw=3)
    for i in range(n + 1):
        for j in range(n + 1):
            k.r(fx - gap / 2 + j * (s2 + gap) - 5, fy - gap / 2 + i * (s2 + gap) - 5, 10, 10, c["sub"], rx=2)
    k.t(fx + span / 2, y + S + 76, "FPGA", 40)


def a_architecture(k):
    """Bold spot illustration: compute stacked on memory - accelerator, DRAM with PIM, SSD with in-storage compute."""
    c = k.c
    x, w = 290, 520
    layers = [("Accelerator", 96), ("DRAM", 260), ("SSD", 424)]
    for lab, y in layers:
        k.t(x - 24, y + 52, lab, 32, anchor="end")
    # accelerator: PE row
    k.r(x, 96, w, 104, c["card"], c["accent"], rx=10, sw=3)
    for j in range(8):
        k.r(x + 20 + j * 62, 118, 50, 60, c["accent"] if j % 3 != 1 else c["a2"], rx=6)
    # DRAM banks with PIM
    k.r(x, 260, w, 104, c["card"], c["line"], rx=10, sw=3)
    for j in range(6):
        bx = x + 20 + j * 82
        k.r(bx, 278, 70, 34, c["a3"], rx=5)
        k.r(bx, 318, 70, 28, c["warm"], rx=5)
    # SSD channels with ACC
    k.r(x, 424, w, 104, c["card"], c["line"], rx=10, sw=3)
    for j in range(6):
        bx = x + 20 + j * 82
        k.r(bx, 442, 70, 28, c["accent"], rx=5)
        k.r(bx, 476, 70, 14, c["a3"], rx=3)
        k.r(bx, 494, 70, 14, c["a3"], rx=3)
    # data paths
    for xx in (x + 120, x + 260, x + 400):
        k.arrow(xx, 258, xx, 204, c["sub"], 3.5)
        k.arrow(xx, 422, xx, 368, c["sub"], 3.5)
    # legend
    k.r(x, 562, 26, 26, c["warm"], rx=4)
    k.t(x + 38, 576, "PIM", 28, c["sub"], 400, anchor="start")
    k.r(x + 150, 562, 26, 26, c["accent"], rx=4)
    k.t(x + 188, 576, "compute near data", 28, c["sub"], 400, anchor="start")


AREA_SCENES = [a_algorithm, a_circuits, a_architecture]


def area(theme, idx):
    c = THEMES[theme]
    key, title, _draw, sub = PILLARS[idx]
    k = K(c)
    W = H = 900
    k.r(0, 0, W, H, c["bg"], rx=0)
    k.r(40, 40, W - 80, 610, c["card"], c["line"], rx=14, sw=2)
    k.raw('<g>')
    AREA_SCENES[idx](k)
    k.raw('</g>')
    k.t(44, 688, f"0{idx + 1}", 30, c["accent"], anchor="start")
    k.l(96, 688, 156, 688, c["accent"], 3)
    k.t(40, 772, title, 90, anchor="start")
    k.t(44, 850, sub, 26, c["sub"], anchor="start")
    return k.svg(W, H), key


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    for theme in THEMES:
        open(f"{out}/overview-{theme}.svg", "w").write(overview(theme))
        for i in range(3):
            svg, key = area(theme, i)
            open(f"{out}/area-{key}-{theme}.svg", "w").write(svg)
