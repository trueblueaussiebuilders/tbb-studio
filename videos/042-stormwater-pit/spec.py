"""042 Stormwater pit: dug out, bedding, precast pit set, pipe laid to fall, backfilled, lintel + lid, kerb and road, first rain (civil)."""
import math
import cairo
from engine.blueprint import *

META = {
    "category": "civil",
    "title": "STORMWATER PIT",
    "subtitle": "CIVIL  //  TYPICAL AU METHOD",
    "dwg": "042",
    "drawing": "SIDE ENTRY PIT",
    "section_label": "SECTION THROUGH THE KERB INLET  (NTS)",
    "hook": ["THIS KERB GAP", "HIDES A", "CONCRETE PIT."],
    "hook_sub": "HOW A STREET DRAIN IS BUILT",
    "cover": ["THIS KERB GAP", "HIDES A", "CONCRETE PIT."],
    "question": "Ever dropped something down a street drain? Tell us below.",
    "hook_start": 1.0,                 # frame 0: the finished street edge, the pit glowing under the kerb gap
    "hook_hot": [3],                   # hook callout: the precast pit
    "hook_tag": "CONCRETE PIT",
    "xray": {"after_step": 4, "upto": 4, "hot": [4], "tag": "PIPE TO FALL"},
    "focus": {4: (540, 805, 1.0)},     # detail A sits in the top band
    "steps": [
        ("DUG OUT", "The pit hole and pipe trench are dug to the design levels."),
        ("BEDDING", "Bedding goes in, trimmed to the fall of the pipe."),
        ("PIT SET", "A precast concrete pit is lowered in and set level."),
        ("PIPE LAID", "The pipe is laid to fall into the pit wall. The joint is grouted."),
        ("BACKFILLED", "The trench and pit sides are backfilled and compacted in layers."),
        ("LINTEL + LID", "A lintel spans the kerb gap. A lid goes over the pit."),
        ("KERB + ROAD", "Kerb and channel run up to the pit. The road is built and sealed."),
        ("FIRST RAIN", "Water runs along the gutter, into the pit and away down the pipe."),
    ],
    "result_line": "ONLY RAIN DOWN HERE.",
    "result": "Kerb, pit and pipe. Kept apart from the sewer, it usually runs to a creek, a river or the sea.",
}

NARRATION = {
    "hook": "This gap in the kerb hides a concrete pit.",
    "steps": [
        "First, a hole for the pit and a trench for the pipe are dug, down to the design levels.",
        "Bedding goes into the bottom, trimmed to the fall of the pipe.",
        "A precast concrete pit is lowered in, and set level.",
        "The pipe is laid to fall, into a hole in the pit wall. The joint is grouted.",
        "The trench and the sides of the pit are backfilled, and compacted in layers.",
        "A lintel spans the gap in the kerb. Then a lid goes over the pit.",
        "The kerb and channel are poured up to the pit. Then the road is built and sealed.",
        "When it rains, water runs along the gutter, drops into the pit, and flows away down the pipe.",
    ],
    "result": "Kerb, pit and pipe. The stormwater is kept apart from the sewer. It usually runs straight to a creek, a river or the sea.",
    "end": "Follow for more.",
}

CAPTION = """This kerb gap hides a concrete pit 👇 How a street drain is built.

Typical: a side entry pit collects stormwater from the road's gutter through an opening in the kerb. In a new street the drainage usually goes in before the kerb and the road pavement. The pit hole and pipe trench are dug to the levels on the drainage design, a bedding layer is placed and trimmed so the pipe has a steady fall, and the pit (precast concrete, or cast in place) is set level on it. The pipe, often reinforced concrete or plastic, is laid to fall and connected through the pit wall, with the joint grouted or sealed. The trench and the sides of the pit are backfilled and compacted in layers so the road above doesn't settle. A lintel spans the kerb opening and a lid or grate goes over the pit, then the kerb and channel and the road are built up to it. In most Australian cities stormwater runs in its own system, separate from the sewer, and usually ends up in a creek, a river or the sea, so only rain should go down the drain.
Pit sizes, pipe sizes, depths and grades come from the council's standards and the drainage designer's drawings.
Typical only. Your engineer's design governs.

#stormwater #civilengineering #drainage #roadconstruction #construction #infrastructure #australia #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS): section across the road edge
# road on the left, footpath on the right; the pit sits behind the kerb line, the pipe runs out under the road
FP = 680                               # footpath / kerb top / lid top
SUB_R = 830                            # road subgrade (the road box was cut in the earthworks)
SUB_F = 730                            # footpath subgrade
PX0, PX1, WT = 410, 790, 28            # pit outer walls, wall thickness
FWT = 780                              # top of the pit's front wall (the kerb opening sits above it)
FLOOR, BASE = 1100, 1128               # pit floor (inside), underside of the base
DIG_B = 1150                           # bottom of the pit hole
LIN = (396, 680, 470, 726)             # lintel across the kerb opening
RS = 756                               # road surface away from the kerb
CH_X = 300                             # channel lip
BOT = 1200
PR = 26                                # pipe radius (px)
PIPE = ((PX0 + 30, 1070), (64, 1112))  # pipe centre line: from inside the pit wall out under the road (falls left)


def pipe_y(x):
    (xa, ya), (xb, yb) = PIPE
    return ya + (yb - ya) * (x - xa) / (xb - xa)


DIG = [(64, SUB_R), (PX0 - 14, SUB_R), (PX0 - 14, SUB_F), (PX1 + 16, SUB_F), (PX1 + 16, DIG_B), (PX0 - 14, DIG_B),
       (PX0 - 14, pipe_y(PX0 - 14) + PR + 30), (64, pipe_y(64) + PR + 30)]
EARTH = [(64, SUB_R), (PX0 - 14, SUB_R), (PX0 - 14, SUB_F), (1016, SUB_F), (1016, BOT), (64, BOT)]
BED_PTS = gravel(4201, 64, 1090, PX1 + 16, DIG_B, 150)
FILL_PTS = gravel(4202, 64, SUB_F, PX1 + 16, DIG_B, 130)
ROAD_PTS = gravel(4203, 64, RS + 26, CH_X, SUB_R - 4, 40)
PIT_PTS = concrete_points(4204, PX0 + 4, FLOOR + 4, PX1 - 4, BASE - 4, 30)


def fill_poly(ctx, pts, col, alpha):
    ctx.set_source_rgba(*col, alpha); ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.fill()


def poly_path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path()


def box_(ctx, x0, y0, x1, y1, col, alpha=1.0, fill=0.12, w=2.5):
    if alpha <= 0: return
    fill_poly(ctx, rect_pts(x0, y0, x1, y1)[:4], mix(BG, col, fill), 0.95 * alpha)
    polyline(ctx, rect_pts(x0, y0, x1, y1), 1, col, w, alpha=alpha)


def pit_pts(dy=0.0):
    return [(PX0, FWT + dy), (PX0, BASE + dy), (PX1, BASE + dy), (PX1, FP + 24 + dy), (PX1 - WT, FP + 24 + dy),
            (PX1 - WT, FLOOR + dy), (PX0 + WT, FLOOR + dy), (PX0 + WT, FWT + dy)]


def pipe_poly(x0, x1, dx=0.0):
    """The pipe in long section between x0 and x1 (x0 < x1), as a band PR either side of the centre line."""
    return [(x0 + dx, pipe_y(x0) - PR), (x1 + dx, pipe_y(x1) - PR), (x1 + dx, pipe_y(x1) + PR),
            (x0 + dx, pipe_y(x0) + PR)]


def drops(ctx, t, t0, path, col, a=1.0, n=3, speed=0.9):
    """Water drops running along a path (list of points), each looping, starting at t0."""
    if t < t0 or a <= 0: return
    L = [0.0]
    for i in range(1, len(path)): L.append(L[-1] + math.dist(path[i - 1], path[i]))
    for k in range(n):
        u = ((t - t0) * speed + k / n) % 1.0
        d = u * L[-1]
        x, y = path[-1]
        for i in range(1, len(path)):
            if d <= L[i]:
                f = (d - L[i - 1]) / max(1e-6, L[i] - L[i - 1])
                x = path[i - 1][0] + (path[i][0] - path[i - 1][0]) * f
                y = path[i - 1][1] + (path[i][1] - path[i - 1][1]) * f
                break
        fade = a * min(1.0, u * 6, (1 - u) * 6)
        ctx.save(); ctx.translate(x, y)
        ctx.set_source_rgba(*col, fade); ctx.new_path()
        ctx.move_to(0, -12); ctx.curve_to(7, -2, 7, 6, 0, 7); ctx.curve_to(-7, 6, -7, -2, 0, -12); ctx.fill()
        ctx.restore()


# ---------------------------------------------------------------- detail A: the pipe through the pit wall, grouted
def detail_a(ctx, t, tl, k):
    a = detail_open(ctx, k, (76, 416, 520, 640), src=(PX0 + 14, 1070, 40), title="DETAIL A")
    if not a: return
    s4 = tl.s(4)
    text(ctx, "PIPE INTO PIT WALL", 96, 446, 22, BLUE, bold=True, spacing=1)
    box_(ctx, 330, 462, 380, 628, WHITE, 1, fill=0.18, w=2)                  # the pit wall, cut through
    fill_poly(ctx, rect_pts(330, 516, 380, 590)[:4], BG, 1)                    # the hole cast in it
    polyline(ctx, [(330, 516), (380, 516)], 1, WHITE, 2); polyline(ctx, [(330, 590), (380, 590)], 1, WHITE, 2)
    kp = prog(t, s4 + 0.8, 0.6)
    if kp > 0:                                                                # the pipe slides in from the left
        dx = -120 * (1 - kp)
        box_(ctx, 96 + dx, 528, 396 + dx, 578, WHITE, kp, fill=0.2, w=2)
        polyline(ctx, [(96 + dx, 553), (396 + dx, 553)], 1, mix(WHITE, BLUE, 0.5), 1.5, alpha=0.6 * kp, dash=[6, 6])
    kg = prog(t, s4 + 1.5, 0.5)
    if kg > 0:                                                                # grout packs the gap round it
        for y0, y1 in ((516, 528), (578, 590)):
            fill_poly(ctx, rect_pts(330, y0, 380, y0 + (y1 - y0) * kg)[:4], mix(BG, ORANGE, 0.75), 1)
    text(ctx, "GROUTED", 400, 618, 22, ORANGE, alpha=kg, bold=True)
    text(ctx, "PIT", 340, 488, 22, WHITE, alpha=1, bold=True)
    detail_close(ctx, a)


# ---------------------------------------------------------------- drawing
def draw_section(ctx, t, tl):
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0
    hot = prog(t, r0 + 0.3, 0.5) * gone(t, tl.end0 - 0.6, 0.5) if t >= r0 else 0.0
    k0 = prog(t, s1 - 0.3, 0.5)
    if k0 <= 0: return

    # ---- ground: hatched everywhere outside the dig; the dig's hatch fades as it is dug out
    kd = prog(t, s1 + 0.4, 1.6)
    ctx.save(); ctx.new_path(); poly_path(ctx, EARTH); poly_path(ctx, DIG)
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); ctx.clip()
    earth_hatch(ctx, 64, SUB_F, 1016, BOT, BLUE, 0.26 * k0)
    ctx.restore()
    if kd < 1:
        ctx.save(); ctx.new_path(); poly_path(ctx, DIG); ctx.clip()
        earth_hatch(ctx, 64, SUB_F, 1016, BOT, BLUE, 0.26 * k0 * (1 - kd))
        ctx.restore()
    polyline(ctx, [(64, SUB_R), (PX0 - 14, SUB_R), (PX0 - 14, SUB_F), (1016, SUB_F)], k0, mix(WHITE, BLUE, 0.4), 2)

    # ---- 5 backfill (drawn first: the pit, pipe and bedding sit over it), placed in three layers
    c5 = tl.col(5, t)
    for i in range(3):
        kl = prog(t, s5 + 0.3 + 0.8 * i, 0.6)
        if kl <= 0: continue
        ytop = DIG_B - (DIG_B - SUB_F) * (i + kl) / 3
        ctx.save(); ctx.new_path(); poly_path(ctx, DIG); ctx.clip()
        ctx.new_path(); ctx.rectangle(64, ytop, 1016 - 64, DIG_B - ytop); ctx.clip()
        fill_poly(ctx, DIG, mix(BG, WHITE, 0.05), 0.95)
        draw_gravel(ctx, FILL_PTS, mix(BLUE, WHITE, 0.2), 0.45)
        if t < s6:
            polyline(ctx, [(64, ytop), (1016, ytop)], 1, c5, 2, dash=[10, 8])
        ctx.restore()
    kc = prog(t, s5 + 0.6, 2.2)                                       # a plate compactor rides along the top layer
    if 0 < kc and t < s6:
        px = 90 + 220 * kc
        ac = gone(t, s6 - 0.3, 0.3)
        ytop = SUB_R - 6 + 3 * math.sin(t * 40)
        box_(ctx, px, ytop - 40, px + 70, ytop, c5, ac, fill=0.3)
        polyline(ctx, [(px + 35, ytop - 40), (px - 30, ytop - 160)], 1, c5, 4, alpha=ac)

    # ---- 1 dig outline, excavator bucket, depth dim
    c1 = tl.col(1, t)
    if kd > 0:
        polyline(ctx, DIG[1:] + [DIG[0]], kd, c1 if t < s2 else mix(WHITE, BLUE, 0.4), 3 if t < s2 else 2)
    for n in range(2):
        kb = prog(t, s1 + 0.3 + 1.0 * n, 0.9)
        if 0 < kb < 1:
            bx, by = 640 - 360 * n + 60 * kb, 1080 - 420 * kb
            ab = math.sin(math.pi * kb)
            fill_poly(ctx, [(bx - 60, by - 40), (bx + 50, by - 40), (bx + 60, by + 30), (bx - 40, by + 40)],
                      mix(BG, c1, 0.25), 0.9 * ab)
            polyline(ctx, [(bx - 60, by - 40), (bx + 50, by - 40), (bx + 60, by + 30), (bx - 40, by + 40),
                           (bx - 60, by - 40)], 1, c1, 3, alpha=ab)
            polyline(ctx, [(bx + 50, by - 40), (bx + 140, by - 220)], 1, c1, 5, alpha=ab)
    dim_v(ctx, 900, SUB_F, DIG_B, "TO DESIGN", prog(t, s1 + 1.6, 0.6) * gone(t, s2 + 0.2), c1)
    label(ctx, clamp((t - s1 - 0.6) / 0.7), c1, (620, 1000), (620, 640), "PIT HOLE", a=gone(t, s2 + 0.2))
    label(ctx, clamp((t - s1 - 1.2) / 0.7), c1, (200, 1020), (150, 700), "PIPE TRENCH", a=gone(t, s2 + 0.2))

    # ---- 2 bedding: under the pit, and along the trench trimmed to the pipe's fall
    c2 = tl.col(2, t)
    kb2 = prog(t, s2 + 0.2, 1.0)
    if kb2 > 0:
        bed = [(PX0 - 14, BASE), (PX1 + 16, BASE), (PX1 + 16, DIG_B), (PX0 - 14, DIG_B),
               (PX0 - 14, pipe_y(PX0 - 14) + PR + 30), (64, pipe_y(64) + PR + 30), (64, pipe_y(64) + PR),
               (PX0 - 14, pipe_y(PX0 - 14) + PR)]
        ctx.save(); ctx.new_path(); ctx.rectangle(PX1 + 16 - (PX1 + 16 - 64) * kb2, 0, 2000, 2000); ctx.clip()
        bc = c2 if t < s3 else mix(WHITE, BLUE, 0.3)
        fill_poly(ctx, bed, mix(BG, bc, 0.12), 0.95)
        ctx.save(); ctx.new_path(); poly_path(ctx, bed); ctx.clip(); draw_gravel(ctx, BED_PTS, BLUE, 0.6); ctx.restore()
        polyline(ctx, bed + [bed[0]], 1, bc, 2)
        ctx.restore()
    label(ctx, clamp((t - s2 - 1.0) / 0.7), c2, (600, 1140), (960, 1185), "BEDDING", anchor="r", a=gone(t, s3 + 0.2))
    label(ctx, clamp((t - s2 - 1.7) / 0.7), c2, (240, pipe_y(240) + PR + 14), (150, 1185), "TRIMMED TO FALL",
          a=gone(t, s3 + 0.2))

    # ---- 3 the precast pit, lowered in on chains
    c3 = tl.col(3, t)
    kp = prog(t, s3 + 0.2, 1.2)
    if kp > 0:
        dy = -340 * (1 - kp)
        pc = c3 if t < s4 else mix(WHITE, ORANGE, hot)
        pts = pit_pts(dy)
        fill_poly(ctx, [(PX0 + WT, FWT + dy), (PX1 - WT, FWT + dy), (PX1 - WT, FLOOR + dy), (PX0 + WT, FLOOR + dy)],
                  BG, 0.95 * min(1, kp * 3))                                  # inside the pit: open
        fill_poly(ctx, pts, mix(BG, WHITE, 0.14), 0.95 * min(1, kp * 3))
        ctx.save(); ctx.translate(0, dy); draw_concrete(ctx, PIT_PTS, BLUE, 0.6 * min(1, kp * 3)); ctx.restore()
        polyline(ctx, pts + [pts[0]], 1, pc, 3 if t < s4 or hot > 0 else 2.5, alpha=min(1, kp * 3))
        ach = gone(t, s3 + 1.8, 0.5)
        if ach > 0:                                                           # lifting chains to the hook
            hx, hy = 600, 470 + dy
            for x in (PX0 + 14, PX1 - 14):
                polyline(ctx, [(x, (FWT if x < 600 else FP + 24) + dy), (hx, hy)], 1, c3, 2.5, alpha=ach, dash=[10, 6])
            polyline(ctx, [(hx, hy), (hx, 300)], 1, c3, 3, alpha=ach)
            dot(ctx, hx, hy, 8, c3, ach)
    label(ctx, clamp((t - s3 - 1.4) / 0.7), c3, (PX1 - 14, 940), (960, 660), "PRECAST PIT", anchor="r",
          a=gone(t, s4 + 0.2))
    label(ctx, clamp((t - s3 - 2.1) / 0.7), c3, (600, BASE), (960, 1185), "SET LEVEL", anchor="r", a=gone(t, s4 + 0.2))

    # ---- 4 the pipe, slid in from the left into the hole in the pit wall, joint grouted
    c4 = tl.col(4, t)
    kpp = prog(t, s4 + 0.2, 1.0)
    if kpp > 0:
        pc4 = c4 if t < s5 else WHITE
        pp = pipe_poly(64, PX0 + WT + 8, dx=-200 * (1 - kpp))
        ctx.save(); ctx.new_path(); ctx.rectangle(64, 0, 2000, 2000); ctx.clip()
        fill_poly(ctx, pp, mix(BG, pc4, 0.16), 0.95 * kpp)
        polyline(ctx, [pp[0], pp[1]], 1, pc4, 3, alpha=kpp)
        polyline(ctx, [pp[3], pp[2]], 1, pc4, 3, alpha=kpp)
        polyline(ctx, [pp[1], pp[2]], 1, pc4, 2.5, alpha=kpp)
        polyline(ctx, [((pp[0][0] + pp[3][0]) / 2, pipe_y(64)), ((pp[1][0] + pp[2][0]) / 2, pipe_y(PX0 + WT + 8))],
                 1, mix(WHITE, BLUE, 0.5), 1.5, alpha=0.5 * kpp, dash=[8, 8])
        ctx.restore()
    kg = prog(t, s4 + 1.6, 0.4)
    if kg > 0:
        for sgn in (-1, 1):
            y = pipe_y(PX0 + 14) + sgn * (PR + 5)
            polyline(ctx, [(PX0, y), (PX0 + WT, y)], 1, ORANGE if t < s5 else mix(WHITE, BLUE, 0.4), 6, alpha=kg)
    detail_a(ctx, t, tl, prog(t, s4 + 0.5, 0.6) * gone(t, s5 - 0.45, 0.45))
    label(ctx, clamp((t - s4 - 1.0) / 0.7), c4, (220, pipe_y(220)), (150, 760), "PIPE TO FALL", a=gone(t, s5 + 0.2))

    # ---- 5 labels
    label(ctx, clamp((t - s5 - 1.0) / 0.7), c5, (230, 980), (150, 700), "BACKFILL", a=gone(t, s6 + 0.2))
    label(ctx, clamp((t - s5 - 1.8) / 0.7), c5, (PX1 + 8, 980), (960, 660), "IN LAYERS", anchor="r",
          a=gone(t, s6 + 0.2))

    # ---- 6 lintel over the kerb opening, lid over the pit
    c6 = tl.col(6, t)
    lc = c6 if t < s7 else WHITE
    kl6 = prog(t, s6 + 0.2, 0.7)
    if kl6 > 0:
        dy = -120 * (1 - kl6)
        x0, y0, x1, y1 = LIN
        box_(ctx, x0, y0 + dy, x1, y1 + dy, lc, kl6, fill=0.22)
    kld = prog(t, s6 + 0.9, 0.7)
    if kld > 0:
        dy = -120 * (1 - kld)
        box_(ctx, LIN[2], FP + dy, PX1, FP + 24 + dy, lc, kld, fill=0.22)
    label(ctx, clamp((t - s6 - 0.8) / 0.7), c6, (430, LIN[3] - 20), (330, 640), "LINTEL", anchor="r", a=gone(t, s7 + 0.2))
    label(ctx, clamp((t - s6 - 1.5) / 0.7), c6, (680, FP + 10), (760, 640), "LID", a=gone(t, s7 + 0.2))
    label(ctx, clamp((t - s6 - 2.2) / 0.7), c6, (PX0 + 6, FWT - 24), (250, 720), "KERB GAP", anchor="r",
          a=gone(t, s7 + 0.2))

    # ---- 7 channel + road pavement + footpath; the kerb beyond the opening shows dashed
    c7 = tl.col(7, t)
    rc = c7 if t < s8 else WHITE
    kch = prog(t, s7 + 0.2, 0.7)
    if kch > 0:
        ch = [(CH_X, RS), (PX0 - 14, FWT - 4), (PX0, FWT), (PX0, FWT + 30), (CH_X, SUB_R - 20)]
        fill_poly(ctx, ch, mix(BG, rc, 0.18), 0.95 * kch)
        polyline(ctx, ch + [ch[0]], 1, rc, 2.5, alpha=kch)
        polyline(ctx, [(CH_X, RS), (PX0 - 12, FWT - 4), (PX0 - 12, LIN[3]), (PX0 - 12, FP), (LIN[2], FP)], 1,
                 mix(WHITE, BLUE, 0.5), 2, alpha=0.7 * kch, dash=[8, 6])
    kbase = prog(t, s7 + 0.8, 0.8)
    if kbase > 0:
        dy = -60 * (1 - kbase)
        box_(ctx, 64, RS + 24 + dy, CH_X, SUB_R + dy, rc, kbase, fill=0.06, w=2)
        ctx.save(); ctx.translate(0, dy)
        ctx.save(); ctx.new_path(); ctx.rectangle(64, RS + 24, CH_X - 64, SUB_R - RS - 24); ctx.clip()
        draw_gravel(ctx, ROAD_PTS, BLUE, 0.6 * kbase); ctx.restore()
        ctx.restore()
    kas = prog(t, s7 + 1.6, 0.8)
    if kas > 0:
        xe = 64 + (CH_X - 64) * kas
        box_(ctx, 64, RS, xe, RS + 24, rc, 1, fill=0.35)
    kfp = prog(t, s7 + 1.2, 0.7)
    if kfp > 0:
        dy = -60 * (1 - kfp)
        box_(ctx, PX1, FP + dy, 1016, FP + 24 + dy, rc, kfp, fill=0.22)
        box_(ctx, PX1 + 16, FP + 24 + dy, 1016, SUB_F + dy, rc, kfp, fill=0.05, w=2)
    label(ctx, clamp((t - s7 - 0.8) / 0.7), c7, (CH_X + 50, RS + 26), (250, 660), "CHANNEL", anchor="r",
          a=gone(t, s8 + 0.2))
    label(ctx, clamp((t - s7 - 1.6) / 0.7), c7, (180, RS + 40), (150, 1185), "ROAD PAVEMENT", a=gone(t, s8 + 0.2))
    label(ctx, clamp((t - s7 - 2.2) / 0.7), c7, (920, FP + 12), (930, 600), "FOOTPATH", anchor="r",
          a=gone(t, s8 + 0.2))

    # ---- 8 first rain: streaks over the road, water along the gutter, into the pit and away down the pipe
    c8 = tl.col(8, t)
    kr = prog(t, s8 + 0.2, 0.6) * gone(t, r0 + 1.2, 0.8)
    if kr > 0:
        for i in range(16):
            x = 80 + 58 * i
            ph = ((t - s8) * 1.3 + (i * 0.37) % 1) % 1.0
            y = 440 + 300 * ph
            if x > 980 or y > (RS - 20 if x < PX0 else FP - 20): continue
            polyline(ctx, [(x, y), (x - 8, y + 34)], 1, BLUE, 2.5, alpha=0.7 * kr * min(1, (1 - ph) * 5))
    path = [(90, RS - 4), (CH_X, RS - 2), (PX0 - 14, FWT - 8), (PX0 + 50, FWT - 4), (PX0 + 50, pipe_y(PX0 + 50) - 4),
            (PX0 + 10, pipe_y(PX0 + 10)), (70, pipe_y(70))]
    drops(ctx, t, s8 + 0.7, path, BLUE, a=prog(t, s8 + 0.7, 0.3) * gone(t, r0 + 1.2, 0.8), n=5, speed=0.45)
    label(ctx, clamp((t - s8 - 1.2) / 0.7), c8, (PX0 - 4, FWT - 14), (150, 600), "INTO THE PIT",
          a=gone(t, r0 + 0.1))
    label(ctx, clamp((t - s8 - 1.9) / 0.7), c8, (150, pipe_y(150)), (150, 1185), "TO THE CREEK", a=gone(t, r0 + 0.1))
    kst = prog(t, s8 + 2.6, 0.4)
    if kst > 0 and t < r0 + 0.5:
        stamp(ctx, "RAIN ONLY", 700, 520, kst, ORANGE, fade=prog(t, r0, 0.5))

    # ---- result
    if t >= r0:
        pt = prog(t, r0 + 0.6, 0.5)
        if pt > 0:
            ctx.set_source_rgba(*BG, 0.9 * pt); ctx.rectangle(300, 420, 480, 54); ctx.fill()
            text(ctx, "ONLY RAIN DOWN HERE.", 540, 460, 38, ORANGE, alpha=pt, bold=True, anchor="c")


# ---------------------------------------------------------------- 3D model (mm): the street edge cut through the pit
def _pipe_z(z0, z1, y0, y1, r, order, sides=12, kind="pipe"):
    """The near half (x <= 0) of a round pipe along z (centre falling from y0 at z0 to y1 at z1), as thin slats,
    so the cut face shows the pipe as a half ring, like the 2D section."""
    from engine.three_d import Part
    out = []
    for k in range(sides // 4, 3 * sides // 4):
        a0, a1 = 2 * math.pi * k / sides, 2 * math.pi * (k + 1) / sides
        ri = r - 35
        ring = lambda z, y, a, rr: (rr * math.cos(a), y + rr * math.sin(a), z)
        v = [ring(z0, y0, a0, ri), ring(z0, y0, a1, ri), ring(z0, y0, a1, r), ring(z0, y0, a0, r),
             ring(z1, y1, a0, ri), ring(z1, y1, a1, ri), ring(z1, y1, a1, r), ring(z1, y1, a0, r)]
        out.append(Part(v, order, kind))
    return out


def model3d():
    """A length of street edge cut through the middle of the pit (x = 0), so the cut face reads like the 2D section:
    footpath and lid, the lintel over the kerb opening, the pit, and the pipe running out under the road."""
    from engine.three_d import box
    P = []
    XA = -2600                             # kerb runs along x; the model is cut at x = 0 through the pit's centre
    PW, PD = 700, 1000                     # pit half length along the kerb, pit depth back from the kerb line (z)
    TOPW, FLR, BAS = -80, -1300, -1450     # wall tops (under the lid), pit floor, underside of the base
    GB = -1600                             # ground plate top (bottom of the bedding)
    ZR, TW, ZN = 3000, 450, 1600           # road out to ZR; pipe trench half width; trench left open out to ZN
    g_ = box(XA, 0, GB - 150, GB, -2600, ZR, 0, "ground"); g_.base = True; P.append(g_)
    # 2 bedding under the pit and along the pipe trench
    P.append(box(-PW - 150, 0, GB, BAS, -PD - 150, 150, 2, "sand"))
    P.append(box(-TW, 0, GB, -1440, 150, ZR, 2, "sand"))
    # 3 the precast pit (half): base, back wall, side wall, front wall up to the kerb opening
    P.append(box(-PW, 0, BAS, FLR, -PD, 0, 3, "precast"))
    P.append(box(-PW, 0, FLR, TOPW, -PD, -PD + 120, 3, "precast"))
    P.append(box(-PW, -PW + 120, FLR, TOPW, -PD + 120, 0, 3, "precast"))
    P.append(box(-PW + 120, 0, FLR, -300, -120, 0, 3, "precast"))
    # 4 the pipe, out through the front wall and away under the road, falling
    P += _pipe_z(-60, ZR, -1250, -1330, 190, 4)
    # 5 backfill: behind and beside the pit, under the road (the trench left open near the pit)
    P.append(box(XA, 0, GB, -260, -2600, -PD, 5, "ground"))
    P.append(box(XA, -PW, GB, -260, -PD, -150, 5, "ground"))
    P.append(box(XA, -PW, GB, -700, -150, 0, 5, "ground"))
    P.append(box(XA, -TW, GB, -700, 0, ZR, 5, "ground"))
    P.append(box(-TW, 0, -1100, -700, ZN, ZR, 5, "ground"))
    # 6 lintel over the kerb opening, lid with a grate over the pit
    P.append(box(-PW - 100, 0, -110, 0, -150, 0, 6, "precast"))
    P.append(box(-PW, 0, TOPW, 0, -PD, -150, 6, "precast"))
    P.append(box(-PW + 250, 0, 0, 25, -PD + 220, -380, 6, "steel"))
    # 7 kerb beside the opening, channel, road pavement (open over the trench near the pit), footpath
    P.append(box(XA, -PW - 100, -700, 0, -150, 0, 7, "concrete"))            # kerb
    P.append(box(XA, -PW, -260, 0, -PD, -150, 7, "concrete"))                # footpath beside the pit
    P.append(box(XA, 0, -260, 0, -2600, -PD, 7, "concrete"))                 # footpath behind it
    P.append(box(XA, -TW, -700, -300, 0, 400, 7, "concrete"))                # channel
    for x0, z0 in ((XA, 400), (-TW, ZN)):
        x1 = -TW if x0 == XA else 0
        P.append(box(x0, x1, -700, -300, z0, ZR, 7, "sand"))                 # road base
        P.append(box(x0, x1, -300, -220, z0, ZR, 7, "concrete"))             # asphalt
    cfg = {"target": (-800, -800, 300), "yaw": -60, "pitch": 26, "dist": 18000, "scale": 2.8,
           "cy_hook": 1090, "cy_result": 830, "cy_cover": 985, "cover_scale": 0.85}
    return P, cfg
