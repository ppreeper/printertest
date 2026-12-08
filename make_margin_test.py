#!/usr/bin/env python3
"""
Printer margin / non-printable-area test pages, multiple media sizes.

Generates full-bleed (edge-to-edge) test PDFs so you can print at 100% /
"Actual size" and measure, per side, the distance from the physical paper edge
to the first printed tick mark = that side's non-printable margin.

Layout adapts to page size:
  full   (>=150mm min side: US Letter, Legal, A4)
           rulers + concentric frames + corner crosshairs + 100/50mm scale
           bars + title + print instructions
  medium (60-150mm min side: 4x3 .. 4x8)
           rulers + frames + crosshairs + 50mm scale bar + small size title
  tiny   (<60mm min side: 4x1, 4x1.5, 4x2)
           rulers + crosshairs + 25mm scale bar + tiny size label

Usage:  python3 make_margin_test.py
"""

from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas

MM = 72.0 / 25.4                 # points per millimetre
INK = HexColor("#111111")
FAINT = HexColor("#9aa0a6")
ACCENT = HexColor("#c0392b")

# tag, width_in, height_in
SIZES = [
    ("4x1",   4.0,      1.0),
    ("4x1.5", 4.0,      1.5),
    ("4x2",   4.0,      2.0),
    ("4x3",   4.0,      3.0),
    ("4x4",   4.0,      4.0),
    ("4x6",   4.0,      6.0),
    ("4x8",   4.0,      8.0),
    ("letter", 8.5,     11.0),
    ("legal", 8.5,      14.0),
    ("a4",    210 / 25.4, 297 / 25.4),
]

TICK_EVERY = 1                   # mm between tick marks
MAJOR_EVERY = 10                 # mm for long ticks + labels

# Title text after the em-dash, for the full-size pages
TITLES = {
    "letter": "US Letter (8.5 x 11 in)",
    "legal":  "US Legal (8.5 x 14 in)",
    "a4":     "A4 (210.0 x 297.0 mm)",
}


def mm(v):
    return v * MM


def config_for(w_mm, h_mm):
    m = min(w_mm, h_mm)
    if m >= 150:
        return dict(tick=(2.5, 4.5, 7.0), font=5.5, arm=6.0, circ=2.0,
                    bars=[100, 50], frames=True, title=True, instr=True,
                    title_size=13, sub_size=8, bar_font=7)
    if m >= 60:
        return dict(tick=(1.5, 3.0, 4.5), font=4.5, arm=4.0, circ=1.5,
                    bars=[50], frames=True, title=True, instr=False,
                    title_size=7, sub_size=5, bar_font=5.5)
    return dict(tick=(1.0, 2.0, 3.0), font=4.0, arm=2.5, circ=1.0,
                bars=[25], frames=False, title=False, instr=False,
                title_size=6, sub_size=4, bar_font=4.5)


def generate(tag, w_in, h_in):
    W, H = mm(w_in * 25.4), mm(h_in * 25.4)   # page size in points
    w_mm, h_mm = w_in * 25.4, h_in * 25.4
    cfg = config_for(w_mm, h_mm)
    t_minor, t_mid, t_major = cfg["tick"]

    out = f"margin_test_{tag}.pdf"
    c = canvas.Canvas(out, pagesize=(W, H))
    c.setTitle(f"Printer Margin Test - {tag}")

    cx = W / 2

    # -- concentric reference frames ----------------------------------------
    if cfg["frames"]:
        c.setLineWidth(0.5)
        c.setStrokeColor(FAINT)
        for d in (2, 4, 6, 8, 10):
            c.rect(mm(d), mm(d), W - 2 * mm(d), H - 2 * mm(d))
        if cfg["title"]:
            c.setFont("Helvetica", 5)
            c.setFillColor(FAINT)
            c.drawString(mm(11), H - mm(11), "10mm")

    # -- rulers on all four edges -------------------------------------------
    c.setStrokeColor(INK)
    c.setFillColor(INK)

    def tick_len(v):
        if v % MAJOR_EVERY == 0:
            return t_major
        if v % 5 == 0:
            return t_mid
        return t_minor

    n_w = int(w_mm // TICK_EVERY)
    n_h = int(h_mm // TICK_EVERY)

    # bottom (y=0, ticks up) / top (y=H, ticks down)
    for i in range(n_w + 1):
        v = i * TICK_EVERY
        x, tl = mm(v), mm(tick_len(v))
        c.setLineWidth(0.4 if tl < mm(t_mid) else 0.5)
        c.line(x, 0, x, tl)
        c.line(x, H, x, H - tl)
        if v % MAJOR_EVERY == 0 and v > 0:
            c.setFont("Helvetica", cfg["font"])
            c.drawCentredString(x, tl + 2, str(v))
            c.drawCentredString(x, H - tl - 2 - cfg["font"], str(v))
    # left (x=0, ticks right) / right (x=W, ticks left)
    for i in range(n_h + 1):
        v = i * TICK_EVERY
        y, tl = mm(v), mm(tick_len(v))
        c.setLineWidth(0.4 if tl < mm(t_mid) else 0.5)
        c.line(0, y, tl, y)
        c.line(W, y, W - tl, y)
        if v % MAJOR_EVERY == 0 and v > 0:
            c.setFont("Helvetica", cfg["font"])
            c.drawString(tl + 2, y - 1.5, str(v))
            c.drawRightString(W - tl - 2, y - 1.5, str(v))

    # -- corner registration crosshairs -------------------------------------
    c.setLineWidth(0.6)
    arm, circ = mm(cfg["arm"]), mm(cfg["circ"])
    for (px, py) in [(0, 0), (W, 0), (0, H), (W, H)]:
        c.line(px - arm, py, px + arm, py)
        c.line(px, py - arm, px, py + arm)
        c.circle(px, py, circ, stroke=1, fill=0)

    # -- scale-verification bars --------------------------------------------
    bar_y = H / 2
    for k, bar_mm in enumerate(cfg["bars"]):
        y = bar_y + (len(cfg["bars"]) - 1 - k) * mm(14) if len(cfg["bars"]) > 1 else bar_y
        bw = mm(bar_mm)
        x0, x1 = cx - bw / 2, cx + bw / 2
        c.setLineWidth(1.2)
        c.setStrokeColor(ACCENT)
        c.setFillColor(ACCENT)
        c.line(x0, y, x1, y)
        c.line(x0, y - mm(2), x0, y + mm(2))
        c.line(x1, y - mm(2), x1, y + mm(2))
        c.setLineWidth(0.4)
        for i in range(int(bar_mm) + 1):
            tx = x0 + mm(i)
            c.line(tx, y, tx, y + (mm(1.5) if i % 5 == 0 else mm(0.8)))
        c.setFont("Helvetica-Bold", cfg["bar_font"])
        c.drawCentredString(cx, y + mm(3), f"{bar_mm}.0 mm")

    # -- size label (tiny pages) --------------------------------------------
    if not cfg["title"]:
        c.setFont("Helvetica-Bold", cfg["title_size"])
        c.setFillColor(INK)
        c.drawCentredString(cx, bar_y - mm(5), f"{tag.replace('x', ' × ')} in")

    # -- title + instructions (full pages) ----------------------------------
    if cfg["title"]:
        c.setFillColor(INK)
        c.setFont("Helvetica-Bold", cfg["title_size"])
        title = TITLES.get(tag, f"{w_in:g} × {h_in:g} in")
        c.drawCentredString(cx, H - mm(20), f"PRINTER MARGIN TEST  —  {title}")
        c.setFont("Helvetica", cfg["sub_size"])
        c.drawCentredString(cx, H - mm(26),
                            f"{w_mm:.1f} × {h_mm:.1f} mm  ·  full-bleed, edge to edge")

    if cfg["instr"]:
        instr_y = bar_y - mm(24)
        lines = [
            "HOW TO READ THIS PAGE:",
            "1.  Print at 100% / 'Actual size'.  Do NOT use 'Fit to page' or 'Scale to fit'.",
            "2.  Measure from the physical paper edge to the FIRST printed tick mark on each side.",
            "        That distance is your printer's non-printable margin for that side.",
            "3.  Use the red 100 mm bar: if it does not measure exactly 100 mm, the driver is",
            "        rescaling the page — fix scaling first, then re-measure the margins.",
            "4.  Corner crosshairs that are missing/clipped confirm edge clipping and skew.",
            "5.  Typical laser printers: ~4–6 mm.  Inkjets vary; 'borderless' mode reaches the edge.",
        ]
        for ln in lines:
            bold = ln.endswith(":")
            c.setFont("Helvetica-Bold" if bold else "Helvetica", 7.5)
            c.drawString(mm(14), instr_y, ln)
            instr_y -= mm(4.6)

    c.save()
    print(f"wrote {out}  ({w_mm:.1f} x {h_mm:.1f} mm, "
          f"mode={'full' if cfg['instr'] else ('medium' if cfg['frames'] else 'tiny')})")


if __name__ == "__main__":
    for tag, w, h in SIZES:
        generate(tag, w, h)