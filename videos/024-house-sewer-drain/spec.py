"""024 House sewer drain: a PVC drain laid from the house to the sewer connection (civil)."""
import math
from engine.blueprint import *

META = {
    "category": "civil",
    "title": "HOUSE SEWER DRAIN",
    "subtitle": "CIVIL  //  TYPICAL AU METHOD",
    "dwg": "024",
    "drawing": "HOUSE SEWER DRAIN",
    "section_label": "SECTION ALONG DRAIN  (NTS)",
    "hook": ["THIS PIPE WOULD", "BE SQUASHED", "WITHOUT SAND."],
    "hook_sub": "HOW A HOUSE SEWER IS LAID",
    "cover": ["THE SAND", "KEEPS THIS", "PIPE ROUND."],
    "question": "Do you know where your overflow gully is? Tell us below.",
    "hook_start": 0.8,                 # frame 0: bedding, pipe, risers and the sand surround already in (orange)
    "hook_hot": [1, 7],                # hook callout: the sand bedding + surround around the pipe
    "hook_tag": "SAND SURROUND",      # hook tag: names the callout parts on the model
    "xray": {"after_step": 4, "upto": 5, "hot": [5]},   # pipe + inspection opening in, gully and sand still to come
    "steps": [
        ("DIG THE TRENCH", "A trench is dug from the house to the sewer connection point."),
        ("BEDDING", "Sand or fine crushed rock is spread and compacted on the trench floor."),
        ("LAY THE PIPE", "PVC lengths are glued together and laid to a steady fall."),
        ("ACCESS POINTS", "Inspection openings let a plumber reach a blockage from the surface."),
        ("OVERFLOW GULLY", "Outside, a gully grate sits lower than any drain inside the house."),
        ("TEST + INSPECT", "The drain is tested for leaks, then inspected before it's covered."),
        ("SAND SURROUND", "Sand is packed in beside and over the pipe. This holds its shape."),
        ("BACKFILL", "The trench is backfilled in layers, and each layer is compacted."),
    ],
    "result": "The sand keeps the pipe round. Gravity carries it all to the sewer.",
}

NARRATION = {
    "hook": "This plastic pipe would be squashed without the sand around it.",
    "steps": [
        "First, a trench is dug from the house to the sewer connection point.",
        "Bedding goes in on the trench floor. That's sand or fine crushed rock, spread and compacted.",
        "PVC pipe lengths are glued together and laid on the bedding. The fall is checked, so it runs downhill the whole way.",
        "Inspection openings are fitted. If the drain ever blocks, a plumber can reach it from the surface.",
        "Near the house goes an overflow gully. Its grate sits lower than the drains inside. If the sewer blocks, it overflows outside, not in your bathroom.",
        "The drain is tested for leaks, often by filling it with water. Then it's inspected before it's covered.",
        "Now sand is packed in beside the pipe and over the top. This is what holds the pipe's shape.",
        "Finally, the trench is backfilled in layers. Each layer is compacted.",
    ],
    "result": "On its own, a plastic pipe can be squashed by the soil above. The sand around it keeps it round. And gravity does the rest.",
    "end": "Follow for more.",
}

CAPTION = """This pipe would be squashed without sand 👇 How a house sewer drain is laid.

Typical: in most Australian houses, waste water leaves by gravity through a buried PVC drain to the sewer connection point, often near a boundary. A trench is dug and its floor trimmed to a steady fall. The pipe sits on bedding of sand or fine crushed rock, the lengths are solvent-welded together, and the fall is checked as each length goes in. Inspection openings are fitted at key points, such as near the connection, so a blockage can be reached from the surface. An overflow relief gully outside the house has its grate set lower than the drains inside, so if the sewer ever blocks, it overflows in the yard, not in the house. The drain is tested for leaks (often with water or air) and inspected before it's covered. Sand or fine rock is then packed beside and over the pipe, and the trench is backfilled in layers. A PVC pipe is flexible: the compacted material beside it is what stops it squashing under the soil and loads above.
Pipe size, grade, depth, embedment and connection details depend on the plumbing code, the water authority's rules and the site. In Australia this is licensed plumbing work.
Typical only. Your plumber's and engineer's design governs.

#plumbing #sewer #drainage #civilconstruction #construction #australia #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS; fall and pipe exaggerated)
GL = 780                              # ground level
FL = 700                              # house floor level (slab top)
HX0, HX1 = 60, 250                    # house slab
TX0, TX1 = 250, 935                   # trench (house end .. past the sewer main)
PX0, PX1 = 262, 862                   # the new drain (house end .. the connection bend)
PD = 24                               # pipe height on the drawing
BED = 16                              # bedding thickness
SUR = 22                              # sand cover over the pipe
MAIN = (890, 1082, 30)                # sewer main (cross-section): x, y, r
IO_X = 772                            # inspection opening riser
ORG_X = 340                           # overflow relief gully riser
JOINTS = [462, 662]                   # pipe joints (three lengths)
BLOCK_X = 600                         # where the pretend blockage sits in step 5
EARTH_B = 1200


def inv(x):
    """Pipe invert (underside) at x: a steady fall away from the house."""
    return 880 + (x - PX0) * 0.16


def crown(x): return inv(x) - PD
def floor_(x): return inv(x) + BED                  # trench floor (bottom of the bedding)
def sand_top(x): return crown(x) - SUR


def run(fn, x0, x1, n=10):
    return [(x0 + (x1 - x0) * i / n, fn(x0 + (x1 - x0) * i / n)) for i in range(n + 1)]


def band(f_top, f_bot, x0, x1):
    return run(f_top, x0, x1) + run(f_bot, x0, x1)[::-1]


BED_GRAV = [(x, y, r * 0.7) for x, y, r in gravel(241, TX0, 880, PX1 + 20, 1000, 520)
            if floor_(min(x, PX1)) - 3 > y > inv(min(x, PX1)) + 3]
SUR_GRAV = [(x, y, r * 0.7) for x, y, r in gravel(242, TX0, 820, PX1 + 20, 1000, 700)
            if (crown(min(x, PX1)) - 3 > y > sand_top(min(x, PX1)) + 3)]
SLAB_CONC = concrete_points(243, HX0, FL, HX1, GL + 10, 70, inside=lambda x, y: y < GL + 6 or x > 215)

# cross-section inset (top band): a cut across the trench
IX0, IX1, IG = 640, 930, 482          # inset extent, its ground line
IT0, IT1, IB = 720, 850, 690          # trench walls, trench floor
IC = (785, 646, 21)                   # pipe centre + radius
I_BED, I_SUR = IC[1] + IC[2], IC[1] - IC[2] - 22     # bedding top (pipe invert), sand top
I_GRAV_B = [(x, y, r * 0.8) for x, y, r in gravel(244, IT0, I_BED, IT1, IB, 80) if I_BED + 3 < y < IB - 3]
I_GRAV_S = [(x, y, r * 0.8) for x, y, r in gravel(245, IT0, I_SUR, IT1, I_BED, 170)
            if I_SUR + 3 < y < I_BED - 3 and math.hypot(x - IC[0], y - IC[1]) > IC[2] + 4]


def fill_poly(ctx, pts, col, alpha):
    ctx.set_source_rgba(*col, alpha); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.fill()


def arrow(ctx, x0, y0, x1, y1, col, p=1.0, a=1.0, head=12, width=3):
    if p <= 0: return
    xe, ye = x0 + (x1 - x0) * p, y0 + (y1 - y0) * p
    polyline(ctx, [(x0, y0), (xe, ye)], 1, col, width, alpha=a)
    L = math.hypot(x1 - x0, y1 - y0) or 1
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    polyline(ctx, [(xe - ux * head - uy * head * 0.8, ye - uy * head + ux * head * 0.8), (xe, ye),
                   (xe - ux * head + uy * head * 0.8, ye - uy * head - ux * head * 0.8)], 1, col, width, alpha=a)


def pipe_run(ctx, x0, x1, col, p=1.0, alpha=1.0, fill=None):
    """The drain between x0 and x1 in the long section: top + bottom lines, filled."""
    if p <= 0 or x1 <= x0: return
    xe = x0 + (x1 - x0) * p
    fill_poly(ctx, band(crown, inv, x0, xe), fill or BG, alpha if fill is None else 0.55 * alpha)
    polyline(ctx, run(crown, x0, xe, 4), 1, col, 2.5, alpha=alpha)
    polyline(ctx, run(inv, x0, xe, 4), 1, col, 2.5, alpha=alpha)


def riser(ctx, x, y_top, col, k, alpha=1.0, w=10):
    """A vertical pipe from the drain's crown up to y_top (drawn bottom-up as k goes 0..1)."""
    if k <= 0: return
    yb = crown(x) + 2
    yt = yb + (y_top - yb) * k
    fill_poly(ctx, rect_pts(x - w, yt, x + w, yb)[:4], BG, alpha)
    polyline(ctx, [(x - w, yb), (x - w, yt)], 1, col, 2.5, alpha=alpha)
    polyline(ctx, [(x + w, yb), (x + w, yt)], 1, col, 2.5, alpha=alpha)


def inset(ctx, t, tl, a):
    """Cross-section across the trench: dug, bedding, pipe, (water test), sand surround, backfill."""
    if a <= 0: return
    s2, s3, s6, s7, s8 = tl.s(2), tl.s(3), tl.s(6), tl.s(7), tl.s(8)
    r0 = tl.res0
    ctx.push_group()
    kt = prog(t, tl.res0 + 0.3, 0.4)                      # in the result the inset becomes "WITH SAND"
    text(ctx, "CROSS SECTION", IX0, IG - 26, 22, BLUE, alpha=1 - kt, bold=True, spacing=3)
    text(ctx, "WITH SAND", IX0, IG - 26, 24, BLUE, alpha=kt, bold=True, spacing=3)
    earth_hatch(ctx, IX0, IG, IX1, IB + 26, WHITE, 0.14)
    fill_poly(ctx, rect_pts(IT0, IG, IT1, IB)[:4], BG, 1)
    polyline(ctx, [(IX0, IG), (IT0, IG), (IT0, IB), (IT1, IB), (IT1, IG), (IX1, IG)], 1, WHITE, 2.5)
    # bedding (step 2)
    kb = prog(t, s2 + 0.6, 0.6)
    if kb > 0:
        y = IB - (IB - I_BED) * kb
        fill_poly(ctx, rect_pts(IT0, y, IT1, IB)[:4], BG, 1)
        draw_gravel(ctx, [g for g in I_GRAV_B if g[1] > y], tl.col(2, t), 0.6)
        polyline(ctx, [(IT0, y), (IT1, y)], 1, tl.col(2, t), 2.5)
    # sand surround (step 7) fills up from the bedding to over the pipe
    ks = prog(t, s7 + 0.5, 1.2)
    if ks > 0:
        y = I_BED - (I_BED - I_SUR) * ks
        fill_poly(ctx, rect_pts(IT0, y, IT1, I_BED)[:4], BG, 1)
        draw_gravel(ctx, [g for g in I_GRAV_S if g[1] > y], tl.col(7, t), 0.6)
        polyline(ctx, [(IT0, y), (IT1, y)], 1, tl.col(7, t), 2.5)
    # backfill (step 8) in two lifts
    for j in range(2):
        k = prog(t, s8 + 0.4 + 1.3 * j, 0.6)
        if k <= 0: continue
        y_lo = I_SUR - (I_SUR - IG) * j / 2
        y_hi = y_lo - (I_SUR - IG) / 2 * k
        earth_hatch(ctx, IT0, y_hi, IT1, y_lo, tl.col(8, t), 0.35)
        polyline(ctx, [(IT0, y_hi), (IT1, y_hi)], 1, tl.col(8, t), 2)
    # the pipe (step 3), full of test water in step 6
    kp = prog(t, s3 + 0.4, 0.5)
    if kp > 0:
        x, y, r = IC
        y -= (1 - kp) * 120
        ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi)
        kw = prog(t, s6 + 0.6, 0.8) * gone(t, s7 + 0.2)
        ctx.set_source_rgba(*(BLUE if kw > 0 else BG), 0.6 * kw if kw > 0 else 1); ctx.fill_preserve()
        ctx.set_source_rgba(*tl.col(3, t), 1); ctx.set_line_width(3.5); ctx.stroke()
    # result: the soil load pushes down, the sand pushes back from the sides
    kr = prog(t, r0 + 0.3, 0.5) * gone(t, tl.end0 - 0.4, 0.4)
    if kr > 0:
        for dx in (-34, 0, 34):
            ph = (t * 1.2 + dx / 68) % 1
            arrow(ctx, IC[0] + dx, IG - 6 + 14 * ph, IC[0] + dx, IG + 44 + 14 * ph, ORANGE, 1, a=kr * 0.9, head=10)
        for d in (-1, 1):
            arrow(ctx, IC[0] + d * 62, IC[1], IC[0] + d * (IC[2] + 7), IC[1], BLUE, prog(t, r0 + 0.8, 0.4), a=kr,
                  head=9, width=3)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)


def no_sand(ctx, t, tl, a):
    """Result only: the same trench without sand, the pipe squashed out of shape by rocky backfill."""
    if a <= 0: return
    x0, x1 = 330, 590
    w0, w1 = 395, 525
    ctx.push_group()
    text(ctx, "WITHOUT SAND", x0, IG - 26, 24, ORANGE, bold=True, spacing=3)
    earth_hatch(ctx, x0, IG, x1, IB + 26, WHITE, 0.14)
    fill_poly(ctx, rect_pts(w0, IG, w1, IB)[:4], BG, 1)
    polyline(ctx, [(x0, IG), (w0, IG), (w0, IB), (w1, IB), (w1, IG), (x1, IG)], 1, WHITE, 2.5)
    earth_hatch(ctx, w0, IG, w1, IB - 40, WHITE, 0.3)
    for k, (dx, dy, r) in enumerate([(-44, 22, 11), (40, 18, 12), (-8, -30, 13), (30, -28, 9), (-40, -22, 10)]):
        ctx.new_path(); ctx.arc(460 + dx, 646 + dy, r, 0, 2 * math.pi)
        ctx.set_source_rgba(*BG, 1); ctx.fill_preserve(); ctx.set_source_rgba(*WHITE, 0.7); ctx.set_line_width(2)
        ctx.stroke()
    sq = prog(t, tl.res0 + 0.9, 0.7)                     # round -> squashed
    rx, ry = 21 * (1 + 0.35 * sq), 21 * (1 - 0.4 * sq)
    ctx.save(); ctx.translate(460, 646 + 21 - ry); ctx.scale(rx, ry)
    ctx.new_path(); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
    ctx.set_source_rgba(*BG, 1); ctx.fill_preserve()
    ctx.set_source_rgba(*ORANGE, 1); ctx.set_line_width(3.5); ctx.stroke()
    for dx in (-34, 0, 34):
        ph = (t * 1.2 + dx / 68) % 1
        arrow(ctx, 460 + dx, IG - 6 + 14 * ph, 460 + dx, IG + 44 + 14 * ph, ORANGE, 1, a=0.9, head=10)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)


def draw_section(ctx, t, tl):
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0

    # ---- context (from step 1): the house slab + wall, the existing drain under it, the sewer main, boundary
    pg = prog(t, s1 - 0.1, 0.7)
    if pg > 0:
        earth_hatch(ctx, HX0, GL + 10, TX1 + 50, EARTH_B, WHITE, 0.12, reveal=pg)
        fill_poly(ctx, [(HX0, FL), (HX1, FL), (HX1, GL + 60), (215, GL + 60), (215, GL + 10), (HX0, GL + 10)], BG, pg)
        polyline(ctx, [(HX0, FL), (HX1, FL), (HX1, GL + 60), (215, GL + 60), (215, GL + 10), (HX0, GL + 10)], pg, WHITE, 3)
        draw_concrete(ctx, SLAB_CONC, WHITE, 0.4 * pg)
        polyline(ctx, rect_pts(205, 520, HX1, FL), pg, WHITE, 2.5)                   # wall above the slab
        polyline(ctx, [(HX1, GL), (TX0, GL)], pg, WHITE, 2.5)
        # drain inside: floor waste -> down through the slab -> out under the edge beam
        polyline(ctx, [(140, FL - 2), (140, crown(PX0) - 4)], pg, WHITE, 2, alpha=0.7)
        polyline(ctx, [(160, FL - 2), (160, crown(PX0) + 14)], pg, WHITE, 2, alpha=0.7)
        polyline(ctx, [(140, crown(PX0) - 4), (140, inv(PX0)), (PX0, inv(PX0))], pg, WHITE, 2, alpha=0.7)
        polyline(ctx, [(160, crown(PX0) + 14), (162, crown(PX0)), (PX0, crown(PX0))], pg, WHITE, 2, alpha=0.7)
        polyline(ctx, [(128, FL - 2), (172, FL - 2)], pg, WHITE, 4)                    # floor waste grate
        x, y, r = MAIN
        ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi)
        ctx.set_source_rgba(*BG, pg); ctx.fill_preserve(); ctx.set_source_rgba(*WHITE, pg); ctx.set_line_width(3)
        ctx.stroke()

    # ---- 1 the trench, dug from the house towards the main (natural ground removed left to right)
    c1 = tl.col(1, t)
    pd = prog(t, s1 + 0.4, 1.8)
    xs = TX0 + (TX1 - TX0) * pd
    trench = [(TX0, GL)] + run(floor_, TX0, PX1 - 20) + [(PX1 - 20, MAIN[1] + MAIN[2] + 14),
                                                        (TX1, MAIN[1] + MAIN[2] + 14), (TX1, GL)]
    if pd > 0:
        ctx.save(); ctx.rectangle(TX0 - 4, 760, xs - TX0 + 8, 460); ctx.clip()
        fill_poly(ctx, trench, BG, 1)
        x, y, r = MAIN
        ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source_rgba(*WHITE, 1); ctx.set_line_width(3)
        ctx.stroke()
        polyline(ctx, trench, 1, c1, 3)
        ctx.restore()
    if xs < TX1:
        polyline(ctx, [(xs, GL), (TX1 + 50, GL)], 1, WHITE, 2.5, alpha=0.8 * pg)
    elif pg > 0:
        polyline(ctx, [(TX1, GL), (TX1 + 50, GL)], 1, WHITE, 2.5, alpha=0.8 * pg)
    label(ctx, clamp((t - s1 - 1.0) / 0.8), c1, (520, floor_(520)), (300, 1110), "TRENCH FLOOR", a=gone(t, s2 + 0.3))
    label(ctx, clamp((t - s1 - 2.0) / 0.8), WHITE, (MAIN[0] - 20, MAIN[1] + 24), (560, 1160), "SEWER MAIN",
          a=gone(t, s2 + 0.3))

    # ---- 2 bedding: sand / fine rock spread along the floor, then compacted (a plate compactor runs along it)
    c2 = tl.col(2, t)
    kb = prog(t, s2 + 0.3, 1.2)
    if kb > 0:
        xe = TX0 + (PX1 - TX0) * kb
        ctx.save(); ctx.rectangle(TX0, 800, xe - TX0, 300); ctx.clip()
        fill_poly(ctx, band(inv, floor_, TX0, PX1), BG, 1)
        draw_gravel(ctx, BED_GRAV, c2, 0.6)
        polyline(ctx, run(inv, TX0, PX1), 1, c2, 2.5)
        ctx.restore()
    kc = prog(t, s2 + 1.6, 1.4)
    if 0 < kc < 1:
        x = TX0 + 40 + (PX1 - TX0 - 80) * kc
        y = inv(x); jig = 2 * math.sin(t * 60)
        fill_poly(ctx, rect_pts(x - 26, y - 18 + jig, x + 26, y - 2 + jig)[:4], BG, 1)
        polyline(ctx, rect_pts(x - 26, y - 18 + jig, x + 26, y - 2 + jig), 1, WHITE, 2.5)
        polyline(ctx, [(x - 10, y - 18 + jig), (x - 48, y - 70)], 1, WHITE, 2.5)
        polyline(ctx, [(x - 58, y - 66), (x - 38, y - 76)], 1, WHITE, 3)
    label(ctx, clamp((t - s2 - 0.8) / 0.8), c2, (430, inv(430) + 8), (300, 1110), "SAND BEDDING", a=gone(t, s3 + 0.3))
    label(ctx, clamp((t - s2 - 2.0) / 0.8), c2, (700, inv(700) + 8), (560, 1160), "COMPACTED", a=gone(t, s3 + 0.3))

    # ---- 3 three pipe lengths drop onto the bedding, joints glued; the fall is checked along the run
    c3 = tl.col(3, t)
    ends = [PX0] + JOINTS + [PX1]
    for i in range(3):
        k = prog(t, s3 + 0.2 + 0.45 * i, 0.45)
        if k <= 0: continue
        ctx.save(); ctx.translate(0, -(1 - k) * 110)
        pipe_run(ctx, ends[i], ends[i + 1], c3, alpha=k)
        ctx.restore()
    # connection bend down into the main (with the last length)
    kd = prog(t, s3 + 1.2, 0.5)
    if kd > 0:
        x = PX1
        ytop, ybot = crown(x), MAIN[1] - MAIN[2] + 2
        yb = ytop + (ybot - ytop) * kd
        fill_poly(ctx, rect_pts(x - 2, ytop, x + 22, yb)[:4], BG, 1)
        polyline(ctx, [(x - 2, inv(x)), (x - 2, yb)], 1, c3, 2.5)
        polyline(ctx, [(x, ytop), (x + 22, ytop + 6), (x + 22, yb)], 1, c3, 2.5)
    for x in JOINTS:
        kj = prog(t, s3 + 1.6, 0.3)
        if kj > 0:
            polyline(ctx, rect_pts(x - 7, crown(x) - 4, x + 7, inv(x) + 4), 1, c3, 2.5, alpha=kj)
    kf = prog(t, s3 + 1.9, 1.0) * gone(t, s4 + 0.3)
    if kf > 0:
        polyline(ctx, [(PX0 + 10, crown(PX0 + 10) - 52), (PX1 - 30, crown(PX1 - 30) - 52)], kf, BLUE, 2.5, dash=[10, 7])
        arrow(ctx, 470, crown(470) - 78, 650, crown(650) - 78, BLUE, p=kf, head=10)
        text(ctx, "FALL", 560, crown(560) - 92, 26, BLUE, alpha=clamp(kf * 2 - 1), bold=True, anchor="c", spacing=3)
    label(ctx, clamp((t - s3 - 1.0) / 0.8), c3, (380, crown(380)), (300, 620), "PVC PIPE", a=gone(t, s4 + 0.3))
    label(ctx, clamp((t - s3 - 2.2) / 0.8), c3, (JOINTS[1], inv(JOINTS[1]) + 4), (560, 1160), "GLUED JOINT",
          a=gone(t, s4 + 0.3))

    # ---- 4 inspection opening near the boundary: a riser to the surface with a screw cap; a rod goes in
    c4 = tl.col(4, t)
    ki = prog(t, s4 + 0.2, 0.7)
    riser(ctx, IO_X, GL - 8, c4, ki)
    if ki >= 1:
        polyline(ctx, rect_pts(IO_X - 15, GL - 16, IO_X + 15, GL - 6), 1, c4, 3)
    kr = prog(t, s4 + 1.6, 1.3) * gone(t, s5, 0.4)
    if kr > 0:
        L1 = (GL - 30) - crown(IO_X)                      # down the riser, then along the drain towards the house
        d = kr * (abs(L1) + 260)
        pts = [(IO_X, GL - 40), (IO_X, GL - 40 + min(d, abs(L1) + 10))]
        if d > abs(L1) + 10:
            xb = IO_X - (d - abs(L1) - 10)
            pts += [(xb, inv(xb) - PD / 2)]
        polyline(ctx, pts, 1, ORANGE, 3, dash=[8, 5])
    label(ctx, clamp((t - s4 - 0.7) / 0.8), c4, (IO_X + 15, GL - 12), (930, 740), "INSPECTION OPENING", anchor="r",
          a=gone(t, s5 + 0.3))
    label(ctx, clamp((t - s4 - 2.0) / 0.8), ORANGE, (IO_X - 90, inv(IO_X - 90) - 12), (300, 1110), "DRAIN CLEANING",
          a=gone(t, s5 + 0.3))

    # ---- 5 overflow relief gully near the house: grate lower than the floor; a blockage makes it overflow outside
    c5 = tl.col(5, t)
    kg = prog(t, s5 + 0.2, 0.6)
    gy = GL - 14                                            # grate level: just above the ground, below the floor
    riser(ctx, ORG_X, gy + 4, c5, kg, w=11)
    if kg >= 1:
        polyline(ctx, rect_pts(ORG_X - 24, gy - 4, ORG_X + 24, gy + 4), 1, c5, 3)
        for dx in (-12, 0, 12):
            polyline(ctx, [(ORG_X + dx, gy - 4), (ORG_X + dx, gy + 4)], 1, c5, 2)
    kl = prog(t, s5 + 0.9, 0.6) * gone(t, s6 + 0.2)
    if kl > 0:
        polyline(ctx, [(HX0 + 10, FL), (ORG_X + 70, FL)], kl, BLUE, 2, dash=[8, 6])
        dim_v(ctx, ORG_X + 56, FL, gy - 4, "", kl)
    kx = prog(t, s5 + 1.6, 0.3) * gone(t, s6 + 0.2)          # a blockage, water backs up and spills at the grate
    if kx > 0:
        x, y = BLOCK_X, inv(BLOCK_X) - PD / 2
        polyline(ctx, [(x - 12, y - 12), (x + 12, y + 12)], 1, ORANGE, 4, alpha=kx)
        polyline(ctx, [(x - 12, y + 12), (x + 12, y - 12)], 1, ORANGE, 4, alpha=kx)
        kw = prog(t, s5 + 1.9, 0.9)
        if kw > 0:
            xb = BLOCK_X - 12 - (BLOCK_X - 12 - PX0) * kw
            fill_poly(ctx, band(crown, inv, xb, BLOCK_X - 12), BLUE, 0.55 * kx)
        ku = prog(t, s5 + 2.6, 0.5)
        if ku > 0:
            yt = crown(ORG_X) + (gy - crown(ORG_X)) * ku
            fill_poly(ctx, rect_pts(ORG_X - 9, yt, ORG_X + 9, crown(ORG_X) + 2)[:4], BLUE, 0.55 * kx)
        ko = prog(t, s5 + 3.0, 0.3)
        if ko > 0:
            for j, d in enumerate((-1, 1)):
                ph = (t * 1.4 + j * 0.5) % 1
                xx = ORG_X + d * (18 + 30 * ph); yy = gy - 10 - 26 * math.sin(math.pi * min(ph * 1.2, 1))
                dot(ctx, xx, yy, 5, BLUE, kx * ko * (1 - ph))
    label(ctx, clamp((t - s5 - 0.6) / 0.8), c5, (ORG_X + 20, gy), (300, 560), "OVERFLOW GULLY", a=gone(t, s6 + 0.3))
    label(ctx, clamp((t - s5 - 1.6) / 0.8), BLUE, (ORG_X + 56, (FL + gy) / 2), (300, 620), "LOWER THAN FLOOR",
          a=gone(t, s6 + 0.3))

    # ---- 6 water test: a plug at the low end, the drain fills, then the inspector's stamp
    c6 = tl.col(6, t)
    kp = prog(t, s6 + 0.2, 0.4)
    if kp > 0 and t < s7 + 0.3:
        a = gone(t, s7 - 0.1, 0.4)
        x = PX1 - 12
        fill_poly(ctx, rect_pts(x - 6, crown(x) + 1, x + 6, inv(x) - 1)[:4], ORANGE, a * kp)
        kw = prog(t, s6 + 0.6, 1.6)
        if kw > 0:
            xb = x - 6 - (x - 6 - PX0) * kw
            fill_poly(ctx, band(crown, inv, xb, x - 6), BLUE, 0.55 * a)
            ku = prog(t, s6 + 2.0, 0.5)
            for rx, top in ((IO_X, GL - 40), (ORG_X, GL - 40)):
                if ku > 0:
                    yt = crown(rx) + (top - crown(rx)) * ku
                    fill_poly(ctx, rect_pts(rx - 8, yt, rx + 8, crown(rx) + 2)[:4], BLUE, 0.55 * a)
    label(ctx, clamp((t - s6 - 0.6) / 0.8), c6, (PX1 - 12, crown(PX1 - 12)), (930, 740), "TEST PLUG", anchor="r",
          a=gone(t, s7 + 0.3))
    label(ctx, clamp((t - s6 - 1.4) / 0.8), BLUE, (500, inv(500) - 12), (300, 1110), "FILLED WITH WATER",
          a=gone(t, s7 + 0.3))
    kst = gone(t, s7 + 0.2, 0.4)
    if kst > 0:
        ctx.push_group()
        stamp(ctx, "INSPECTED", 470, 640, prog(t, s6 + 2.7, 0.35), ORANGE, angle=-0.08)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(kst)

    # ---- 7 sand surround packed beside and over the pipe, from the house end out
    c7 = tl.col(7, t)
    ks = prog(t, s7 + 0.3, 1.6)
    if ks > 0:
        xe = TX0 + (PX1 + 22 - TX0) * ks
        ctx.save(); ctx.rectangle(TX0, 780, xe - TX0, 300); ctx.clip()
        fill_poly(ctx, band(sand_top, crown, TX0, PX1 + 22), BG, 1)
        draw_gravel(ctx, SUR_GRAV, c7, 0.6)
        polyline(ctx, run(sand_top, TX0, PX1 + 22), 1, c7, 2.5)
        ctx.restore()

    # ---- 8 backfill in two layers, each compacted
    c8 = tl.col(8, t)
    for j in range(2):
        t0 = s8 + 0.2 + j * 1.4
        k = prog(t, t0, 0.8)
        if k <= 0: continue
        lo = lambda x, j=j: sand_top(x) - (sand_top(x) - GL) * j / 2
        hi = lambda x, j=j: sand_top(x) - (sand_top(x) - GL) * (j + 1) / 2
        xe = TX0 + (PX1 + 60 - TX0) * k
        ctx.save(); ctx.rectangle(TX0, 760, xe - TX0, 340); ctx.clip()
        poly = run(hi, TX0, PX1 + 60) + run(lo, TX0, PX1 + 60)[::-1]
        fill_poly(ctx, poly, BG, 1)
        ctx.save(); ctx.move_to(*poly[0])
        for p in poly[1:]: ctx.line_to(*p)
        ctx.close_path(); ctx.clip()
        earth_hatch(ctx, TX0, GL - 10, PX1 + 60, 1000, c8, 0.35)
        ctx.restore()
        polyline(ctx, run(hi, TX0, PX1 + 60), 1, c8, 2.5)
        ctx.restore()
        kc = prog(t, t0 + 0.7, 0.7)
        if 0 < kc < 1:
            x = TX0 + 60 + (PX1 - TX0 - 100) * kc
            y = hi(x); jig = 2 * math.sin(t * 60)
            polyline(ctx, rect_pts(x - 26, y - 18 + jig, x + 26, y - 2 + jig), 1, WHITE, 2.5)
            polyline(ctx, [(x - 10, y - 18 + jig), (x - 48, y - 70)], 1, WHITE, 2.5)
    # the joints inside the sand + backfill stay visible (dashed) so the pipe still reads
    if t > s7 + 0.3:
        polyline(ctx, run(lambda x: inv(x) - PD / 2, PX0, PX1), prog(t, s7 + 0.3, 1.6), WHITE, 1.4, alpha=0.5,
                 dash=[6, 6])
    label(ctx, clamp((t - s7 - 0.9) / 0.8), c7, (420, crown(420) - 10), (300, 1110), "SAND SURROUND",
          a=gone(t, s8 + 0.3))
    label(ctx, clamp((t - s7 - 2.0) / 0.8), c7, (690, sand_top(690) + 4), (560, 1160), "OVER THE TOP",
          a=gone(t, s8 + 0.3))
    label(ctx, clamp((t - s8 - 0.8) / 0.8), c8, (480, (sand_top(480) + GL) / 2), (300, 620), "BACKFILL IN LAYERS",
          a=gone(t, r0))

    # cross-section inset (steps 1-8 + result) and, in the result, the same trench without sand
    inset(ctx, t, tl, prog(t, s1 + 0.6, 0.5))
    no_sand(ctx, t, tl, prog(t, r0 + 0.3, 0.5))

    # ---- result: flow runs downhill to the main
    kr = prog(t, r0 + 0.5, 0.5)
    if kr > 0:
        for j in range(6):
            ph = (t * 0.6 + j / 6) % 1
            x = PX0 + 20 + (PX1 - PX0 - 40) * ph
            polyline(ctx, [(x - 18, inv(x - 18) - PD / 2), (x + 18, inv(x + 18) - PD / 2)], 1, BLUE, 4,
                     alpha=kr * math.sin(math.pi * ph))
    pc = prog(t, r0 + 1.2, 0.5)
    if pc > 0:
        text(ctx, "SQUASHED", 460, 740, 26, ORANGE, alpha=pc, bold=True, anchor="c", spacing=2)
        text(ctx, "STAYS ROUND", IC[0], 740, 26, BLUE, alpha=pc, bold=True, anchor="c", spacing=2)
        text(ctx, "GRAVITY ALL THE WAY", 560, 1150, 30, BLUE, alpha=pc, bold=True, anchor="c", spacing=2)


# ---------------------------------------------------------------- 3D model (mm): a cut-away trench from house to main
def _pipe(x0, y0, x1, y1, r, order, sides=10, kind="pipe"):
    """A round pipe along x (falling from y0 to y1) made of `sides` thin slats."""
    from engine.three_d import Part
    out = []
    for k in range(sides):
        a0, a1 = 2 * math.pi * k / sides, 2 * math.pi * (k + 1) / sides
        ri = r - 18
        ring = lambda x, y, a, rr: (x, y + rr * math.sin(a), rr * math.cos(a))
        v = [ring(x0, y0, a0, ri), ring(x0, y0, a1, ri), ring(x0, y0, a1, r), ring(x0, y0, a0, r),
             ring(x1, y1, a0, ri), ring(x1, y1, a1, ri), ring(x1, y1, a1, r), ring(x1, y1, a0, r)]
        out.append(Part(v, order, kind))
    return out


def model3d():
    from engine.three_d import box, member3d
    P = []
    L, TW = 6000, 1100                         # drain length, trench width
    D0, FALLMM = 900, 0.07                     # invert depth at the house, fall (exaggerated so it reads)
    R = 230                                    # pipe radius (drawn large so it reads)
    inv_ = lambda x: -D0 - x * FALLMM
    DB = inv_(L) - 1100                        # bottom of the cut-away
    # ground: a thin plate behind the trench plus the trench's back wall (cut face), nothing in front (x-ray)
    g = box(-1700, L + 1500, -120, 0, -3400, -TW / 2, 0, "ground"); g.base = True; P.append(g)
    g = box(-200, L + 1500, DB, -120, -TW / 2 - 150, -TW / 2, 0, "ground"); g.base = True; P.append(g)
    # house at the start: slab + a low wall
    P.append(box(-1700, -200, 0, 300, -3000, 900, 0, "concrete"))
    P.append(box(-700, -450, 300, 1700, -3000, 900, 0, "brick"))
    # sewer main across the end (existing)
    MX, MY = L + 700, inv_(L) - 700
    for p in _pipe(-2600, 0, 1400, 0, 300, 0, kind="concrete"):
        p.v = [(MX + v[2], MY + v[1], v[0]) for v in p.v]
        p.c = tuple(sum(q[i] for q in p.v) / 8 for i in range(3)); P.append(p)
    # 1 bedding along the trench floor (sloped)
    P.append(member3d((-200, inv_(-200) - 90, 0), (L + 300, inv_(L + 300) - 90, 0), TW, 180, 1, "sand"))
    # 2..4 three pipe lengths
    for k in range(3):
        xa, xb = L * k / 3, L * (k + 1) / 3 - 30
        P += _pipe(xa, inv_(xa) + R, xb, inv_(xb) + R, R, 2 + k)
    # connection drop into the main (with the last length)
    P.append(member3d((L + 200, inv_(L) + R, 0), (L + 200, MY, 0), 2 * R, 2 * R, 4, "pipe"))
    P.append(member3d((L - 30, inv_(L) + R, 0), (L + 430, inv_(L) + R, 0), 2 * R, 2 * R, 4, "pipe"))
    # 5 inspection opening riser near the end, with a cap
    xi = L - 900
    P.append(member3d((xi, inv_(xi) + 2 * R, 0), (xi, 150, 0), 2 * R - 60, 2 * R - 60, 5, "pipe"))
    P.append(box(xi - 190, xi + 190, 150, 240, -190, 190, 5, "steel"))
    # 6 overflow relief gully near the house: riser + grate just above the ground
    xg = 700
    P.append(member3d((xg, inv_(xg) + 2 * R, 0), (xg, 150, 0), 2 * R, 2 * R, 6, "pipe"))
    P.append(box(xg - 280, xg + 280, 150, 230, -280, 280, 6, "steel"))
    # 7 sand surround beside and over the pipe (from a third of the way along, so the bare pipe shows near the house)
    xs = 2000
    top = lambda x: inv_(x) + 2 * R + 250
    P.append(member3d((xs, (inv_(xs) + top(xs)) / 2, 0), (L + 300, (inv_(L + 300) + top(L + 300)) / 2, 0),
                      TW, 2 * R + 250, 7, "sand"))
    # 8 backfill over the far part, in two lifts
    xf = 4000
    for j in range(2):
        y0 = lambda x: top(x) + (-120 - top(x)) * j / 2
        y1 = lambda x: top(x) + (-120 - top(x)) * (j + 1) / 2
        a_, b_ = (y0(xf) + y1(xf)) / 2, (y0(L + 300) + y1(L + 300)) / 2
        P.append(member3d((xf, a_, 0), (L + 300, b_, 0), TW, y1(xf) - y0(xf), 8, "ground"))
    cfg = {"target": (L / 2 - 1050, -900, 0), "yaw": 26, "pitch": 17, "dist": 26000, "scale": 2.7,
           "cy_hook": 1120, "cy_result": 820, "cy_cover": 1000, "cover_scale": 0.95}
    return P, cfg
