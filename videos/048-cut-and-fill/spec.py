"""048 Cut and fill: a sloping block, the pad set out, topsoil stripped and stockpiled, the high side cut, the soil
spread on the low side in thin layers, rolled, tested, batters trimmed, topsoil back on the batters (civil)."""
import math
import cairo
from engine.blueprint import *

META = {
    "category": "civil",
    "title": "CUT AND FILL",
    "subtitle": "CIVIL  //  TYPICAL AU METHOD",
    "dwg": "048",
    "drawing": "HOUSE PAD EARTHWORKS",
    "section_label": "SECTION ACROSS A SLOPING BLOCK  (NTS)",
    "hook": ["THIS GROUND WAS", "BUILT UP,", "LAYER BY LAYER."],
    "hook_sub": "HOW A SLOPING BLOCK IS LEVELLED",
    "cover": ["THIS GROUND WAS", "BUILT UP,", "LAYER BY LAYER."],
    "question": "Is your place on a sloping block? Tell us below.",
    "hook_start": 1.0,                 # frame 0: the finished pad, the fill layers glowing on the low side
    "hook_hot": [4, 5, 6],             # hook callout: the compacted fill layers
    "hook_tag": "COMPACTED FILL",
    "xray": [{"after_step": 4, "upto": 4, "hot": [4], "tag": "FIRST LAYER"},
             {"after_step": 6, "upto": 6, "hot": [5, 6], "tag": "ROLLED + TESTED", "secs": 2.2}],
    "steps": [
        ("SLOPING BLOCK", "The block falls away. A level pad is set out across the slope."),
        ("TOPSOIL OFF", "The topsoil is stripped and stockpiled, to use again later."),
        ("CUT", "The high side is dug down to pad level and carried across."),
        ("FIRST LAYER", "On the low side, the soil is spread in one thin, even layer."),
        ("ROLLED", "A roller compacts each layer before the next one goes on."),
        ("TESTED", "The layers are tested as they rise. This is controlled fill."),
        ("BATTERS", "The edges are trimmed to safe slopes, called batters."),
        ("TOPSOIL BACK", "Topsoil goes back on the batters and is seeded. Pad ready."),
    ],
    "result_line": "HALF CUT, HALF FILL.",
    "result": "A level pad, on ground that was placed and tested layer by layer.",
}

NARRATION = {
    "hook": "This ground was built up by machine, one thin layer at a time.",
    "steps": [
        "This block falls away down the slope. A flat pad is set out across it, at one level.",
        "First, the topsoil is stripped off. It is stockpiled, to use again later.",
        "An excavator cuts the high side down to the pad level. That soil is carried across to the low side.",
        "On the low side, it is spread out in one thin, even layer. A thin layer can be compacted all the way through.",
        "A roller compacts the layer. Then the next layer goes on, and it is rolled too.",
        "The layers are tested as they go up, to prove they are compacted enough. This is called controlled fill.",
        "The edges are trimmed to safe slopes, called batters. One in the cut, and one in the fill.",
        "Finally, the topsoil goes back on the batters, and it is seeded. The pad is ready for the slab.",
    ],
    "result": "Half cut, half fill. A level pad, on ground that was placed and tested, layer by layer.",
    "end": "Follow for more.",
}

CAPTION = """This ground was built up by machine, one thin layer at a time 👇 How a sloping block is levelled.

Typical: cut and fill earthworks to make a level pad for a house slab on a sloping Australian block. The pad level and the batters come from the engineering and site plans. The topsoil is stripped first and stockpiled, because it is too soft and organic to build on but good for landscaping later. The high side is cut down to pad level, and suitable cut material (free of topsoil, roots and oversized rock) is spread on the low side in thin, even layers. On steeper slopes the natural ground is usually benched first so the fill keys in. Each layer is compacted with a roller at the right moisture before the next one goes on, and the layers are tested as they rise. Fill placed and tested under a geotechnical engineer's supervision is called controlled fill (AS 3798 covers earthworks for residential developments). Fill that wasn't controlled is treated very differently, and footings may need to go down through it to natural ground. The cut and fill edges are trimmed to stable batter slopes, or held up with retaining walls where there isn't room, and the topsoil goes back on the batters and is seeded so they don't wash away.
The site classification for the slab design takes the fill into account. In Victoria, earthworks near a boundary or over a certain depth can also need a permit.
Typical only. Your engineer's design governs.

#earthworks #cutandfill #civilconstruction #slopingblock #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS): section across the slope
X0, X1 = 64, 1016                      # drawing ends
BOT = 1180
TS = 22                                # topsoil thickness
SX0, SX1 = 120, 920                    # topsoil is stripped between these
PAD, PX0, PX1 = 760, 280, 740          # pad level and the pad's edges
NL = 4                                 # fill layers


def ns(x):
    """Natural surface (top of the topsoil): falls from the high side (left) to the low side (right)."""
    return 580 + (x - X0) * 0.36134


def sub(x):
    """Top of the ground under the topsoil."""
    return ns(x) + TS


# cut batter (1 on 1 visually) up from the pad's left edge, fill batter down from its right edge
CB_X = (PAD - PX0 - 578.87) / (0.36134 - 1)                        # cut batter meets the stripped ground
CB = (CB_X, PAD - PX0 + CB_X)
XO = (PAD - 578.87) / 0.36134                                      # cut/fill crossover on the stripped ground
FT_X = (578.87 - (PAD - PX1)) / (1 - 0.36134)                      # fill batter's toe on the stripped ground
FT = (FT_X, PAD - PX1 + FT_X)


def bat_x(y):
    """x of the fill batter at height y."""
    return PX1 + (y - PAD)


def sub_x(y):
    """x where the stripped ground is at height y."""
    return (y - 578.87) / 0.36134


LV = [FT[1] - (FT[1] - PAD) * i / NL for i in range(NL + 1)]        # layer levels, bottom (toe) to top (pad)


def layer_pts(i):
    yb, yt = LV[i], LV[i + 1]
    return [(sub_x(yb), yb), (bat_x(yb), yb), (bat_x(yt), yt), (sub_x(yt), yt)]


CUT = [CB, (XO, PAD), (PX0, PAD)]                                   # the wedge dug out of the high side
FILL = [(XO, PAD), (PX1, PAD), FT]                                  # the wedge built up on the low side
CUT_PTS = gravel(4801, 140, 600, 520, PAD, 70)
FILL_PTS = gravel(4802, 440, PAD, 900, 900, 110)
SP_PTS = gravel(4803, 66, 540, 130, 600, 26)


def fill_poly(ctx, pts, col, alpha):
    ctx.set_source_rgba(*col, alpha); ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.fill()


def poly_path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path()


def arrow(ctx, pts, p, col, a=1.0, w=3, head=13):
    """A polyline arrow drawn on with p (head at the last point)."""
    if p <= 0 or a <= 0: return
    polyline(ctx, pts, p, col, w, alpha=a)
    if p < 0.98: return
    (xa, ya), (xb, yb) = pts[-2], pts[-1]
    L = math.hypot(xb - xa, yb - ya) or 1
    ux, uy = (xb - xa) / L, (yb - ya) / L
    fill_poly(ctx, [(xb, yb), (xb - head * ux - head * 0.6 * uy, yb - head * uy + head * 0.6 * ux),
                    (xb - head * ux + head * 0.6 * uy, yb - head * uy - head * 0.6 * ux)], col, a)


def ground_top(x, strip):
    """The ground surface after stripping has reached `strip` (an x moving left to right)."""
    return sub(x) if (SX0 <= x <= SX1 and x <= strip) else ns(x)


def surface_pts(x0, x1, strip, n=40):
    return [(x0 + (x1 - x0) * i / n, ground_top(x0 + (x1 - x0) * i / n, strip)) for i in range(n + 1)]


def peg(ctx, x, y, col, a, k=1.0):
    """A set-out peg (stake with a flag) driven at (x, y)."""
    if a <= 0 or k <= 0: return
    h = 48 * k
    polyline(ctx, [(x, y + 12), (x, y - h)], 1, col, 4, alpha=a)
    fill_poly(ctx, [(x, y - h), (x + 22 * k, y - h + 8), (x, y - h + 16)], col, a)


def excavator(ctx, x, y, col, a, swing):
    """Excavator arm and bucket digging at (x, y) (the bucket's teeth), the boom coming in from the upper left."""
    if a <= 0: return
    bx, by = x, y
    sx, sy = bx - 150, by - 210                                     # stick top
    bmx, bmy = sx - 120 + 20 * swing, sy + 70                       # boom foot (off to the left, on the high side)
    polyline(ctx, [(bmx, bmy), (sx, sy)], 1, col, 7, alpha=a)
    polyline(ctx, [(sx, sy), (bx - 18, by - 46)], 1, col, 6, alpha=a)
    pts = [(bx - 40, by - 52), (bx + 14, by - 44), (bx + 22, by), (bx - 30, by + 6)]
    fill_poly(ctx, pts, mix(BG, col, 0.3), 0.92 * a)
    polyline(ctx, pts + [pts[0]], 1, col, 3, alpha=a)


def roller(ctx, x, y, col, a):
    """Padfoot roller on a surface at height y."""
    if a <= 0: return
    r = 22
    cy = y - r - 2
    ctx.set_source_rgba(*BG, 0.95 * a); ctx.new_path(); ctx.arc(x, cy, r, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(2.5); ctx.new_path(); ctx.arc(x, cy, r, 0, 2 * math.pi); ctx.stroke()
    for k in range(10):                                             # the pads on the drum
        an = k * math.pi / 5 + x * 0.05
        dot(ctx, x + (r + 3) * math.cos(an), cy + (r + 3) * math.sin(an), 3, col, a)
    dot(ctx, x, cy, 4, col, a)
    polyline(ctx, rect_pts(x - 14, cy - r - 40, x + 70, cy - 4), 1, col, 2.5, alpha=a)      # body
    polyline(ctx, [(x + 20, cy - r - 40), (x + 20, cy - r - 70), (x + 62, cy - r - 70), (x + 62, cy - r - 40)], 1,
             col, 2, alpha=a)                                                               # cab frame
    ctx.set_source_rgba(*col, a); ctx.new_path(); ctx.arc(x + 56, cy + 4, 14, 0, 2 * math.pi); ctx.stroke()


def gauge(ctx, x, y, col, a):
    """A compaction test gauge sitting on the layer at (x, y), its rod pushed into the fill."""
    if a <= 0: return
    pts = rect_pts(x - 26, y - 34, x + 26, y)
    fill_poly(ctx, pts[:4], mix(BG, col, 0.3), 0.95 * a)
    polyline(ctx, pts, 1, col, 2.5, alpha=a)
    polyline(ctx, [(x + 10, y - 34), (x + 10, y - 64), (x - 6, y - 64)], 1, col, 3, alpha=a)  # handle
    polyline(ctx, [(x - 8, y), (x - 8, y + 26)], 1, col, 3, alpha=a, dash=[5, 4])          # rod in the fill


def grass(ctx, pts, col, a, k=1.0, every=22):
    """Little grass ticks along a line (pts: two points)."""
    if a <= 0 or k <= 0: return
    (xa, ya), (xb, yb) = pts
    L = math.hypot(xb - xa, yb - ya)
    n = int(L / every * k)
    for i in range(n):
        f = (i + 0.5) / (L / every)
        x, y = xa + (xb - xa) * f, ya + (yb - ya) * f
        polyline(ctx, [(x - 5, y - 2), (x - 8, y - 14)], 1, col, 2, alpha=a)
        polyline(ctx, [(x + 1, y - 2), (x + 4, y - 15)], 1, col, 2, alpha=a)


# ---------------------------------------------------------------- drawing
def draw_section(ctx, t, tl):
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0
    hot = prog(t, r0 + 0.3, 0.5) * gone(t, tl.end0 - 0.6, 0.5) if t >= r0 else 0.0
    k0 = prog(t, s1 - 0.3, 0.5)
    if k0 <= 0: return
    c1, c2, c3, c4 = tl.col(1, t), tl.col(2, t), tl.col(3, t), tl.col(4, t)
    c5, c6, c7, c8 = tl.col(5, t), tl.col(6, t), tl.col(7, t), tl.col(8, t)
    dim = mix(WHITE, BLUE, 0.4)

    strip = SX0 + (SX1 - SX0) * prog(t, s2 + 0.3, 2.0) if t >= s2 else -1   # stripping runs left to right
    kc = prog(t, s3 + 0.3, 2.4) if t >= s3 else 0.0                          # the cut goes down in passes
    ycut = CB[1] + (PAD - CB[1]) * kc

    # ---- natural ground: hatched below the surface (the cut wedge is cleared as it is dug)
    top = surface_pts(X0, X1, strip)
    earth = top + [(X1, BOT), (X0, BOT)]
    ctx.save(); ctx.new_path(); poly_path(ctx, earth)
    if kc > 0:                                                      # dug out: the cut wedge down to ycut is air
        f = (ycut - CB[1]) / (PAD - CB[1])
        dug = [CB, (CB[0] + (XO - CB[0]) * f, ycut), (CB[0] + (PX0 - CB[0]) * f, ycut)]
        poly_path(ctx, dug); ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    ctx.clip()
    earth_hatch(ctx, X0, 560, X1, BOT, BLUE, 0.26 * k0)
    ctx.restore()
    dug_clip = None
    if kc > 0:
        dug_clip = [(CB[0] - 2, CB[1] - 3), (dug[1][0] + 3, dug[1][1] + 1), (dug[2][0], dug[2][1] + 1)]
    # topsoil band (stripped behind the sweep; still there beyond the works)
    for (xa, xb) in ((X0, SX0), (SX0, SX1), (SX1, X1)):
        if xa == SX0 and strip >= SX0:
            xa = min(strip, SX1)
            if xa >= xb: continue
        band = [(x, ns(x)) for x in (xa, xb)] + [(xb, sub(xb)), (xa, sub(xa))]
        fill_poly(ctx, band, mix(BG, BLUE, 0.22), 0.9 * k0)
        polyline(ctx, [(xa, sub(xa)), (xb, sub(xb))], k0, BLUE, 1.2, alpha=0.6, dash=[4, 5])
    ctx.save()
    if dug_clip:                                                    # the old surface line is gone where it was dug
        ctx.new_path(); ctx.rectangle(0, 0, 1080, 1920); poly_path(ctx, dug_clip)
        ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); ctx.clip(); ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    polyline(ctx, top, k0, mix(WHITE, BLUE, 0.4), 2.5)
    ctx.restore()

    # the original surface stays as a faint dashed line once the works change it
    if t >= s2:
        polyline(ctx, [(SX0, ns(SX0)), (SX1, ns(SX1))], 1, mix(WHITE, BLUE, 0.5), 1.5,
                 alpha=0.55 * prog(t, s2 + 0.6, 0.6), dash=[10, 8])

    # ---- 2 the dozer blade sweeps the topsoil to the stockpile on the high side
    if s2 <= t < s3:
        xb = strip
        ab = prog(t, s2 + 0.2, 0.3) * gone(t, s2 + 2.4, 0.4)
        if ab > 0 and xb < SX1:
            yb = ns(xb)
            pts = [(xb - 8, yb + TS), (xb - 8, yb - 34), (xb + 14, yb - 40), (xb + 6, yb + TS)]
            fill_poly(ctx, pts, mix(BG, c2, 0.3), 0.92 * ab)
            polyline(ctx, pts + [pts[0]], 1, c2, 3, alpha=ab)
            polyline(ctx, [(xb + 10, yb - 20), (xb + 90, yb - 6)], 1, c2, 5, alpha=ab)
    ksp = prog(t, s2 + 0.8, 1.6) if t >= s2 else 0.0                # stockpile grows ...
    ksp *= 1 - 0.55 * prog(t, s8 + 0.3, 1.8)                        # ... and shrinks when it goes back on
    if ksp > 0:
        h = 58 * ksp
        mound = [(66, ns(66)), (98 - 10 * ksp, ns(98) - h), (104 + 10 * ksp, ns(104) - h), (136, ns(136))]
        fill_poly(ctx, mound, mix(BG, BLUE, 0.22), 0.95)
        ctx.save(); ctx.new_path(); poly_path(ctx, mound); ctx.clip(); draw_gravel(ctx, SP_PTS, BLUE, 0.5); ctx.restore()
        polyline(ctx, mound, 1, c2 if t < s3 else dim, 2.5)

    # ---- 3 the cut: excavator works the face down in passes; arrow carries the soil across
    if kc > 0:
        polyline(ctx, [CB, (PX0, PAD), (XO, PAD)], 1, c3 if t < s4 else dim, 2.5, alpha=0.35 + 0.65 * kc, dash=None if kc >= 1 else [8, 6])
    if s3 <= t < s4:
        ae = prog(t, s3 + 0.1, 0.3) * gone(t, s3 + 2.9, 0.4)
        sw = 0.5 + 0.5 * math.sin((t - s3) * 5)
        ex = CB[0] + 30 + (XO - CB[0] - 60) * (0.5 + 0.5 * math.sin((t - s3) * 2.6))
        excavator(ctx, ex, min(ycut, sub(ex)) + 2, c3, ae, sw)
    arrow(ctx, [(360, 640), (500, 560), (640, 572), (700, 660)], prog(t, s3 + 1.6, 0.9), c3,
          a=gone(t, s4 + 0.4, 0.4) if t >= s3 else 0)
    label(ctx, clamp((t - s3 - 1.0) / 0.7), c3, (400, PAD - 4), (150, 1150), "CUT TO LEVEL", a=gone(t, s4 + 0.2))
    label(ctx, clamp((t - s3 - 2.3) / 0.7), c3, (640, 572), (930, 470), "CARRIED ACROSS", anchor="r",
          a=gone(t, s4 + 0.2))

    # ---- 4-6 the fill, one layer at a time (each spread left to right, then rolled)
    def layer_times(i):
        """(spread start, roll start) per layer."""
        return [(s4 + 0.3, s5 + 0.3), (s5 + 2.4, s5 + 3.4), (s6 + 1.6, s6 + 2.5), (s6 + 2.2, s6 + 3.0)][i]

    for i in range(NL):
        ts, tr = layer_times(i)
        kl = prog(t, ts, 1.0)
        if kl <= 0: continue
        pts = layer_pts(i)
        xl, xr = min(p[0] for p in pts), max(p[0] for p in pts)
        step = 4 if i == 0 else (5 if i == 1 else 6)
        cl = tl.col(step, t) if t < tl.step_end(step) + 0.6 else WHITE
        ctx.save(); ctx.new_path(); ctx.rectangle(xl - 2, 0, (xr - xl + 4) * kl, 2000); ctx.clip()
        fill_poly(ctx, pts, mix(BG, WHITE, 0.08), 0.96)
        ctx.save(); ctx.new_path(); poly_path(ctx, pts); ctx.clip(); draw_gravel(ctx, FILL_PTS, BLUE, 0.5); ctx.restore()
        rolled = prog(t, tr + 0.3, 1.2)
        polyline(ctx, pts + [pts[0]], 1, mix(mix(cl, dim, 0.3 * rolled if t >= r0 else 0), ORANGE, hot), 2.5)
        ctx.restore()
    # roller passes: layer 1 in step 5, layer 2 at the end of step 5, layers 3-4 in step 6
    for i, (t0, d) in enumerate([(s5 + 0.4, 1.8), (s5 + 3.4, 1.0), (s6 + 2.9, 0.9)]):
        if not (s5 <= t < s7): continue
        lv = [LV[1], LV[2], LV[4]][i]
        xa, xb = sub_x(lv) + 20, bat_x(lv) - 40
        kr = clamp((t - t0) / d)
        ar = prog(t, t0 - 0.2, 0.2) * gone(t, t0 + d, 0.25)
        if ar > 0:
            roller(ctx, xa + (xb - xa) * (0.5 - 0.5 * math.cos(kr * math.pi * 2)) if i == 0 else xa + (xb - xa) * kr,
                   lv, c5 if i < 2 else c6, ar)
    label(ctx, clamp((t - s4 - 1.2) / 0.7), c4, ((sub_x(LV[0] - 20) + bat_x(LV[0] - 20)) / 2 - 30, LV[0] - 20),
          (930, 1150), "THIN LAYER", anchor="r", a=gone(t, s5 + 0.2))
    label(ctx, clamp((t - s5 - 1.0) / 0.7), c5, (sub_x(LV[1]) + 120, LV[1] - 46), (930, 600), "ROLLED", anchor="r",
          a=gone(t, s6 + 0.2))
    label(ctx, clamp((t - s5 - 2.6) / 0.7), c5, (sub_x(LV[2] + 14) + 40, LV[2] + 14), (150, 1150), "NEXT LAYER",
          a=gone(t, s6 + 0.2))

    # ---- 6 test on the layer, a pass stamp, then the last layers to pad level
    gx, gy = sub_x(LV[2]) + 110, LV[2]
    ag = prog(t, s6 + 0.2, 0.4) * gone(t, s6 + 2.2, 0.3) if t >= s6 else 0
    gauge(ctx, gx, gy, c6, ag)
    if t >= s6:
        kp = prog(t, s6 + 0.9, 0.4)
        ap = kp * gone(t, s6 + 2.2, 0.3)
        if ap > 0:
            ctx.set_source_rgba(*BG, 0.9 * ap); ctx.rectangle(gx - 60, gy - 132, 120, 44); ctx.fill()
            polyline(ctx, rect_pts(gx - 60, gy - 132, gx + 60, gy - 88), 1, c6, 2.5, alpha=ap)
            text(ctx, "PASS", gx, gy - 99, 30, c6, alpha=ap, bold=True, anchor="c", spacing=2)
    label(ctx, clamp((t - s6 - 0.5) / 0.7), c6, (gx + 26, gy - 20), (930, 600), "COMPACTION TEST", anchor="r",
          a=gone(t, s6 + 2.3))
    label(ctx, clamp((t - s6 - 2.6) / 0.7), c6, (sub_x(LV[3]) + 160, (LV[3] + LV[4]) / 2), (150, 1150),
          "CONTROLLED FILL", a=gone(t, s7 + 0.2))

    # ---- 7 batters trimmed and highlighted
    kb = prog(t, s7 + 0.3, 0.8) if t >= s7 else 0.0
    if kb > 0:
        cb = c7 if t < s8 + 0.6 else dim
        polyline(ctx, [CB, (PX0, PAD)], kb, mix(cb, ORANGE, hot), 4.5)
        polyline(ctx, [(PX1, PAD), FT], kb, mix(cb, ORANGE, hot), 4.5)
    mc = ((CB[0] + PX0) / 2, (CB[1] + PAD) / 2)
    mf = ((PX1 + FT[0]) / 2, (PAD + FT[1]) / 2)
    label(ctx, clamp((t - s7 - 1.0) / 0.7), c7, mc, (150, 480), "CUT BATTER", a=gone(t, s8 + 0.2))
    label(ctx, clamp((t - s7 - 1.8) / 0.7), c7, mf, (930, 600), "FILL BATTER", anchor="r", a=gone(t, s8 + 0.2))

    # ---- 8 topsoil back on the batters, seeded; the pad stays clear for the slab
    kt = prog(t, s8 + 0.4, 1.4) if t >= s8 else 0.0
    if kt > 0:
        for (pa, pb) in ((CB, (PX0, PAD)), ((PX1, PAD), FT)):
            pe = (pa[0] + (pb[0] - pa[0]) * kt, pa[1] + (pb[1] - pa[1]) * kt)
            # a thin band on the batter's face (outside the batter: up-right of the cut, up-right of the fill)
            band = [pa, pe, (pe[0] + 10, pe[1] - 10), (pa[0] + 10, pa[1] - 10)]
            fill_poly(ctx, band, mix(BG, BLUE, 0.3), 0.95)
            polyline(ctx, [(pa[0] + 10, pa[1] - 10), (pe[0] + 10, pe[1] - 10)], 1, c8 if t < r0 else dim, 2.5)
        kg = prog(t, s8 + 1.6, 1.2)
        grass(ctx, [(CB[0] + 10, CB[1] - 10), (PX0 + 10, PAD - 10)], c8 if t < r0 else dim, 0.9, kg, every=24)
        grass(ctx, [(PX1 + 10, PAD - 10), (FT[0] + 10, FT[1] - 10)], c8 if t < r0 else dim, 0.9, kg, every=24)
    label(ctx, clamp((t - s8 - 1.2) / 0.7), c8, (mf[0] + 14, mf[1] - 24), (930, 600), "TOPSOIL + SEED", anchor="r",
          a=gone(t, r0 + 0.1))
    kpd = prog(t, s8 + 2.0, 0.5) * gone(t, r0 + 0.1, 0.4) if t >= s8 else 0
    if kpd > 0:
        ctx.set_source_rgba(*BG, 0.9 * kpd); ctx.rectangle(420, 640, 260, 38); ctx.fill()
        text(ctx, "READY FOR SLAB", 550, 668, 26, c8, alpha=kpd, bold=True, anchor="c", spacing=1)
        polyline(ctx, [(550, 680), (550, PAD - 4)], 1, c8, 2, alpha=kpd)

    # ---- 1 set-out: pegs at the batter top and toe, the pad level dashed across
    kpl = prog(t, s1 + 0.6, 1.2)
    if kpl > 0:
        ap = 1 - 0.5 * prog(t, s2, 0.6)
        polyline(ctx, [(CB[0] - 30, PAD), (FT[0] + 30, PAD)], kpl, c1 if t < s2 else dim, 2, alpha=ap if t < s3 else 0.25,
                 dash=[14, 10])
    for j, (px, py) in enumerate([CB, FT]):
        kpg = prog(t, s1 + 1.4 + 0.4 * j, 0.4)
        peg(ctx, px, ns(px) if t < s2 else ground_top(px, strip), c1 if t < s2 else dim, kpg * gone(t, s7 + 0.4, 0.4))
    label(ctx, clamp((t - s1 - 0.8) / 0.7), c1, (330, ns(330)), (150, 480), "NATURAL SURFACE", a=gone(t, s2 + 0.2))
    label(ctx, clamp((t - s1 - 1.8) / 0.7), c1, (690, PAD), (930, 600), "PAD LEVEL", anchor="r", a=gone(t, s2 + 0.2))
    # step 2 labels
    label(ctx, clamp((t - s2 - 1.0) / 0.7), c2, (700, ns(700) + 10), (930, 600), "TOPSOIL STRIPPED", anchor="r",
          a=gone(t, s3 + 0.2))
    label(ctx, clamp((t - s2 - 2.0) / 0.7), c2, (110, ns(104) - 40), (210, 470), "STOCKPILE", a=gone(t, s3 + 0.2))

    # ---- result: the cut and fill zones named, the punchline over the pad
    if t >= r0:
        ka = prog(t, r0 + 0.3, 0.5) * gone(t, tl.end0 - 0.6, 0.5)
        if ka > 0:
            for word, x, y in (("CUT", 370, PAD - 14), ("FILL", (XO + PX1 + FT[0]) / 3 + 10, (LV[2] + LV[3]) / 2 + 2)):
                ctx.set_source_rgba(*BG, 0.88 * ka); ctx.rectangle(x - 40, y - 24, 80, 32); ctx.fill()
                text(ctx, word, x, y, 26, ORANGE, alpha=ka, bold=True, anchor="c", spacing=2)
        pt = prog(t, r0 + 0.6, 0.5)
        if pt > 0:
            ctx.set_source_rgba(*BG, 0.9 * pt); ctx.rectangle(290, 480, 500, 54); ctx.fill()
            text(ctx, "HALF CUT, HALF FILL.", 540, 520, 38, ORANGE, alpha=pt, bold=True, anchor="c")


# ---------------------------------------------------------------- 3D model (mm)
def model3d():
    """A block of ground across the slope, cut square at the front so the section shows: the natural ground cut
    down on the high side, the fill built up in four layers on the low side, set-out pegs, and topsoil back on the
    batters. Each fill pass is its own build order, so the replay and the exploded view show the layers."""
    from engine.three_d import Part, box
    Z0, Z1 = -3600, 3600
    YB = -4600                             # underside of the ground block

    def P(x, y): return ((x - 540) * 15.0, (PAD - y) * 20.0)     # widths squeezed (NTS) so it fits the frame

    def prism(pts, order, kind, z0=Z0, z1=Z1):
        """A shape in the section (4 points: bottom left, bottom right, top right, top left), extruded along z."""
        q = [P(*p) for p in pts]
        return Part([(x, y, z0) for x, y in q] + [(x, y, z1) for x, y in q], order, kind)

    parts = []
    g_ = box(-7800, 7800, YB - 250, YB, Z0 - 400, Z1 + 400, 0, "ground"); g_.base = True; parts.append(g_)
    yb = PAD - YB / 20.0                   # px height of the block's underside
    # natural ground left after the works, as vertical slices under its top line
    # (one slice per drawing feature, so the front face carries no extra seams)
    knots = [(X0, ns(X0)), CB, (PX0, PAD), (XO, PAD), FT, (X1, ns(X1))]
    for (xa, ya), (xb, yb_) in zip(knots, knots[1:]):
        if xb - xa < 2: continue
        parts.append(prism([(xa, yb), (xb, yb), (xb, yb_), (xa, ya)], 0, "ground"))
    # 1 set-out pegs at the batter top and toe (a pair, front and back)
    for (px, py) in (CB, FT):
        x, y = P(px, py)
        for z in (Z0 + 900, Z1 - 900):
            parts.append(box(x - 45, x + 45, y - 100, y + 900, z - 45, z + 45, 1, "timber"))
    # 4-6 the fill layers
    for i in range(NL):
        parts.append(prism(layer_pts(i), 4 if i == 0 else (5 if i == 1 else 6), "sand"))
    # 8 topsoil back on the batters (a thin skin on each face)
    for (pa, pb) in ((CB, (PX0, PAD)), ((PX1, PAD), FT)):
        lo, hi = (pb, pa) if pb[1] > pa[1] else (pa, pb)
        parts.append(prism([lo, (lo[0] + 9, lo[1] - 9), (hi[0] + 9, hi[1] - 9), hi], 8, "ground"))
    cfg = {"target": (0, -600, 0), "yaw": -30, "pitch": 22, "dist": 30000, "scale": 1.6,
           "cy_hook": 1110, "cy_result": 860, "cy_cover": 985, "cover_scale": 0.85}
    return parts, cfg
