"""043 Round column: footing + starters, cage, cardboard tube, plumbed + braced, poured, cured, tube stripped, slab above (structural)."""
import math
from engine.blueprint import *

META = {
    "category": "structural",
    "title": "ROUND COLUMN",
    "subtitle": "STRUCTURAL  //  TYPICAL AU METHOD",
    "dwg": "043",
    "drawing": "ROUND CONCRETE COLUMN",
    "section_label": "ELEVATION OF THE COLUMN  (NTS)",
    "hook": ["THIS COLUMN WAS", "POURED IN A", "CARDBOARD TUBE."],
    "hook_sub": "HOW A ROUND COLUMN IS BUILT",
    "cover": ["THIS COLUMN WAS", "POURED IN A", "CARDBOARD TUBE."],
    "question": "Ever spotted a perfectly round column in a car park? Tell us below.",
    "hook_start": 1.0,                 # frame 0: the finished column, the peeled tube lying at its foot
    "hook_hot": [7],                   # hook callout: the peeled cardboard tube
    "hook_tag": "CARDBOARD TUBE",
    "xray": {"after_step": 2, "upto": 2, "hot": [2], "tag": "STEEL CAGE"},
    "focus": {3: (540, 805, 1.0), 8: (540, 805, 1.0)},   # detail A in the top band; the slab spans the drawing
    "steps": [
        ("FOOTING", "The pad footing is poured with starter bars sticking up."),
        ("CAGE", "A cage of vertical bars and spiral ties is lapped onto the starters."),
        ("TUBE ON", "A cardboard tube slides down over the cage onto a set-out ring."),
        ("PLUMB + BRACED", "The tube is set plumb and braced so it can't move."),
        ("POURED", "Concrete goes in from the top and is vibrated as it rises."),
        ("CURED", "The tube stays on while the concrete gains strength."),
        ("TUBE STRIPPED", "The tube is cut and peeled off. A smooth round column is left."),
        ("SLAB ABOVE", "The slab above is poured. The column bars lap into it."),
    ],
    "result_line": "ONE TUBE, ONE COLUMN.",
    "result": "No joints and no corners. The tube is used once, and the steel inside does the work.",
}

NARRATION = {
    "hook": "This concrete column was poured inside a cardboard tube.",
    "steps": [
        "First, the pad footing is poured, with starter bars sticking up out of it.",
        "A cage of vertical bars and spiral ties is lapped onto the starters.",
        "A cardboard tube slides down over the cage, onto a set-out ring.",
        "The tube is set plumb, and braced so it can't move during the pour.",
        "Concrete goes in from the top. It is vibrated as it rises.",
        "The tube stays on while the concrete cures and gains strength.",
        "Then the tube is cut and peeled off. A smooth, round column is left behind.",
        "Finally, the slab above is formed and poured. The column bars lap up into it.",
    ],
    "result": "No joints, and no corners. The tube is only used once. The steel inside does the real work.",
    "end": "Follow for more.",
}

CAPTION = """This column was poured in a cardboard tube 👇 How a round column is built.

Typical: round concrete columns in car parks, schools and commercial buildings are often formed with single-use cardboard tubes. The footing goes in first with starter bars left sticking up. A reinforcement cage of vertical bars and a spiral or tie set is lapped onto the starters. The tube, spiral-wound cardboard with a coated liner inside, slides down over the cage and sits on a set-out ring or template fixed at the base, so the column lands exactly on its grid line. It is set plumb and braced, then concrete is placed from the top, often by pump, and vibrated in layers so it fills the tube without voids. The tube stays on while the concrete cures, which also protects the finish. Then it is cut and peeled off, leaving a smooth, round column with no form joints. The column bars lap up into the slab or beam poured above.
Column sizes, bar sizes, cover, concrete strength and stripping times come from the engineer's design and the tube manufacturer.
Typical only. Your engineer's design governs.

#concrete #columns #formwork #structuralengineering #construction #commercialconstruction #australia #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS): elevation, ground at GL
GL = 1010                              # ground / top of footing
CX0, CX1 = 480, 600                    # column faces
TX0, TX1 = 472, 608                    # tube faces (a little outside the concrete)
CTOP = 490                             # column top = underside of the slab above
SL0, SL1 = 438, 490                    # slab above
FT0, FT1, FX0, FX1 = GL, 1128, 380, 700   # pad footing
BARS = (494, 516, 564, 586)            # vertical bars seen in elevation
BAR_TOP = 452                          # bars stick up into the slab zone
START_TOP = 890                        # starter bars from the footing
BOT = 1200
PROPS = (((TX0, 700), (250, GL)), ((TX1, 700), (830, GL)))
FOOT_PTS = concrete_points(4301, FX0 + 4, FT0 + 4, FX1 - 4, FT1 - 4, 60)
COL_PTS = concrete_points(4302, CX0 + 4, CTOP + 4, CX1 - 4, GL - 4, 110)
SLAB_PTS = concrete_points(4303, 70, SL0 + 4, 1010, SL1 - 4, 90)


def fill_poly(ctx, pts, col, alpha):
    ctx.set_source_rgba(*col, alpha); ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.fill()


def box_(ctx, x0, y0, x1, y1, col, alpha=1.0, fill=0.12, w=2.5):
    if alpha <= 0: return
    fill_poly(ctx, rect_pts(x0, y0, x1, y1)[:4], mix(BG, col, fill), 0.95 * alpha)
    polyline(ctx, rect_pts(x0, y0, x1, y1), 1, col, w, alpha=alpha)


def spiral(ctx, y0, y1, col, a, x0=BARS[0] - 4, x1=BARS[-1] + 4, pitch=34, w=2):
    """The spiral tie seen in elevation: a zigzag climbing the cage between y0 (bottom) and y1 (top)."""
    if a <= 0 or y0 <= y1: return
    pts, y, left = [], y0, True
    while y > y1:
        pts.append((x0 if left else x1, y)); y -= pitch / 2; left = not left
    pts.append((x0 if left else x1, max(y, y1)))
    polyline(ctx, pts, 1, col, w, alpha=a)


def tube_lines(ctx, x0, x1, y0, y1, col, a):
    """Spiral-wound seams on the cardboard tube (faint diagonals), clipped to the tube."""
    if a <= 0: return
    ctx.save(); ctx.new_path(); ctx.rectangle(x0, y1, x1 - x0, y0 - y1); ctx.clip()
    for k in range(int(y1) - 200, int(y0) + 60, 58):
        polyline(ctx, [(x0, k + 40), (x1, k)], 1, col, 1.5, alpha=0.45 * a)
    ctx.restore()


# ---------------------------------------------------------------- detail A: plan through the tube
def detail_a(ctx, t, tl, k):
    a = detail_open(ctx, k, (70, 416, 430, 660), src=(540, 760, 40), title="DETAIL A")
    if not a: return
    s3 = tl.s(3)
    text(ctx, "IN PLAN", 90, 446, 22, BLUE, bold=True, spacing=1)
    cx, cy = 250, 560
    kt = prog(t, s3 + 0.9, 0.6)
    ctx.set_source_rgba(*ORANGE, kt); ctx.set_line_width(8); ctx.new_path()
    ctx.arc(cx, cy, 78, 0, 2 * math.pi); ctx.stroke()                        # the tube wall
    ctx.set_source_rgba(*WHITE, 0.9); ctx.set_line_width(2); ctx.new_path()
    ctx.arc(cx, cy, 58, 0, 2 * math.pi); ctx.stroke()                        # the spiral tie
    for i in range(8):
        ang = 2 * math.pi * i / 8
        dot(ctx, cx + 50 * math.cos(ang), cy + 50 * math.sin(ang), 6, WHITE, 1)   # vertical bars
    text(ctx, "TUBE", 345, 540, 22, ORANGE, alpha=kt, bold=True)
    text(ctx, "BARS", 345, 590, 22, WHITE, bold=True)
    detail_close(ctx, a)


# ---------------------------------------------------------------- drawing
def draw_section(ctx, t, tl):
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0
    hot = prog(t, r0 + 0.3, 0.5) * gone(t, tl.end0 - 0.6, 0.5) if t >= r0 else 0.0
    k0 = prog(t, s1 - 0.3, 0.5)
    if k0 <= 0: return

    # ---- ground either side of the footing
    for x0, x1 in ((64, FX0), (FX1, 1016)):
        earth_hatch(ctx, x0, GL, x1, BOT, BLUE, 0.26 * k0)
    earth_hatch(ctx, FX0, FT1, FX1, BOT, BLUE, 0.26 * k0)
    polyline(ctx, [(64, GL), (1016, GL)], k0, mix(WHITE, BLUE, 0.4), 2)

    # ---- 1 pad footing + starter bars
    c1 = tl.col(1, t)
    kf = prog(t, s1 + 0.2, 0.9)
    if kf > 0:
        yt = FT1 - (FT1 - FT0) * kf
        fill_poly(ctx, rect_pts(FX0, yt, FX1, FT1)[:4], mix(BG, WHITE, 0.12), 0.95)
        ctx.save(); ctx.new_path(); ctx.rectangle(FX0, yt, FX1 - FX0, FT1 - yt); ctx.clip()
        draw_concrete(ctx, FOOT_PTS, BLUE, 0.6); ctx.restore()
        polyline(ctx, rect_pts(FX0, yt, FX1, FT1), 1, c1 if t < s2 else WHITE, 2.5)
    ks = prog(t, s1 + 1.1, 0.8)
    for x in BARS:
        polyline(ctx, [(x, FT1 - 20), (x, FT1 - 20 - (FT1 - 20 - START_TOP) * ks)], 1 if ks > 0 else 0,
                 c1 if t < s2 else mix(WHITE, BLUE, 0.3), 3)
        if ks > 0:
            polyline(ctx, [(x, FT1 - 20), (x + (30 if x > 540 else -30), FT1 - 20)], 1, c1 if t < s2 else
                     mix(WHITE, BLUE, 0.3), 3, alpha=ks)                       # cogs at the bottom
    label(ctx, clamp((t - s1 - 0.9) / 0.7), c1, (FX0 + 40, 1090), (150, 1185), "PAD FOOTING", a=gone(t, s2 + 0.2))
    label(ctx, clamp((t - s1 - 1.7) / 0.7), c1, (BARS[-1], 930), (930, 880), "STARTER BARS", anchor="r",
          a=gone(t, s2 + 0.2))

    # ---- 2 the cage: vertical bars lapped onto the starters, spiral tie
    c2 = tl.col(2, t)
    cc = c2 if t < s3 else mix(WHITE, BLUE, 0.3)
    kc = prog(t, s2 + 0.2, 1.0)
    if kc > 0:
        dy = -260 * (1 - kc)
        for x in BARS:
            xo = x + (6 if x > 540 else -6)                                   # lapped beside the starter
            polyline(ctx, [(xo, START_TOP + 60 + dy), (xo, BAR_TOP + dy)], 1, cc, 3, alpha=min(1, kc * 3))
        ctx.save(); ctx.translate(0, dy)
        spiral(ctx, START_TOP + 50, CTOP + 10, cc, min(1, kc * 3), x0=BARS[0] - 10, x1=BARS[-1] + 10)
        ctx.restore()
    dim_v(ctx, 650, START_TOP, START_TOP + 60, "LAP", prog(t, s2 + 1.4, 0.6) * gone(t, s3 + 0.2), c2)
    label(ctx, clamp((t - s2 - 0.9) / 0.7), c2, (BARS[0] - 6, 640), (150, 640), "VERTICAL BARS", a=gone(t, s3 + 0.2))
    label(ctx, clamp((t - s2 - 1.6) / 0.7), c2, (BARS[-1] + 10, 590), (930, 590), "SPIRAL TIE", anchor="r",
          a=gone(t, s3 + 0.2))

    # ---- 3 the cardboard tube slides down over the cage onto the set-out ring
    c3 = tl.col(3, t)
    kr = prog(t, s3 + 0.1, 0.4)
    if kr > 0 and t < s8:
        for x0, x1 in ((TX0 - 16, TX0), (TX1, TX1 + 16)):
            box_(ctx, x0, GL - 16, x1, GL, c3 if t < s4 else WHITE, kr * gone(t, s7 + 1.6, 0.5), fill=0.3, w=2)
    kt = prog(t, s3 + 0.3, 1.2)
    strip = prog(t, s7 + 0.9, 1.1)                                           # step 7: the tube peels away
    if kt > 0 and strip < 1:
        dy = -(GL - CTOP + 80) * (1 - kt)
        ta = min(1, kt * 3) * (1 - strip)
        tc = c3 if t < s4 else (ORANGE if s7 <= t else mix(WHITE, ORANGE, 0.25))
        spread = 90 * strip
        ctx.save(); ctx.new_path(); ctx.rectangle(0, 0, 2000, GL); ctx.clip()
        for x0, x1, sgn in ((TX0, CX0, -1), (CX1, TX1, 1)):
            fill_poly(ctx, rect_pts(x0 + sgn * spread, CTOP + dy, x1 + sgn * spread, GL + dy)[:4],
                      mix(BG, tc, 0.35), 0.95 * ta)
        if t < s5 + 0.2:                                                      # the tube's face, before the pour
            fill_poly(ctx, rect_pts(CX0, CTOP + dy, CX1, GL + dy)[:4], mix(BG, BLUE, 0.06),
                      0.55 * ta * gone(t, s5 + 0.2 - 0.5, 0.5))
        ctx.restore()
    detail_a(ctx, t, tl, prog(t, s3 + 0.5, 0.6) * gone(t, s4 - 0.45, 0.45))
    label(ctx, clamp((t - s3 - 1.2) / 0.7), c3, (TX1, 820), (930, 760), "CARDBOARD TUBE", anchor="r",
          a=gone(t, s4 + 0.2))
    label(ctx, clamp((t - s3 - 1.9) / 0.7), c3, (TX1 + 12, GL - 10), (930, 960), "SET-OUT RING", anchor="r",
          a=gone(t, s4 + 0.2))

    # ---- 4 plumbed and braced (props come out in step 7)
    c4 = tl.col(4, t)
    pc = c4 if t < s5 else WHITE
    ap = gone(t, s7 + 0.3, 0.5)
    for i, (a_, b_) in enumerate(PROPS):
        kp = prog(t, s4 + 0.3 + 0.5 * i, 0.6)
        if kp <= 0 or ap <= 0: continue
        e = (b_[0] + (a_[0] - b_[0]) * kp, b_[1] + (a_[1] - b_[1]) * kp)
        polyline(ctx, [b_, e], 1, pc, 5, alpha=ap)
        box_(ctx, b_[0] - 24, GL - 8, b_[0] + 24, GL, pc, ap, fill=0.4, w=2)
        if kp >= 1:
            box_(ctx, a_[0] - (14 if i == 0 else 0), 690, a_[0] + (0 if i == 0 else 14), 712, pc, ap, fill=0.4, w=2)
    kpl = prog(t, s4 + 1.4, 0.6) * gone(t, s5 + 0.2)
    if kpl > 0:
        polyline(ctx, [(TX1 + 26, 560), (TX1 + 26, 560 + (GL - 40 - 560) * kpl)], 1, c4, 2, dash=[8, 6])
        dot(ctx, TX1 + 26, 560 + (GL - 40 - 560) * kpl, 7, c4, kpl)
    label(ctx, clamp((t - s4 - 1.4) / 0.7), c4, (TX1 + 26, 600), (930, 560), "PLUMB", anchor="r", a=gone(t, s5 + 0.2))
    label(ctx, clamp((t - s4 - 2.0) / 0.7), c4, (330, 900), (150, 820), "BRACED", a=gone(t, s5 + 0.2))

    # ---- 5 poured: concrete rises in the tube from the top-down hose, poker vibrator
    c5 = tl.col(5, t)
    kcn = prog(t, s5 + 0.4, 2.2)
    if kcn > 0:
        yt = GL - (GL - CTOP) * kcn
        concol = c5 if t < s6 else mix(WHITE, ORANGE, hot)
        fill_poly(ctx, rect_pts(CX0, yt, CX1, GL)[:4], mix(BG, WHITE, 0.14), 0.95)
        ctx.save(); ctx.new_path(); ctx.rectangle(CX0, yt, CX1 - CX0, GL - yt); ctx.clip()
        draw_concrete(ctx, COL_PTS, BLUE, 0.6); ctx.restore()
        for x in BARS:                                                        # bars show through as dashed (hidden)
            xo = x + (6 if x > 540 else -6)
            polyline(ctx, [(xo, GL), (xo, max(yt, CTOP))], 1, mix(WHITE, BLUE, 0.4), 1.5, alpha=0.5, dash=[8, 8])
        if t >= s7 + 1.0:                                                     # stripped: the column's own outline
            polyline(ctx, [(CX0, CTOP), (CX0, GL)], 1, concol, 3, alpha=prog(t, s7 + 1.0, 0.6))
            polyline(ctx, [(CX1, CTOP), (CX1, GL)], 1, concol, 3, alpha=prog(t, s7 + 1.0, 0.6))
            for x, a_ in ((CX0 + 16, 0.35), (CX0 + 34, 0.2), (CX1 - 22, 0.3)):  # round shading
                polyline(ctx, [(x, CTOP + 6), (x, GL - 6)], 1, WHITE, 1.5, alpha=a_ * prog(t, s7 + 1.0, 0.6))
        if t < s6:
            polyline(ctx, [(CX0, yt), (CX1, yt)], 1, c5, 2.5)
    if kt > 0 and strip < 1:                                                  # tube face over the concrete
        dy = -(GL - CTOP + 80) * (1 - kt)
        ta = min(1, kt * 3) * (1 - strip)
        tc = c3 if t < s4 else (ORANGE if s7 <= t else mix(WHITE, ORANGE, 0.45))
        spread = 90 * strip
        ctx.save(); ctx.new_path(); ctx.rectangle(0, 0, 2000, GL); ctx.clip()
        tube_lines(ctx, TX0 - spread, TX1 + spread, GL + dy, CTOP + dy, tc, ta)
        for x in (TX0 - spread, TX1 + spread):
            polyline(ctx, [(x, CTOP + dy), (x, GL + dy)], 1, tc, 3, alpha=ta)
        polyline(ctx, [(TX0 - spread, CTOP + dy), (TX1 + spread, CTOP + dy)], 1, tc, 2, alpha=ta * (1 - strip))
        ctx.restore()
    ah = prog(t, s5 + 0.1, 0.4) * gone(t, s6 - 0.2, 0.4)
    if ah > 0:                                                                # pump hose from above, poker in the pour
        polyline(ctx, [(1000, 460), (680, 460), (580, 470), (570, CTOP + 10)], 1, c5, 9, alpha=ah)
        yt = GL - (GL - CTOP) * kcn
        polyline(ctx, [(760, 444), (520, 450), (520, min(GL - 30, yt + 90))], 1, mix(c5, WHITE, 0.4), 3, alpha=ah)
        jig = 3 * math.sin(t * 45)
        dot(ctx, 520 + jig, min(GL - 30, yt + 90), 7, c5, ah)
    label(ctx, clamp((t - s5 - 0.6) / 0.7), c5, (880, 460), (930, 640), "CONCRETE IN", anchor="r",
          a=gone(t, s6 + 0.2))
    label(ctx, clamp((t - s5 - 1.6) / 0.7), c5, (522, 900), (150, 820), "VIBRATED", a=gone(t, s6 + 0.2))

    # ---- 6 cured: the tube stays on
    c6 = tl.col(6, t)
    kst = prog(t, s6 + 0.4, 0.4)
    if kst > 0 and t < s7:
        stamp(ctx, "CURING", 290, 560, kst, ORANGE, fade=prog(t, s7 - 0.5, 0.5))
    label(ctx, clamp((t - s6 - 1.2) / 0.7), c6, (TX0, 800), (150, 760), "TUBE STAYS ON", a=gone(t, s7 + 0.2))

    # ---- 7 stripped: a cut line up the tube, the tube peels off and lands as a curl on the ground
    c7 = tl.col(7, t)
    kcut = prog(t, s7 + 0.2, 0.7)
    if kcut > 0 and strip < 1:
        polyline(ctx, [(TX1, GL), (TX1, GL - (GL - CTOP) * kcut)], 1, c7, 4, alpha=1 - strip, dash=[10, 6])
    kcurl = prog(t, s7 + 1.4, 0.7)
    if kcurl > 0:                                                             # the peeled tube on the ground
        cc7 = c7 if t < s8 else mix(WHITE, ORANGE, 0.35 + 0.65 * hot)
        cx, cy = 790, GL - 42
        ctx.save(); ctx.translate(cx, cy - 30 * (1 - kcurl))
        ctx.set_source_rgba(*mix(BG, cc7, 0.3), 0.95 * kcurl); ctx.set_line_width(14); ctx.new_path()
        ctx.arc(0, 0, 34, math.pi * 0.15, math.pi * 1.9); ctx.stroke()
        ctx.set_source_rgba(*cc7, kcurl); ctx.set_line_width(3); ctx.new_path()
        ctx.arc(0, 0, 41, math.pi * 0.15, math.pi * 1.9); ctx.stroke()
        ctx.new_path(); ctx.arc(0, 0, 27, math.pi * 0.15, math.pi * 1.9); ctx.stroke()
        ctx.restore()
        polyline(ctx, [(838, GL - 4), (930, GL - 4)], 1, cc7, 3, alpha=kcurl)
    label(ctx, clamp((t - s7 - 1.6) / 0.7), c7, (800, GL - 80), (930, 840), "PEELED OFF", anchor="r",
          a=gone(t, s8 + 0.2))
    label(ctx, clamp((t - s7 - 2.2) / 0.7), c7, (CX0, 700), (150, 700), "SMOOTH FINISH", a=gone(t, s8 + 0.2))

    # ---- 8 the slab above drops in on its formwork; the column bars lap into it
    c8 = tl.col(8, t)
    ks8 = prog(t, s8 + 0.2, 0.9)
    if ks8 > 0:
        dy = -60 * (1 - ks8)
        sc = c8 if t < r0 else WHITE
        fill_poly(ctx, rect_pts(70, SL0 + dy, 1010, SL1 + dy)[:4], mix(BG, WHITE, 0.12), 0.95 * ks8)
        ctx.save(); ctx.translate(0, dy); draw_concrete(ctx, SLAB_PTS, BLUE, 0.6 * ks8); ctx.restore()
        polyline(ctx, rect_pts(70, SL0 + dy, 1010, SL1 + dy), 1, sc, 2.5, alpha=ks8)
        for x in BARS:
            xo = x + (6 if x > 540 else -6)
            polyline(ctx, [(xo, SL1 + dy), (xo, BAR_TOP + dy)], 1, mix(WHITE, BLUE, 0.4), 1.5, alpha=0.6 * ks8,
                     dash=[6, 6])
    label(ctx, clamp((t - s8 - 0.9) / 0.7), c8, (250, SL1 - 6), (150, 600), "SLAB ABOVE", a=gone(t, r0 + 0.1))
    label(ctx, clamp((t - s8 - 1.6) / 0.7), c8, (BARS[-1] + 6, SL1 - 20), (930, 620), "BARS LAP IN", anchor="r",
          a=gone(t, r0 + 0.1))

    # ---- result
    if t >= r0:
        pt = prog(t, r0 + 0.6, 0.5)
        if pt > 0:
            ctx.set_source_rgba(*BG, 0.9 * pt); ctx.rectangle(290, 560, 500, 54); ctx.fill()
            text(ctx, "ONE TUBE, ONE COLUMN.", 540, 600, 38, ORANGE, alpha=pt, bold=True, anchor="c")


# ---------------------------------------------------------------- 3D model (mm)
def _wedges(cx, cz, r, y0, y1, order, kind, sides=16, ri=0.0, a0=0.0, a1=2 * math.pi):
    """A round prism (or a ring if ri > 0, or part of one between angles a0..a1) about a vertical axis, as wedges."""
    from engine.three_d import Part
    out = []
    for k in range(sides):
        b0 = a0 + (a1 - a0) * k / sides
        b1 = a0 + (a1 - a0) * (k + 1) / sides
        p = lambda a, rr, y: (cx + rr * math.cos(a), y, cz + rr * math.sin(a))
        v = [p(b0, ri, y0), p(b0, r, y0), p(b1, r, y0), p(b1, ri, y0),
             p(b0, ri, y1), p(b0, r, y1), p(b1, r, y1), p(b1, ri, y1)]
        out.append(Part(v, order, kind))
    return out


def _half_tube_x(x0, x1, cy, cz, r, t, order, kind, sides=8):
    """A half tube lying along x (open side up): the peeled cardboard form on the ground."""
    from engine.three_d import Part
    out = []
    for k in range(sides):
        b0 = math.pi + math.pi * k / sides
        b1 = math.pi + math.pi * (k + 1) / sides
        p = lambda x, a, rr: (x, cy + rr * math.sin(a), cz + rr * math.cos(a))
        v = [p(x0, b0, r - t), p(x1, b0, r - t), p(x1, b0, r), p(x0, b0, r),
             p(x0, b1, r - t), p(x1, b1, r - t), p(x1, b1, r), p(x0, b1, r)]
        out.append(Part(v, order, kind))
    return out


def model3d():
    """A footing, the round column with its cage inside, the slab panel it holds up, and the peeled tube on the
    ground beside it. The tube halves are what the hook points at."""
    from engine.three_d import box, member3d
    P = []
    R, H = 340, 2800                       # column radius, height
    g_ = box(-2200, 2200, -500, 0, -2200, 2200, 0, "ground"); g_.base = True; P.append(g_)
    # 1 pad footing, top flush with the ground, starters
    P.append(box(-650, 650, -450, 0, -650, 650, 1, "concrete"))
    # 2 the cage: 8 bars + spiral hoops
    for i in range(8):
        a = 2 * math.pi * i / 8
        x, z = 260 * math.cos(a), 260 * math.sin(a)
        P.append(member3d((x, -350, z), (x, H + 120, z), 28, 28, 2, "steel"))
    for y in range(150, H, 300):
        for i in range(8):
            a0, a1 = 2 * math.pi * i / 8, 2 * math.pi * (i + 1) / 8
            P.append(member3d((272 * math.cos(a0), y, 272 * math.sin(a0)), (272 * math.cos(a1), y + 37,
                                                                           272 * math.sin(a1)), 16, 16, 2, "steel"))
    # 3 set-out ring
    P += _wedges(0, 0, R + 90, 0, 40, 3, "timber", sides=12, ri=R + 20)
    # 5 the concrete column
    P += _wedges(0, 0, R, 0, H, 5, "concrete", sides=12)
    # 7 the peeled tube: two halves lying on the ground in front
    P += _half_tube_x(-1700, -1700 + 2500, R + 25, 1100, R + 20, 40, 7, "board")
    P += _half_tube_x(-1300, -1300 + 2400, R + 25, 1850, R + 20, 40, 7, "board")
    # 8 slab panel above
    P.append(box(-1400, 1400, H, H + 220, -1400, 1400, 8, "concrete"))
    cfg = {"target": (0, 1300, 300), "yaw": -35, "pitch": 18, "dist": 16000, "scale": 2.6,
           "cy_hook": 1090, "cy_result": 830, "cy_cover": 985, "cover_scale": 0.85}
    return P, cfg
