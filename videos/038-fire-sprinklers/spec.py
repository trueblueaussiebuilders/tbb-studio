"""038 Fire sprinklers: hangers, pipework, pressure test, drops, ceiling, heads, and why only the hot head opens (commercial)."""
import math
from engine.blueprint import *

META = {
    "category": "commercial",
    "title": "FIRE SPRINKLERS",
    "subtitle": "COMMERCIAL  //  TYPICAL AU METHOD",
    "dwg": "038",
    "drawing": "FIRE SPRINKLER SYSTEM",
    "section_label": "SECTION THROUGH CEILING  (NTS)",
    "hook": ["THEY DON'T ALL", "GO OFF", "AT ONCE."],
    "hook_sub": "HOW FIRE SPRINKLERS GO IN",
    "cover": ["THEY DON'T ALL", "GO OFF", "AT ONCE."],
    "question": "Did you think they all go off at once? Tell us below.",
    "hook_start": 1.0,                 # frame 0: the finished ceiling (the claim is about the heads, the last thing in)
    "hook_hot": [7],                   # hook callout: the sprinkler heads
    "hook_tag": "SPRINKLER HEADS",     # hook tag: names the callout parts on the model
    "xray": {"after_step": 4, "upto": 4, "hot": [3, 4], "tag": "PIPES + DROPS"},   # pipes full and drops in; ceiling and heads still to come
    "focus": {7: (540, 805, 1.0), 8: (540, 805, 1.0)},   # detail A spans the ceiling space; step 8 labels span the room
    "steps": [
        ("HANGERS", "Anchors go into the slab above. Threaded rods drop down for the pipes."),
        ("PIPEWORK", "Steel pipes hang from the rods. A main feeds smaller branch lines."),
        ("PRESSURE TEST", "The pipes are filled with water and tested. They stay full."),
        ("DROPS", "Short drops run down from the branch lines to the ceiling line."),
        ("CEILING", "The ceiling grid and tiles go in around the drops."),
        ("HEADS ON", "A sprinkler head screws onto each drop, with a cover plate."),
        ("GLASS BULB", "Each head is held shut by a small glass bulb full of liquid."),
        ("ONE HEAD OPENS", "Heat bursts the bulb over the fire. Only that head sprays."),
    ],
    "result_line": "ONLY THE HOT ONE OPENS.",   # carried onto the 3D shot in the result panel
    "result": "Every head has its own trigger. Only the heads near the fire open.",
}

NARRATION = {
    "hook": "These sprinklers don't all go off at once. Only the hot ones open.",
    "steps": [
        "First, anchors go into the slab above. Threaded rods drop down to carry the pipes.",
        "Steel pipes hang from the rods. A main pipe feeds smaller branch lines.",
        "The pipes are filled with water and pressure tested. They stay full of water from then on.",
        "Short drops run down from the branch lines to the ceiling line.",
        "The ceiling grid and tiles go in around the drops.",
        "A sprinkler head screws onto each drop, with a cover plate to finish.",
        "Each head is held shut by a small glass bulb, filled with liquid.",
        "In a fire, the heat makes the liquid expand. The bulb over the fire bursts, and only that head sprays water.",
    ],
    "result": "Every head has its own trigger. Only the heads near the fire open. The rest stay shut.",
    "end": "Follow for more.",
}

CAPTION = """These sprinklers don't all go off at once 👇 How fire sprinklers go in.

Typical: most Australian commercial buildings with sprinklers use a wet pipe system, so the pipes are full of water all the time. Hangers are fixed to the structure above, usually anchors with threaded rods, and the steel mains and branch lines are hung from them. The pipework is filled and hydrostatically pressure tested before the ceiling closes in. Drops (or arm-overs) run from the branch lines down to the ceiling line, the ceiling grid and tiles go in around them, and the heads are fitted with a cover plate (escutcheon) under the ceiling. Each head is held shut by a glass bulb filled with liquid (or a fusible link). Heat from a fire makes the liquid expand until the bulb shatters, the cap drops out, and water hits the deflector, which spreads it over the area below. Each head reacts to the heat at its own position, so only the heads near the fire open. The bulb colour shows its temperature rating; a standard red bulb is commonly rated around 68°C. Movie scenes where every sprinkler in a building goes off at once are not how a typical wet pipe system works.
Design, head type and spacing, pipe sizes and water supply come from the fire engineer's and hydraulic design (in Australia, AS 2118 covers automatic fire sprinkler systems), installed and certified by a licensed fire contractor.
Typical only. Your engineer's design governs.

#firesprinklers #fireprotection #fitout #commercialconstruction #construction #australia #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS): section along one branch line
SL0, SL1 = 420, 470                   # slab above (top, soffit)
XL, XR = 60, 1010                     # drawing cut left / right
WX0, WX1 = 64, 96                     # wall on the left
FLOOR = 1190
MAIN = (150, 590, 32)                 # main pipe, seen end-on (x, y, r)
BY0, BY1 = 598, 624                   # branch line (top, bottom), running right from the main
RX = [260, 450, 700, 940]             # hanger rods
HX = [340, 580, 820]                  # drops and heads
FIRE_X = HX[2]
CY = 900                              # ceiling line (underside of the tiles)
TT = 886                              # tile top
GX = [WX1, 220, 460, 700, 940]        # grid tees (the first is the wall angle)
DW = 6                                # drop half width

SLAB_PTS = concrete_points(3801, 64, SL0 + 4, XR - 4, SL1 - 4, 150)


def fill_poly(ctx, pts, col, alpha):
    ctx.set_source_rgba(*col, alpha); ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.fill()


def box_(ctx, x0, y0, x1, y1, col, alpha=1.0, fill=0.12, w=2.5):
    if alpha <= 0: return
    fill_poly(ctx, rect_pts(x0, y0, x1, y1)[:4], mix(BG, col, fill), 0.95 * alpha)
    polyline(ctx, rect_pts(x0, y0, x1, y1), 1, col, w, alpha=alpha)


def arrow(ctx, pts, p, col, width=3, alpha=1.0, head=12):
    if p <= 0: return
    polyline(ctx, pts, p, col, width, alpha=alpha)
    segs = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    target, acc = sum(segs) * p, 0
    for i, L in enumerate(segs):
        if acc + L >= target or i == len(segs) - 1:
            k = clamp((target - acc) / L) if L else 1
            x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k; y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k
            a = math.atan2(pts[i + 1][1] - pts[i][1], pts[i + 1][0] - pts[i][0])
            fill_poly(ctx, [(x, y), (x - head * math.cos(a - 0.45), y - head * math.sin(a - 0.45)),
                            (x - head * math.cos(a + 0.45), y - head * math.sin(a + 0.45))], col, alpha)
            return
        acc += L


def zigzag_v(x, y0, y1):
    m = (y0 + y1) / 2
    return [(x, y0 - 10), (x, m - 10), (x + 10, m - 3), (x - 10, m + 3), (x, m + 10), (x, y1 + 10)]


def head(ctx, x, col, a, bulb=1.0, burst=0.0, turn=None):
    """Pendent sprinkler head under the ceiling at x (exaggerated): body, two frame arms, deflector, glass bulb.
    bulb: 0..1 how much liquid colour shows; burst: 0..1 the bulb shatters and the cap drops away."""
    if a <= 0: return
    y = CY
    fill_poly(ctx, [(x - 11, y), (x + 11, y), (x + 8, y + 18), (x - 8, y + 18)], mix(BG, col, 0.3), a)
    polyline(ctx, [(x - 11, y), (x + 11, y), (x + 8, y + 18), (x - 8, y + 18), (x - 11, y)], 1, col, 2.5, alpha=a)
    for s in (-1, 1):                                                  # frame arms
        polyline(ctx, [(x + s * 8, y + 16), (x + s * 15, y + 34), (x + s * 4, y + 58)], 1, col, 2.5, alpha=a)
    polyline(ctx, [(x - 26, y + 62), (x + 26, y + 62)], 1, col, 4, alpha=a)    # deflector
    polyline(ctx, [(x, y + 56), (x, y + 62)], 1, col, 3, alpha=a)
    if burst <= 0:
        fill_poly(ctx, rect_pts(x - 6, y + 18, x + 6, y + 23)[:4], col, a)       # cap
        bc = mix(col, ORANGE, bulb)
        fill_poly(ctx, [(x - 5, y + 24), (x + 5, y + 24), (x + 5, y + 52), (x - 5, y + 52)], mix(BG, bc, 0.75), a)
        polyline(ctx, rect_pts(x - 5, y + 24, x + 5, y + 52), 1, bc, 1.5, alpha=a)
    else:
        ka = 1 - burst
        for i, (dx, dy) in enumerate(((-1, -0.4), (1, -0.2), (-0.8, 0.6), (0.9, 0.7), (0.1, 1))):  # glass fragments
            px, py = x + dx * 40 * burst, y + 38 + dy * 40 * burst + 30 * burst * burst
            fill_poly(ctx, [(px - 3, py - 3), (px + 4, py - 1), (px, py + 4)], ORANGE, ka * a)
        cy_ = y + 20 + 160 * burst * burst                              # the cap drops away
        fill_poly(ctx, rect_pts(x - 6, cy_, x + 6, cy_ + 5)[:4], ORANGE, ka * a)
    if turn is not None:                                               # screwing on: a turning arrow
        ctx.set_source_rgba(*ORANGE, a); ctx.set_line_width(3); ctx.new_path()
        ctx.save(); ctx.translate(x, y + 30); ctx.scale(1, 0.3)
        ctx.arc(0, 0, 40, turn * 2 * math.pi, turn * 2 * math.pi + 4.0); ctx.restore(); ctx.stroke()


def gauge(ctx, x, y, k, a):
    """Pressure gauge: the needle sweeps up to the test pressure and holds."""
    if a <= 0: return
    ctx.set_source_rgba(*BG, 0.92 * a); ctx.new_path(); ctx.arc(x, y, 50, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*WHITE, a); ctx.set_line_width(2.5); ctx.new_path(); ctx.arc(x, y, 50, 0, 2 * math.pi); ctx.stroke()
    ctx.set_source_rgba(*ORANGE, a); ctx.set_line_width(6); ctx.new_path()
    ctx.arc(x, y, 40, math.radians(-30) - 0.45, math.radians(-30) + 0.45); ctx.stroke()       # the test band
    ang = math.radians(150 + 210 * k)
    polyline(ctx, [(x, y), (x + 36 * math.cos(ang), y + 36 * math.sin(ang))], 1, mix(WHITE, ORANGE, k), 4, alpha=a)
    dot(ctx, x, y, 6, WHITE, a)


def flames(ctx, x, y, t, k):
    """A small bin fire at x on the floor: flickering flame tongues, height scaled by k."""
    if k <= 0: return
    box_(ctx, x - 34, y - 62, x + 34, y, WHITE, min(1, k * 3), fill=0.1)
    for i, (dx, h) in enumerate(((-18, 70), (0, 105), (18, 80))):
        hh = h * k * (0.85 + 0.15 * math.sin(t * 13 + i * 2.1))
        bx = x + dx
        fill_poly(ctx, [(bx - 15, y - 62), (bx + 15, y - 62), (bx + 4 + 5 * math.sin(t * 9 + i), y - 62 - hh)],
                  ORANGE, 0.85)
        fill_poly(ctx, [(bx - 7, y - 62), (bx + 7, y - 62), (bx + 2, y - 62 - hh * 0.5)], mix(ORANGE, WHITE, 0.5), 0.9)


# ---------------------------------------------------------------- detail A: the head close up (ceiling space)
def detail_a(ctx, t, tl, k):
    a = detail_open(ctx, k, (76, 416, 610, 800), src=(HX[2], CY + 54, 36), title="DETAIL A")
    if not a: return
    ctx.translate(-394, 0)                                             # contents drawn as for a box at x 470-1004
    s7 = tl.s(7)
    text(ctx, "INSIDE THE HEAD", 490, 446, 22, BLUE, bold=True, spacing=1)
    cx = 650
    # drop stub and threaded body
    polyline(ctx, [(cx - 22, 456), (cx - 22, 500)], 1, WHITE, 3); polyline(ctx, [(cx + 22, 456), (cx + 22, 500)], 1, WHITE, 3)
    fill_poly(ctx, [(cx - 40, 500), (cx + 40, 500), (cx + 30, 548), (cx - 30, 548)], mix(BG, WHITE, 0.2), 1)
    polyline(ctx, [(cx - 40, 500), (cx + 40, 500), (cx + 30, 548), (cx - 30, 548), (cx - 40, 500)], 1, WHITE, 3)
    for y in range(506, 546, 9):
        polyline(ctx, [(cx - 34, y), (cx + 34, y + 4)], 1, WHITE, 1.5, alpha=0.5)
    # frame arms down to the deflector
    for s in (-1, 1):
        polyline(ctx, [(cx + s * 30, 544), (cx + s * 66, 620), (cx + s * 18, 724)], 1, WHITE, 4)
    polyline(ctx, [(cx - 110, 736), (cx + 110, 736)], 1, WHITE, 6)
    for i in range(-4, 5):                                             # deflector tines
        polyline(ctx, [(cx + i * 24, 736), (cx + i * 24, 746)], 1, WHITE, 3, alpha=0.8)
    fill_poly(ctx, rect_pts(cx - 10, 716, cx + 10, 736)[:4], WHITE, 1)  # compression screw
    # cap over the orifice
    kc = prog(t, s7 + 0.4, 0.5)
    fill_poly(ctx, rect_pts(cx - 22, 548, cx + 22, 560)[:4], mix(WHITE, ORANGE, kc), 1)
    # the glass bulb, filled with liquid; the liquid pulses
    kb = prog(t, s7 + 0.9, 0.6)
    pulse = 0.5 + 0.5 * math.sin((t - s7) * 5)
    bc = mix(WHITE, ORANGE, kb)
    ctx.set_source_rgba(*mix(BG, bc, 0.55 + 0.2 * pulse * kb), 1); ctx.new_path()
    ctx.arc(cx, 584, 16, math.pi, 2 * math.pi); ctx.line_to(cx + 16, 690); ctx.arc(cx, 690, 16, 0, math.pi)
    ctx.close_path(); ctx.fill_preserve(); ctx.set_source_rgba(*bc, 1); ctx.set_line_width(3); ctx.stroke()
    dot(ctx, cx, 586, 6, mix(BG, WHITE, 0.8), 1)                        # the air bubble
    # labels (right side, short leaders)
    for txt, y, ty, t0 in (("CAP", 554, 560, 0.4), ("GLASS BULB", 636, 640, 0.9), ("DEFLECTOR", 736, 724, 1.6)):
        kl = prog(t, s7 + t0, 0.4)
        if kl <= 0: continue
        col = ORANGE if txt != "DEFLECTOR" else WHITE
        polyline(ctx, [(cx + (26 if txt == "CAP" else 20 if txt == "GLASS BULB" else 112), y), (790, ty)], kl, col, 2)
        text(ctx, txt, 800, ty + 8, 24, col, alpha=kl, bold=True)
    text(ctx, "HOLDS THE CAP SHUT", cx, 784, 22, ORANGE, alpha=prog(t, s7 + 2.0, 0.4), bold=True, anchor="c")
    detail_close(ctx, a)


# ---------------------------------------------------------------- drawing
def draw_section(ctx, t, tl):
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0
    hot = prog(t, r0 + 0.3, 0.5) * gone(t, tl.end0 - 0.6, 0.5) if t >= r0 else 0.0

    # ---- existing: slab above, wall, floor (white from the start)
    k0 = prog(t, s1 - 0.4, 0.6)
    if k0 <= 0: return
    fill_poly(ctx, rect_pts(XL, SL0, XR, SL1)[:4], BG, k0)
    polyline(ctx, [(XR, SL0), (XL, SL0), (XL, SL1), (XR, SL1)], 1, WHITE, 3, alpha=k0)
    draw_concrete(ctx, SLAB_PTS, WHITE, 0.45 * k0)
    polyline(ctx, zigzag_v(XR, SL0, SL1), 1, WHITE, 2, alpha=0.8 * k0)
    fill_poly(ctx, rect_pts(WX0, SL1, WX1, FLOOR)[:4], mix(BG, WHITE, 0.05), k0)
    polyline(ctx, rect_pts(WX0, SL1, WX1, FLOOR), 1, WHITE, 2.5, alpha=k0)
    polyline(ctx, [(WX1, FLOOR), (XR, FLOOR)], 1, WHITE, 3, alpha=k0)
    for x in range(WX1 + 10, XR, 30):
        polyline(ctx, [(x, FLOOR + 2), (x - 14, FLOOR + 16)], 1, WHITE, 1.5, alpha=0.4 * k0)
    label(ctx, clamp((t - s1) / 0.7), WHITE, (900, SL1 - 16), (880, 540), "SLAB ABOVE", anchor="r",
          a=gone(t, s1 + 1.6))

    # ---- 1 anchors drilled into the slab, threaded rods drop down
    c1 = tl.col(1, t)
    for j, x in enumerate(RX):
        ka = prog(t, s1 + 0.5 + 0.25 * j, 0.3)
        if ka <= 0: continue
        ca = c1 if t < r0 else WHITE
        fill_poly(ctx, rect_pts(x - 7, SL1 - 26, x + 7, SL1 + 4)[:4], ca, ka)          # anchor in the slab
        kr = prog(t, s1 + 0.9 + 0.25 * j, 0.6)
        y_end = SL1 + 4 + ((BY0 - 4 if j else MAIN[1] - MAIN[2] - 4) - SL1 - 4) * kr
        polyline(ctx, [(x, SL1 + 4), (x, y_end)], 1, ca, 3)
        for y in range(SL1 + 12, int(y_end) - 4, 10):                                  # thread marks
            polyline(ctx, [(x - 4, y), (x + 4, y + 3)], 1, ca, 1.2, alpha=0.6)
        kd = prog(t, s1 + 0.5 + 0.25 * j, 0.15) * gone(t, s1 + 0.75 + 0.25 * j, 0.2)
        if kd > 0:                                                                     # drill dust
            for m in range(5):
                an = math.pi * (0.15 + 0.7 * m / 4)
                polyline(ctx, [(x + 10 * math.cos(an), SL1 + 6 + 10 * math.sin(an)),
                               (x + 24 * math.cos(an), SL1 + 6 + 24 * math.sin(an))], 1, ORANGE, 2, alpha=kd)
    label(ctx, clamp((t - s1 - 1.0) / 0.7), c1, (RX[1] + 7, SL1 - 10), (520, 700), "ANCHOR", a=gone(t, s2 + 0.2))
    label(ctx, clamp((t - s1 - 1.8) / 0.7), c1, (RX[2], 560), (740, 780), "THREADED ROD", a=gone(t, s2 + 0.2))

    # ---- 2 the main (end-on) and the branch line running right from it, hung on the rods
    c2 = tl.col(2, t)
    water = prog(t, s3 + 0.2, 1.6)                                     # 3: water fills the main, then the branch
    km = prog(t, s2 + 0.1, 0.5)
    if km > 0:
        x, y, r = MAIN
        cm = c2 if t < s3 else WHITE
        dy = -40 * (1 - km)
        ctx.set_source_rgba(*mix(BG, BLUE, 0.45 * clamp(water * 3)), km); ctx.new_path(); ctx.arc(x, y + dy, r, 0, 2 * math.pi)
        ctx.fill_preserve(); ctx.set_source_rgba(*cm, km); ctx.set_line_width(3); ctx.stroke()
        ctx.new_path(); ctx.arc(x, y + dy, r - 7, 0, 2 * math.pi); ctx.set_line_width(1.5); ctx.stroke()
        ctx.new_path(); ctx.arc(x, y + dy, r + 8, 0.15 * math.pi, 0.85 * math.pi); ctx.set_line_width(2.5); ctx.stroke()
    kb = prog(t, s2 + 0.7, 1.3)
    if kb > 0:
        cb = c2 if t < s3 else WHITE
        xe = MAIN[0] + MAIN[2] + (XR - MAIN[0] - MAIN[2]) * kb
        x0 = MAIN[0] + MAIN[2]
        kw = clamp(water * 1.4 - 0.3)
        if kw > 0:                                                     # water running along the branch
            fill_poly(ctx, rect_pts(x0, BY0 + 3, x0 + (xe - x0) * kw, BY1 - 3)[:4], BLUE, 0.45)
        polyline(ctx, [(x0, BY0), (xe, BY0)], 1, cb, 3)
        polyline(ctx, [(x0, BY1), (xe, BY1)], 1, cb, 3)
        for x in RX[1:]:                                               # rod rings under the branch
            if x < xe:
                ctx.set_source_rgba(*cb, 1); ctx.set_line_width(2.5); ctx.new_path()
                ctx.arc(x, (BY0 + BY1) / 2, 19, 0.1 * math.pi, 0.9 * math.pi); ctx.stroke()
        if kb >= 1:
            polyline(ctx, zigzag_v(XR, BY0, BY1), 1, cb, 2, alpha=0.8)
    label(ctx, clamp((t - s2 - 0.6) / 0.7), c2, (MAIN[0], MAIN[1] + MAIN[2] + 8), (170, 760), "MAIN",
          a=gone(t, s3 + 0.2))
    label(ctx, clamp((t - s2 - 1.6) / 0.7), c2, (620, BY1), (640, 780), "BRANCH LINE", a=gone(t, s3 + 0.2))

    # ---- 3 filled with water and pressure tested: the gauge needle rises and holds
    c3 = tl.col(3, t)
    kg = prog(t, s3 + 0.2, 0.4) * gone(t, s4 + 0.1, 0.4)
    gauge(ctx, 300, 790, prog(t, s3 + 1.4, 1.0), kg)
    if kg > 0:
        polyline(ctx, [(300, 740), (300, BY1)], 1, WHITE, 3, alpha=kg)
        text(ctx, "TEST", 300, 874, 24, WHITE, alpha=kg, bold=True, anchor="c")
    label(ctx, clamp((t - s3 - 0.8) / 0.7), c3, (880, (BY0 + BY1) / 2), (980, 720), "FULL OF WATER", anchor="r",
          a=gone(t, s4 + 0.2))
    kst = prog(t, s3 + 2.6, 0.4)
    if kst > 0 and t < s4 + 0.4:
        stamp(ctx, "NO LEAKS", 600, 800, kst, ORANGE, fade=prog(t, s4, 0.4))

    # ---- 4 drops from the branch down to the ceiling line
    c4 = tl.col(4, t)
    kcl = prog(t, s4 + 0.1, 0.6) * gone(t, s5 + 0.6, 0.4)
    if kcl > 0:
        polyline(ctx, [(WX1, CY), (XR, CY)], kcl, ORANGE, 2, alpha=0.8, dash=[10, 7])
    for j, x in enumerate(HX):
        kd = prog(t, s4 + 0.4 + 0.3 * j, 0.6)
        if kd <= 0: continue
        cd = (c4 if t < s5 else WHITE) if t < r0 else mix(WHITE, ORANGE, hot if j == 2 else 0)
        ye = BY1 + (CY - BY1) * kd
        if t > s4 + 1.4:
            fill_poly(ctx, rect_pts(x - DW + 2, BY1, x + DW - 2, ye)[:4], BLUE, 0.4)
        fill_poly(ctx, rect_pts(x - 10, BY1, x + 10, BY1 + 10)[:4], cd, 1)            # tee fitting
        polyline(ctx, [(x - DW, BY1 + 10), (x - DW, ye)], 1, cd, 2.5)
        polyline(ctx, [(x + DW, BY1 + 10), (x + DW, ye)], 1, cd, 2.5)
    label(ctx, clamp((t - s4 - 0.9) / 0.7), c4, (HX[1] + DW, 760), (640, 780), "DROP", a=gone(t, s5 + 0.2))
    label(ctx, clamp((t - s4 - 1.6) / 0.7), c4, (200, CY), (180, 1010), "CEILING LINE", a=gone(t, s5 + 0.2))

    # ---- 5 ceiling grid (tees) and tiles go in around the drops
    c5 = tl.col(5, t)
    for j, x in enumerate(GX):
        kt = prog(t, s5 + 0.2 + 0.15 * j, 0.4)
        if kt <= 0: continue
        cg = c5 if t < s6 else WHITE
        if j == 0:
            fill_poly(ctx, [(x, CY - 26), (x + 4, CY - 26), (x + 4, CY - 4), (x + 24, CY - 4), (x + 24, CY), (x, CY)], cg, kt)
        else:
            polyline(ctx, [(x, CY - 30), (x, CY - 2)], 1, cg, 3, alpha=kt)
            fill_poly(ctx, rect_pts(x - 12, CY - 4, x + 12, CY)[:4], cg, kt)
    bays = [(GX[i] + (24 if i == 0 else 12), GX[i + 1] - 12) for i in range(len(GX) - 1)] + [(GX[-1] + 12, XR)]
    for n, (x0, x1) in enumerate(bays):
        kt = prog(t, s5 + 1.0 + 0.25 * n, 0.4)
        if kt <= 0: continue
        cg = c5 if t < s6 else WHITE
        dy = -40 * (1 - kt)
        holes = [x for x in HX if x0 < x < x1]
        segs, xa = [], x0
        for hx in holes:
            segs.append((xa, hx - DW - 3)); xa = hx + DW + 3
        segs.append((xa, x1))
        for a_, b_ in segs:
            fill_poly(ctx, rect_pts(a_, TT + dy, b_, CY - 2 + dy)[:4], mix(BG, cg, 0.14), kt)
            polyline(ctx, rect_pts(a_, TT + dy, b_, CY - 2 + dy), 1, cg, 2.5, alpha=kt)
    label(ctx, clamp((t - s5 - 0.6) / 0.7), c5, (GX[2], CY - 30), (420, 800), "GRID", anchor="r", a=gone(t, s6 + 0.2))
    label(ctx, clamp((t - s5 - 1.6) / 0.7), c5, (520, CY), (480, 1010), "TILES", a=gone(t, s6 + 0.2))

    # ---- 6 heads screw onto the drops, cover plates under the tiles
    c6 = tl.col(6, t)
    burst = prog(t, s8 + 2.0, 0.7)
    for j, x in enumerate(HX):
        kh = prog(t, s6 + 0.2 + 0.4 * j, 0.4)
        if kh <= 0: continue
        turning = s6 + 0.2 + 0.4 * j < t < s6 + 1.2 + 0.4 * j
        ch = (c6 if t < s7 else WHITE) if t < r0 else mix(WHITE, ORANGE, hot if j == 2 else 0)
        kp = prog(t, s6 + 1.0 + 0.4 * j, 0.3)
        if kp > 0:                                                     # cover plate (escutcheon)
            fill_poly(ctx, rect_pts(x - 26, CY, x + 26, CY + 5)[:4], ch, kp)
        heat = prog(t, s8 + 0.6, 1.4) if j == 2 else 0.0
        bulbk = prog(t, s7 + 0.9, 0.6)
        head(ctx, x, ch, kh, bulb=max(bulbk, heat), burst=burst if j == 2 else 0.0,
             turn=((t - s6) * 1.4) % 1.0 if turning else None)
    label(ctx, clamp((t - s6 - 1.0) / 0.7), c6, (HX[1] + 14, CY + 40), (660, 1040), "SPRINKLER HEAD",
          a=gone(t, s7 + 0.2))
    label(ctx, clamp((t - s6 - 1.8) / 0.7), c6, (HX[0] - 20, CY + 4), (200, 1100), "COVER PLATE", a=gone(t, s7 + 0.2))

    # ---- 7 detail A: what holds the head shut
    detail_a(ctx, t, tl, prog(t, s7 + 0.05, 0.6) * gone(t, s8 - 0.45, 0.45))

    # ---- 8 a fire under head 3: heat rises, its bulb bursts, only that head sprays; the fire goes out
    c8 = tl.col(8, t)
    out = prog(t, s8 + 3.4, 1.2)
    kf = prog(t, s8 + 0.1, 0.5) * (1 - out) * gone(t, r0 - 0.5, 0.3)
    flames(ctx, FIRE_X, FLOOR, t, kf)
    kbin = prog(t, s8 + 0.1, 0.3) * gone(t, r0 - 0.5, 0.3)
    if kbin > 0 and kf <= 0:
        box_(ctx, FIRE_X - 34, FLOOR - 62, FIRE_X + 34, FLOOR, WHITE, kbin, fill=0.1)
    kh = prog(t, s8 + 0.4, 0.5) * gone(t, s8 + 2.4, 0.5)
    if kh > 0:                                                         # heat rising to the head above
        for i, dx in enumerate((-36, 0, 36)):
            ph = ((t - s8) * 0.9 + i * 0.33) % 1.0
            y0 = FLOOR - 150 - 60 * ph
            pts = [(FIRE_X + dx + 8 * math.sin((y0 - k * 14) / 18 + i), y0 - k * 14) for k in range(9)]
            polyline(ctx, pts, 1, ORANGE, 3, alpha=kh * (1 - 0.6 * ph))
    spray = prog(t, s8 + 2.2, 0.4) * gone(t, r0 - 0.6, 0.4)
    if spray > 0:                                                      # umbrella of water off the deflector
        hx, hy = FIRE_X, CY + 64
        for i in range(-5, 6):
            ang = math.radians(90 + i * 13)
            for m in range(5):
                u = ((t - s8) * 1.6 + m / 5 + i * 0.07) % 1.0
                d0, d1 = 20 + 280 * u, 34 + 280 * u
                x0_, y0_ = hx + d0 * math.cos(ang), hy + d0 * math.sin(ang)
                if y0_ > FLOOR - 4: continue
                polyline(ctx, [(x0_, y0_), (hx + d1 * math.cos(ang), min(FLOOR - 4, hy + d1 * math.sin(ang)))],
                         1, BLUE, 3, alpha=spray * (0.9 - 0.4 * u))
    shut = gone(t, r0 - 0.1)
    label(ctx, clamp((t - s8 - 2.6) / 0.7), c8, (HX[2] + 20, CY + 30), (900, 760), "ONLY THIS ONE", anchor="r",
          a=shut)
    label(ctx, clamp((t - s8 - 3.2) / 0.7), WHITE, (HX[0] - 10, CY + 40), (200, 1050), "STILL SHUT", a=shut)
    label(ctx, clamp((t - s8 - 3.5) / 0.7), WHITE, (HX[1] - 10, CY + 40), (560, 1120), "STILL SHUT", anchor="r",
          a=shut)

    # ---- result
    if t >= r0:
        pt = prog(t, r0 + 0.6, 0.5)
        if pt > 0:
            ctx.set_source_rgba(*BG, 0.9 * pt); ctx.rectangle(250, 700, 580, 58); ctx.fill()
            text(ctx, "ONLY THE HOT ONE OPENS.", 540, 742, 38, ORANGE, alpha=pt, bold=True, anchor="c")


# ---------------------------------------------------------------- 3D model (mm): a room corner, sprinklers in the ceiling
def model3d():
    from engine.three_d import box, member3d
    P = []
    X1, Z1 = 6000, 4800                    # ceiling area (back wall at z=0, right wall at x=X1)
    CEIL, BEAM_B, BEAM_T = 2700, 3450, 3750
    FL = 1300                              # floor (room height cut short: NTS)
    BR = (1500, 4500)                      # branch lines (run along z), main runs along x at the back
    HZ = (1800, 4200)                      # heads along each branch (centred in a tile bay)
    g_ = box(-400, X1 + 300, FL - 250, FL, -400, Z1 + 300, 0, "ground"); g_.base = True; P.append(g_)
    # 1 existing: back + right walls (lined), steel beams over the branch lines, the slab above over the back bay
    P.append(box(0, X1 + 120, FL, BEAM_T, -120, 0, 1, "board"))
    P.append(box(X1, X1 + 120, FL, BEAM_T, 0, Z1, 1, "board"))
    for x in BR:
        P.append(box(x - 70, x + 70, BEAM_B, BEAM_B + 20, 0, Z1, 1, "steel"))
        P.append(box(x - 70, x + 70, BEAM_T - 20, BEAM_T, 0, Z1, 1, "steel"))
        P.append(box(x - 8, x + 8, BEAM_B + 20, BEAM_T - 20, 0, Z1, 1, "steel"))
    P.append(box(0, X1 + 120, BEAM_T, BEAM_T + 180, -120, 1000, 1, "concrete"))
    # 2 hanger rods from the beams (and the slab over the main)
    for x in BR:
        for z in (900, 2400, 3900):
            P.append(box(x - 15, x + 15, 3290, BEAM_B, z - 15, z + 15, 2, "steel"))
    for x in (800, 3000, 5300):
        P.append(box(x - 15, x + 15, 3330, BEAM_T, 400 - 15, 400 + 15, 2, "steel"))
    # 3 the main (along the back) and two branch lines
    P.append(box(0, X1, 3150, 3330, 310, 490, 3, "pipe"))
    for x in BR:
        P.append(box(x - 50, x + 50, 3190, 3290, 490, Z1 - 200, 3, "pipe"))
    # 4 drops from the branches down to the ceiling line
    for x in BR:
        for z in HZ:
            P.append(box(x - 25, x + 25, CEIL, 3190, z - 25, z + 25, 4, "pipe"))
    # 5 ceiling grid: mains along x every 1200, cross tees every 600 (skip the wall-angle bays)
    for z in range(1200, Z1, 1200):
        P.append(box(0, X1, CEIL, CEIL + 60, z - 10, z + 10, 5, "steel"))
    for x in range(600, X1, 600):
        for z0 in range(0, Z1, 1200):
            P.append(box(x - 8, x + 8, CEIL, CEIL + 45, z0 + 10, min(z0 + 1200, Z1) - 10, 5, "steel"))
    # 6 tiles in the back two rows; the bays with a head stay open (so the heads show from above), front rows open
    for x in range(0, X1, 600):
        for z0 in (0, 1200):
            if z0 == 1200 and any(x < bx < x + 600 for bx in BR): continue
            P.append(box(x + 10, x + 590, CEIL + 8, CEIL + 28, z0 + 15, z0 + 1185, 6, "board"))
    # 7 sprinkler heads under the ceiling: body, frame, deflector (big enough to read)
    for x in BR:
        for z in HZ:
            P.append(box(x - 160, x + 160, CEIL - 20, CEIL, z - 160, z + 160, 7, "steel"))       # cover plate
            P.append(box(x - 60, x + 60, CEIL - 170, CEIL - 20, z - 60, z + 60, 7, "steel"))        # body + frame
            P.append(box(x - 170, x + 170, CEIL - 210, CEIL - 170, z - 170, z + 170, 7, "steel"))   # deflector
    cfg = {"target": (3000, 2600, 2400), "yaw": 24, "pitch": 30, "dist": 16000, "scale": 1.85,
           "cy_hook": 1070, "cy_result": 820, "cy_cover": 985, "cover_scale": 0.85}
    return P, cfg
