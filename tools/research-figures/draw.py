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
    """LLM serving scene: requests -> batcher -> decoder layers (INT4 weights) with a compressed KV cache."""
    c = k.c
    # requests
    reqs = [("Agentic AI", 0), ("RAG", 1), ("Physical AI", 2)]
    for lab, i in reqs:
        y = 120 + i * 92
        k.r(70, y, 170, 64, c["card"], c["line"], rx=8)
        ix, iy = 98, y + 32
        if i == 0:
            k.path(f"M{ix - 13},{iy - 11} h26 a4,4 0 0 1 4,4 v11 a4,4 0 0 1 -4,4 h-15 l-8,7 v-7 h-3 a4,4 0 0 1 -4,-4 v-11 a4,4 0 0 1 4,-4 z", c["accent"], 2.2)
            for d in (-7, 0, 7):
                k.circ(ix + d, iy - 1, 2, c["accent"])
        elif i == 1:
            k.r(ix - 14, iy - 12, 17, 22, c["card"], c["accent"], rx=2, sw=2.2)
            k.r(ix - 10, iy - 16, 17, 22, c["card"], c["accent"], rx=2, sw=2.2)
            k.circ(ix + 7, iy + 4, 6.5, c["card"], c["accent"], 2.2)
            k.l(ix + 12, iy + 9, ix + 17, iy + 14, c["accent"], 2.6)
        else:
            k.path(f"M{ix - 13},{iy + 13} h18 M{ix - 4},{iy + 13} L{ix - 4},{iy + 2} L{ix + 7},{iy - 9} L{ix + 15},{iy - 3}", c["accent"], 2.6)
            k.circ(ix - 4, iy + 2, 3.2, c["card"], c["accent"], 2)
            k.circ(ix + 7, iy - 9, 3.2, c["card"], c["accent"], 2)
        k.t(124, y + 33, lab, 20, anchor="start")
        k.arrow(242, y + 32, 286, 268 + (i - 1) * 18)
    # batcher
    k.r(290, 218, 46, 120, c["a3"], c["accent"], rx=6, sw=2)
    k.t(313, 278, "batch", 16, rot=-90)
    k.arrow(338, 278, 372, 278)
    # LLM block
    k.r(376, 86, 250, 464, c["panel"], rx=12)
    k.t(501, 116, "LLM decoder", 22)
    for i in range(3):
        y = 146 + i * 122
        k.r(392, y, 218, 104, c["card"], c["line"], rx=8)
        k.r(404, y + 14, 92, 76, c["a3"], rx=6)
        k.t(450, y + 52, "Attention", 16)
        k.r(506, y + 14, 92, 76, c["card"], c["accent"], rx=6, sw=2)
        k.t(552, y + 44, "FFN", 17)
        k.r(524, y + 60, 56, 20, c["accent"], rx=4)
        k.t(552, y + 70.5, "INT4", 13, "#ffffff")
        if i < 2:
            k.arrow(501, y + 104, 501, y + 122)
        # to KV cache
        k.arrow(450, y + 92, 450, y + 98, c["sub"])
        k.path(f"M{496},{y + 30} C{640},{y + 30} {640},{y + 30} {664},{y + 40 + i * 10}", c["sub"], 1.8)
    k.arrow(626, 520, 664, 520)
    k.t(700, 520, "tokens", 18, c["sub"], 400, anchor="start")
    # KV cache
    k.r(664, 86, 166, 380, c["card"], c["accent"], rx=10, sw=2)
    k.t(747, 114, "KV cache", 20)
    for r_ in range(9):
        for q_ in range(6):
            lvl = (r_ * 3 + q_ * 5) % 4
            col = [c["a3"], c["a2"], c["accent"], c["warm"]][lvl] if (r_ + q_) % 5 else c["a3"]
            k.r(682 + q_ * 22, 136 + r_ * 26, 18, 18, col, rx=3)
    k.t(747, 384, "≤ 4-bit indices", 16, c["sub"], 400)
    k.l(682, 404, 812, 404, c["line"], 1.5)
    for i in range(4):
        k.r(682 + i * 34, 412, 28, 26, c["panel"], c["line"], rx=3)
    k.t(747, 450, "codebooks", 15, c["sub"], 400)


def a_circuits(k):
    """RTL-to-silicon flow: RTL -> synthesis -> FPGA prototype / ASIC tape-out."""
    c = k.c
    # RTL code card
    k.r(70, 80, 330, 230, c["card"], c["line"], rx=10)
    k.t(92, 108, "RTL", 22, anchor="start")
    lines = [("module", " pe_array #(N=16)"), ("  input", " clk, rst_n,"), ("  input", " [7:0] a, w,"),
             ("  output", " [23:0] psum"), ("  always", " @(posedge clk)"), ("endmodule", "")]
    for i, (kw, rest) in enumerate(lines):
        y = 146 + i * 26
        k.raw(f'<text x="92" y="{y}" font-family="{MONO}" font-size="15" dominant-baseline="middle" xml:space="preserve">'
              f'<tspan fill="{c["accent"]}">{kw}</tspan><tspan fill="{c["ink"]}">{rest}</tspan></text>')
    # synthesis: gate netlist
    k.r(440, 80, 390, 230, c["card"], c["line"], rx=10)
    k.t(462, 108, "Synthesis", 22, anchor="start")
    def gate(x, y):
        k.path(f"M{x},{y} h18 a18,18 0 0 1 0,36 h-18 z", c["ink"], 2, c["a3"])
    for (gx, gy) in [(480, 140), (480, 230), (600, 185), (720, 150), (720, 236)]:
        gate(gx, gy)
    for (x1, y1, x2, y2) in [(516, 158, 600, 195), (516, 248, 600, 211), (636, 203, 720, 168), (636, 203, 720, 254)]:
        k.path(f"M{x1},{y1} H{(x1 + x2) / 2} V{y2} H{x2}", c["sub"], 2)
    for gy in (146, 166, 236, 256):
        k.l(458, gy, 480, gy, c["sub"], 2)
    for gy in (168, 254):
        k.l(756, gy, 790, gy, c["sub"], 2)
        k.circ(794, gy, 4, c["accent"])
    k.arrow(400, 196, 438, 196)
    # branches
    k.path("M635,312 V340 H235 V372", c["sub"], 2.2)
    k.path("M635,340 H635 V372", c["sub"], 2.2)
    k.arrow(235, 362, 235, 376)
    k.arrow(635, 362, 635, 376)
    # FPGA prototype board
    k.r(70, 380, 330, 240, c["card"], c["line"], rx=10)
    k.t(92, 408, "FPGA prototype", 22, anchor="start")
    k.r(100, 430, 270, 160, "#14532d" if c is THEMES["light"] else "#0f3d22", rx=8)
    k.r(180, 468, 92, 92, "#111827", rx=4)
    for i in range(7):
        k.l(186 + i * 13, 462, 186 + i * 13, 468, "#9ca3af", 2)
        k.l(186 + i * 13, 560, 186 + i * 13, 566, "#9ca3af", 2)
    k.t(226, 514, "FPGA", 15, "#e5e7eb")
    for i in range(4):
        k.r(296, 452 + i * 30, 52, 20, "#d1d5db", rx=2)
    k.r(116, 452, 44, 30, "#9ca3af", rx=2)
    k.r(116, 540, 44, 30, "#9ca3af", rx=2)
    # ASIC die
    k.r(440, 380, 390, 240, c["card"], c["line"], rx=10)
    k.t(462, 408, "ASIC tape-out", 22, anchor="start")
    dx, dy, S = 540, 428, 176
    k.r(dx, dy, S, S, "#7c4a12" if c is THEMES["light"] else "#6b3f0e", "#3b2206", rx=4, sw=2)
    for i in range(14):
        p_ = dx + 10 + i * (S - 20) / 13
        q_ = dy + 10 + i * (S - 20) / 13
        k.r(p_ - 3, dy + 3, 6, 7, "#f2c879", rx=1)
        k.r(p_ - 3, dy + S - 10, 6, 7, "#f2c879", rx=1)
        k.r(dx + 3, q_ - 3, 7, 6, "#f2c879", rx=1)
        k.r(dx + S - 10, q_ - 3, 7, 6, "#f2c879", rx=1)
    blocks = [(18, 18, 60, 64, "PE"), (82, 18, 60, 64, "PE"), (146, 18, 12, 140, ""), (18, 86, 124, 34, "SRAM"),
              (18, 124, 60, 34, "CTRL"), (82, 124, 60, 34, "I/O")]
    for bx, by, bw, bh, lab in blocks:
        k.r(dx + bx, dy + by, bw, bh, "none", "#f8e3b5", rx=1, sw=1.6)
        if lab:
            k.t(dx + bx + bw / 2, dy + by + bh / 2, lab, 13, "#fbe9c6")


def a_architecture(k):
    """System view: host CPU, AI accelerator (microarchitecture), and memory-centric compute near DRAM and SSD."""
    c = k.c
    # host CPU
    k.r(70, 250, 130, 120, c["card"], c["line"], rx=10)
    for i in range(2):
        for j in range(2):
            k.r(92 + j * 46, 268 + i * 44, 38, 36, c["panel"], c["line"], rx=4)
    k.t(135, 392, "Host CPU", 18, c["sub"])
    # accelerator
    k.r(250, 96, 300, 430, c["panel"], rx=12)
    k.t(400, 128, "AI accelerator", 22)
    k.r(268, 150, 264, 34, c["card"], c["line"], rx=5)
    k.t(400, 167, "Controller · scheduler", 15)
    k.r(268, 196, 52, 234, c["card"], c["line"], rx=5)
    k.t(294, 313, "Global buffer", 14, rot=-90)
    s, g, px, py = 40, 8, 334, 200
    for i in range(5):
        for j in range(4):
            on = (i + j) in (3, 4)
            k.r(px + j * (s + g), py + i * (s + g) - 4, s, s, c["accent"] if on else c["card"],
                c["accent"] if on else c["line"], rx=4)
    for i in range(5):
        k.arrow(322, py + i * (s + g) + 16, px - 3, py + i * (s + g) + 16, c["sub"], 1.6)
    k.r(268, 448, 264, 34, c["card"], c["line"], rx=5)
    k.t(400, 465, "On-chip NoC", 15)
    k.t(400, 506, "dataflow · number formats", 15, c["sub"], 400)
    k.arrow(202, 310, 248, 310)
    k.arrow(248, 326, 202, 326)
    # memory-centric group
    k.raw(f'<rect x="590" y="96" width="240" height="430" rx="12" fill="none" stroke="{c["accent"]}" '
          f'stroke-width="2" stroke-dasharray="7 6"/>')
    k.t(710, 124, "Memory-centric", 20, c["accent"])
    # DRAM + PIM
    k.r(606, 146, 208, 158, c["card"], c["line"], rx=8)
    k.t(620, 166, "DRAM", 16, anchor="start")
    for i in range(4):
        bx = 618 + i * 48
        k.r(bx, 182, 40, 48, c["panel"], c["line"], rx=3)
        k.r(bx, 236, 40, 52, c["warm"], rx=3)
        k.t(bx + 20, 262, "PIM", 12, "#3b2a05" if c is THEMES["light"] else "#1a1203")
    # SSD + ACC
    k.r(606, 324, 208, 186, c["card"], c["line"], rx=8)
    k.t(620, 344, "SSD", 16, anchor="start")
    for i in range(4):
        bx = 618 + i * 48
        k.r(bx, 360, 40, 30, c["accent"], rx=3)
        k.t(bx + 20, 375, "ACC", 12, "#ffffff")
        for r_ in range(3):
            k.r(bx + 3, 400 + r_ * 34, 34, 26, c["panel"], c["line"], rx=2)
    k.arrow(552, 228, 604, 228)
    k.arrow(552, 420, 604, 420)
    k.t(400, 572, "compute moves to where the data lives", 17, c["sub"], 400)


AREA_SCENES = [a_algorithm, a_circuits, a_architecture]


def area(theme, idx):
    c = THEMES[theme]
    key, title, _draw, sub = PILLARS[idx]
    k = K(c)
    W = H = 900
    k.r(0, 0, W, H, c["bg"], rx=0)
    k.r(40, 40, W - 80, 610, c["card"], c["line"], rx=14, sw=2)
    k.raw(f'<g transform="translate(0,{[32, 0, 34][idx]})">')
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
