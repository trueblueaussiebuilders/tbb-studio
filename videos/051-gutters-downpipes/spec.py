"""051 Gutters and downpipes: fascia on the truss tails, brackets to a string line, the gutter with its front set
lower than the back, sarking and roof sheets into the gutter, eave lining, outlet and downpipe with offset bends,
the stormwater connection, and an overflow test that spills out the front, away from the house (residential)."""
import math
import cairo
from engine.blueprint import *

META = {
    "category": "residential",
    "title": "GUTTERS + DOWNPIPES",
    "subtitle": "RESIDENTIAL  //  TYPICAL AU METHOD",
    "dwg": "051",
    "drawing": "EAVES GUTTER",
    "section_label": "SECTION THROUGH THE EAVE  (NTS)",
    "hook": ["THIS GUTTER", "IS BUILT TO", "OVERFLOW."],
    "hook_sub": "HOW GUTTERS + DOWNPIPES GO ON",
    "cover": ["THIS GUTTER", "IS BUILT TO", "OVERFLOW."],
    "question": "Have you ever watched your gutters overflow? Tell us below.",
    "hook_start": 1.0,                 # frame 0: the finished eave, the gutter glowing
    "hook_hot": [3],                   # hook callout: the gutter
    "hook_tag": "GUTTER",
    "xray": [{"after_step": 4, "upto": 4, "hot": [3], "tag": "GUTTER"},
             {"after_step": 6, "upto": 6, "hot": [6], "tag": "DOWNPIPE"}],
    "steps": [
        ("FASCIA", "The truss ends are cut to a line. The fascia is fixed across them."),
        ("BRACKETS", "Brackets go on the fascia, set to a string line with a slight fall."),
        ("GUTTER", "The gutter clips into the brackets. The front sits lower than the back."),
        ("ROOF SHEETS", "Sarking and roof sheets run past the fascia and finish over the gutter."),
        ("EAVE LINING", "The eave lining closes in the underside of the overhang."),
        ("DOWNPIPE", "An outlet is cut in. The downpipe bends back and runs down the wall."),
        ("STORMWATER", "Below ground, it joins a pipe that runs to the street or a tank."),
        ("OVERFLOW", "In heavy rain it spills over the front, not back into the eave."),
    ],
    "result_line": "SPILLS OUT, NOT IN.",
    "result": "Roof to gutter to downpipe to drain. Any overflow goes away from the house.",
}

# sound cues (engine audio.spec_cues): the gutter clipping into its brackets (step 3)
SFX_CUES = [(3, 0.8, "clack")]

NARRATION = {
    "hook": "This gutter is built to overflow, on purpose.",
    "steps": [
        "First, the truss ends are cut to a straight line. The fascia is fixed across them.",
        "Gutter brackets go onto the fascia. They follow a string line, with a slight fall to the downpipe.",
        "The gutter clips into the brackets. Its front edge sits lower than the back.",
        "Sarking and roof sheets run down past the fascia. Their ends finish over the gutter.",
        "Then the eave lining closes in the underside of the overhang.",
        "An outlet is cut into the gutter. The downpipe bends back to the wall, and runs down it.",
        "Below ground, it joins a stormwater pipe. That pipe runs to the street, or to a tank.",
        "In heavy rain, the gutter can fill up. Then it spills over the front, not back into the eave.",
    ],
    "result": "Roof to gutter, gutter to downpipe, downpipe to drain. And any overflow goes away from the house.",
    "end": "Follow for more.",
}

CAPTION = """This gutter is built to overflow, on purpose 👇 How gutters and downpipes go on.

Typical: on many Australian houses the truss tails are cut to a straight line and the fascia is fixed across them. Gutter brackets go on the fascia along a string line set with a slight fall towards each downpipe outlet, and the gutter clips into them with its front edge set lower than the back. If the gutter ever overflows (a storm, a blocked outlet, leaves), water spills out over the front and away from the house, not back into the eaves and the wall. Slotted gutters, overflow gaps and rain heads are other common overflow measures. Sarking is dressed into the gutter, the roof sheets or tiles finish over it, and the eave lining closes in the overhang. Outlets are cut into the gutter for each downpipe, which often uses offset bends to come back to the wall, is held on with brackets, and connects below ground to the stormwater drain. That drain runs to the street, a tank or another approved point of discharge.
Roof drainage in Australia is covered by the NCC and AS/NZS 3500.3. Gutter size and fall, the number of downpipes and the overflow measures come from the design and the local rainfall.
Typical only. Your engineer's and plumber's design governs.

#gutters #downpipes #roofplumbing #housebuild #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS): section through the eave
TH = math.radians(20)                  # drawn roof pitch
CS, SN, TN = math.cos(TH), math.sin(TH), math.tan(TH)
O = (300, 700)                         # top of the truss top chord at its plumb-cut end
CH = 32                                # top chord depth (square to the slope)
RA = 800                               # top chord length drawn (runs off the right edge)
BH = 16                                # batten height
FAS = (276, 300, 696, 784)             # fascia x0, x1, top, bottom
GUT = [(272, 702), (272, 772), (208, 772), (195, 760), (189, 744), (189, 726)]   # gutter: back top -> front top
BRK = [(276, 712), (276, 778), (206, 778), (191, 764), (183, 744), (183, 722), (189, 717)]   # cradle bracket
SOF = (784, 792)                       # eave lining (y)
BR = (560, 610)                        # brick veneer
FR = (630, 672)                        # wall frame
SLAB = 1100                            # slab top / brick base
GL = 1130                              # outside ground level
X1 = 1040
DPX = 546                              # downpipe centre on the wall
DP = [(240, 772), (240, 812), (DPX, 900), (DPX, 1150)]                        # outlet -> offset -> wall
SW = [(DPX, 1150), (DPX, 1162), (536, 1176), (520, 1182), (64, 1192)]          # sweep bend -> stormwater pipe
WATER = mix(BLUE, WHITE, 0.45)
DIM = mix(WHITE, BLUE, 0.45)

SLAB_PTS = concrete_points(5101, 0, 3, 480, 96, 40)
RAIN = [((137 * i) % 760 + 250, (71 * i) % 400, 0.85 + 0.3 * ((i * 37) % 10) / 10) for i in range(34)]


def P(a, h):
    """Point `a` px along the slope from the truss end, `h` px above the top chord's top face."""
    return (O[0] + a * CS - h * SN, O[1] - a * SN - h * CS)


def chord_top(x): return O[1] - (x - O[0]) * TN
def chord_under(x): return chord_top(x) + CH / CS
def sheet_top(x): return chord_top(x) - (BH + 5) / CS


def fill_poly(ctx, pts, col, alpha):
    ctx.set_source_rgba(*col, alpha); ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.fill()


def shape(ctx, pts, col, a, fill=0.15, w=2.2):
    if a <= 0: return
    fill_poly(ctx, pts, mix(BG, col, fill), 0.95 * a)
    polyline(ctx, pts + [pts[0]], 1, col, w, alpha=a)


def box_(ctx, x0, y0, x1, y1, col, a=1.0, fill=0.12, w=2.2):
    shape(ctx, rect_pts(x0, y0, x1, y1)[:4], col, a, fill, w)


def part_path(pts, p):
    """The first fraction p (by length) of a polyline."""
    segs = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    target, acc, out = sum(segs) * clamp(p), 0.0, [pts[0]]
    for i, L in enumerate(segs):
        if acc + L >= target:
            k = (target - acc) / L if L else 1
            out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k))
            return out
        out.append(pts[i + 1]); acc += L
    return out


def stroke_path(ctx, pts, col, a, w, dash=None, offset=0.0):
    ctx.set_source_rgba(*col, a); ctx.set_line_width(w)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_BUTT)
    ctx.set_dash(dash or [], offset)
    ctx.new_path(); ctx.move_to(*pts[0])
    for q in pts[1:]: ctx.line_to(*q)
    ctx.stroke(); ctx.set_dash([])


def tube(ctx, pts, p, col, a, w=22):
    """A round pipe in section/elevation: outline in `col`, dark inside; draws on along its length with p."""
    if p <= 0 or a <= 0: return
    q = part_path(pts, p)
    if len(q) < 2: return
    stroke_path(ctx, q, col, a, w)
    stroke_path(ctx, q, mix(BG, col, 0.14), a, w - 6)


def flow(ctx, pts, t, a, w=6, speed=90):
    """Water running along a path: light-blue dashes moving towards its end."""
    if a <= 0: return
    stroke_path(ctx, pts, WATER, 0.9 * a, w, dash=[18, 14], offset=-t * speed)


def draw_concrete_rect(ctx, x0, y0, x1, y1, pts, col, a=1.0):
    ctx.set_source_rgba(*mix(BG, WHITE, 0.07), 0.97 * a); ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.fill()
    ctx.save(); ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.clip()
    ctx.translate(x0, y0); draw_concrete(ctx, pts, BLUE, 0.5 * a); ctx.restore()
    polyline(ctx, rect_pts(x0, y0, x1, y1), 1, col, 2.5, alpha=a)


def gutter_fill(ctx, level, a):
    """Water in the gutter up to `level` (y)."""
    if a <= 0 or level >= GUT[1][1]: return
    ctx.save(); ctx.new_path()
    clip = [(189, 700), (272, 700)] + GUT[1:5]
    ctx.move_to(*clip[0])
    for q in clip[1:]: ctx.line_to(*q)
    ctx.close_path(); ctx.clip()
    ctx.set_source_rgba(*WATER, 0.55 * a); ctx.rectangle(180, level, 100, 780 - level); ctx.fill()
    ctx.restore()
    polyline(ctx, [(189, level), (272, level)], 1, WATER, 2, alpha=0.9 * a)


def rain(ctx, t, a):
    """Rain falling onto the roof (clipped to above the sheets)."""
    if a <= 0: return
    for x0, ph, sp in RAIN:
        y = 400 + ((t * 700 * sp + ph * 1.7) % 420)
        x = x0 - (y - 400) * 0.12
        if y + 22 > sheet_top(x) - 4 or x < 300: continue
        polyline(ctx, [(x, y), (x - 3, y + 22)], 1, WATER, 2.5, alpha=0.8 * a)


# ---------------------------------------------------------------- inset: the brackets seen along the fascia
def inset_fall(ctx, t, tl, k):
    a = detail_open(ctx, k, (96, 830, 520, 1080), src=None, title="ALONG THE FASCIA", tag="")
    if not a: return
    s2 = tl.s(2)
    line = lambda x: 922 + (x - 120) * 0.075                       # string line with its fall (exaggerated)
    box_(ctx, 116, 960, 504, 1004, DIM, 1.0, fill=0.12)              # fascia, seen face on
    text(ctx, "FASCIA", 270, 997, 20, DIM, bold=True)
    ks = prog(t, s2 + 0.3, 0.7)
    polyline(ctx, [(116, line(116)), (504, line(504))], ks, ORANGE, 2, dash=[8, 6])
    text(ctx, "STRING LINE", 116, 900, 22, ORANGE, alpha=ks, bold=True)
    for i, x in enumerate((160, 245, 330, 415)):
        kb = prog(t, s2 + 0.8 + 0.22 * i, 0.3)
        if kb <= 0: continue
        y0 = line(x) + 3
        polyline(ctx, [(x - 8, y0), (x + 8, y0)], kb, WHITE, 3)
        polyline(ctx, [(x, y0), (x, 972)], kb, WHITE, 4)
    kd = prog(t, s2 + 1.7, 0.5)
    if kd > 0:                                                       # the outlet / downpipe at the low end
        box_(ctx, 470, line(480) + 6, 492, 1075, WHITE, kd, fill=0.12, w=2)
        polyline(ctx, [(170, 1028), (430, 1048)], kd, ORANGE, 3)
        fill_poly(ctx, [(448, 1050), (428, 1038), (426, 1058)], ORANGE, kd)
        text(ctx, "FALL TO DOWNPIPE", 130, 1070, 22, ORANGE, alpha=kd, bold=True)
    detail_close(ctx, a)


# ---------------------------------------------------------------- drawing
def draw_section(ctx, t, tl):
    s = [None] + [tl.s(i) for i in range(1, 9)]
    s1, s2, s3, s4, s5, s6, s7, s8 = s[1:]
    r0 = tl.res0
    k0 = prog(t, s1 - 0.3, 0.5)
    if k0 <= 0: return
    c1, c2, c3, c4 = tl.col(1, t), tl.col(2, t), tl.col(3, t), tl.col(4, t)
    c5, c6, c7, c8 = tl.col(5, t), tl.col(6, t), tl.col(7, t), tl.col(8, t)
    hot = prog(t, r0 + 0.3, 0.5) * gone(t, tl.end0 - 0.6, 0.5) if t >= r0 else 0.0

    # ---- existing: ground, slab, brick veneer, wall frame, truss, ceiling
    ctx.save(); ctx.new_path(); ctx.rectangle(64, GL, BR[0] - 4 - 64, 1210 - GL); ctx.clip()
    earth_hatch(ctx, 64, GL, BR[0], 1210, BLUE, 0.26 * k0); ctx.restore()
    polyline(ctx, [(64, GL), (BR[0] - 4, GL)], k0, DIM, 2.5)
    draw_concrete_rect(ctx, BR[0] - 4, SLAB, X1, SLAB + 50, SLAB_PTS, DIM, k0)
    draw_concrete_rect(ctx, BR[0] - 4, SLAB + 50, 660, 1200, SLAB_PTS, DIM, k0)
    box_(ctx, BR[0], SOF[1], BR[1], SLAB, DIM, k0, fill=0.1)                            # brick veneer
    for y in range(SOF[1] + 26, SLAB, 26):                                            # brick courses
        polyline(ctx, [(BR[0], y), (BR[1], y)], k0, DIM, 1, alpha=0.5)
    box_(ctx, FR[0], 670, FR[1], SLAB - 20, DIM, k0, fill=0.06)                         # stud
    box_(ctx, FR[0], 1080, FR[1], SLAB, DIM, k0, fill=0.15)                             # bottom plate
    box_(ctx, FR[0], 640, FR[1], 655, DIM, k0, fill=0.15)                               # top plates
    box_(ctx, FR[0], 655, FR[1], 670, DIM, k0, fill=0.15)
    box_(ctx, 640, 612, X1, 640, DIM, k0, fill=0.08)                                    # bottom chord
    box_(ctx, FR[1], 640, X1, 648, DIM, k0, fill=0.2, w=1.6)                            # ceiling lining
    shape(ctx, [O, P(RA, 0), P(RA, -CH), (O[0], O[1] + CH / CS)], DIM, k0, fill=0.1)   # top chord (plumb cut)
    shape(ctx, [(852, 612), (868, 612), (868, chord_under(868)), (852, chord_under(852))], DIM, k0, fill=0.08, w=1.8)
    shape(ctx, [(880, 612), (900, 612), (1012, chord_under(1012) + 6), (994, chord_under(994) + 6)], DIM, k0,
          fill=0.08, w=1.8)
    box_(ctx, 628, 606, 668, 640, DIM, k0, fill=0.25, w=1.6)                            # heel nail plate

    # ---- 1 truss tails cut to a line (saw tick), fascia fixed across them
    kc = prog(t, s1 + 0.2, 0.5) * gone(t, s1 + 1.2, 0.4)
    if kc > 0:
        polyline(ctx, [(O[0], O[1] - 30), (O[0], O[1] + 60)], 1, c1, 2, alpha=kc, dash=[6, 5])
    kf = prog(t, s1 + 0.6, 0.6)
    box_(ctx, FAS[0], FAS[2] - 40 * (1 - kf), FAS[1], FAS[3] - 40 * (1 - kf), c1, kf, fill=0.25)
    label(ctx, clamp((t - s1 - 1.2) / 0.7), c1, (288, 750), (110, 660), "FASCIA", a=gone(t, s2 + 0.2))
    label(ctx, clamp((t - s1 - 2.0) / 0.7), c1, (O[0] + 24, O[1] + 4), (110, 500), "TRUSS TAILS CUT TO A LINE",
          a=gone(t, s2 + 0.2))

    # ---- 2 brackets on the fascia (cradles), set to a string line (inset)
    kb = prog(t, s2 + 0.3, 0.6)
    cb = c2 if t < r0 else mix(WHITE, BLUE, 0.3)
    polyline(ctx, BRK, kb, cb, 3)
    label(ctx, clamp((t - s2 - 0.9) / 0.7), c2, (183, 744), (110, 600), "GUTTER BRACKETS", a=gone(t, s3 + 0.2))
    inset_fall(ctx, t, tl, prog(t, s2 + 0.2, 0.6) * gone(t, s3 - 0.45, 0.45))

    # ---- 3 the gutter drops into the brackets; its front sits lower than the back
    kg = prog(t, s3 + 0.2, 0.6)
    if kg > 0:
        cg = mix(c3, ORANGE, hot)
        dy = -60 * (1 - kg)
        gp = [(x, y + dy) for x, y in GUT]
        fill_poly(ctx, gp + [(gp[-1][0], gp[0][1])], mix(BG, cg, 0.12), 0.9 * kg)
        polyline(ctx, gp, 1, cg, 3.5, alpha=kg)
        dot(ctx, 186, 724 + dy, 5, cg, kg)                                              # front bead
    kl = prog(t, s3 + 1.2, 0.5) * gone(t, s4 + 0.2, 0.5)
    if kl > 0:                                                                         # back vs front heights
        polyline(ctx, [(272, 702), (140, 702)], 1, c3, 1.5, alpha=kl, dash=[6, 5])
        polyline(ctx, [(189, 726), (140, 726)], 1, c3, 1.5, alpha=kl, dash=[6, 5])
    label(ctx, clamp((t - s3 - 0.9) / 0.7), c3, (232, 772), (110, 600), "GUTTER", a=gone(t, s4 + 0.2))
    label(ctx, clamp((t - s3 - 1.6) / 0.7), c3, (150, 714), (110, 860), "FRONT SITS LOWER", a=gone(t, s4 + 0.2))

    # ---- 4 sarking into the gutter, battens, roof sheets finishing over the gutter
    ksk = prog(t, s4 + 0.2, 1.0)
    if ksk > 0:
        sk = [P(RA, 2), P(0, 2), (262, 712), (252, 738)][::-1]
        polyline(ctx, sk[::-1], ksk, c4 if t < s5 else mix(WHITE, BLUE, 0.55), 3)
    for i, a_ in enumerate((40, 170, 300, 430, 560, 690)):
        kbt = prog(t, s4 + 0.6 + 0.1 * i, 0.3)
        if kbt <= 0: continue
        shape(ctx, [P(a_, 3), P(a_ + 26, 3), P(a_ + 26, BH), P(a_, BH)], c4 if t < s5 else WHITE, kbt, fill=0.25, w=2)
    ksh = prog(t, s4 + 1.2, 1.0)
    if ksh > 0:
        cs_ = c4 if t < s5 else WHITE
        sh = [P(RA, BH + 3), P(-40, BH + 3)]
        sh = [sh[0], (sh[0][0] + (sh[1][0] - sh[0][0]) * ksh, sh[0][1] + (sh[1][1] - sh[0][1]) * ksh)]
        polyline(ctx, sh, 1, cs_, 4)
        polyline(ctx, [P(RA, BH + 12), P(RA - (RA + 40) * ksh, BH + 12)], 1, cs_, 1.5, alpha=0.6)   # rib line
        if ksh >= 1:
            e = P(-40, BH + 3)
            polyline(ctx, [e, (e[0] - 1, e[1] + 10)], 1, cs_, 3)                         # drip edge
    label(ctx, clamp((t - s4 - 1.1) / 0.7), c4, P(250, BH + 4), (110, 450), "ROOF SHEETS", a=gone(t, s5 + 0.2))
    label(ctx, clamp((t - s4 - 1.8) / 0.7), c4, (257, 728), (110, 860), "SARKING INTO GUTTER", a=gone(t, s5 + 0.2))

    # ---- 5 trimmers hung off the truss, eave lining under them
    for i, x in enumerate((400, 500)):
        kt = prog(t, s5 + 0.2 + 0.2 * i, 0.4)
        if kt <= 0: continue
        yt = chord_under(x + 7)
        box_(ctx, x, yt, x + 14, yt + (SOF[0] - yt) * kt, c5 if t < s6 else DIM, 1.0, fill=0.1, w=1.8)
    kso = prog(t, s5 + 0.7, 0.7)
    if kso > 0:
        box_(ctx, FAS[1], SOF[0], FAS[1] + (BR[0] - FAS[1]) * kso, SOF[1], c5 if t < s6 else WHITE, 1.0, fill=0.3, w=2)
    label(ctx, clamp((t - s5 - 1.0) / 0.7), c5, (330, 790), (110, 840), "EAVE LINING", a=gone(t, s6 + 0.2))
    label(ctx, clamp((t - s5 - 1.8) / 0.7), c5, (507, 762), (110, 1000), "TRIMMERS", a=gone(t, s6 + 0.2))

    # ---- 6 outlet, offset bends back to the wall, downpipe down the wall with brackets
    cd = mix(c6 if t < r0 else WHITE, ORANGE, 0.0)
    kd = prog(t, s6 + 0.2, 1.8)
    tube(ctx, DP, kd, cd, 1.0)
    if kd > 0:
        box_(ctx, 226, 768, 254, 778, cd, 1.0, fill=0.3, w=2)                             # outlet (pop)
    for j, y in enumerate((960, 1060)):
        kcl = prog(t, s6 + 1.9 + 0.2 * j, 0.3)
        if kcl > 0:
            polyline(ctx, [(DPX - 13, y), (BR[0], y)], kcl, cd, 4)
    label(ctx, clamp((t - s6 - 0.6) / 0.7), c6, (229, 795), (100, 830), "OUTLET", a=gone(t, s7 + 0.2))
    label(ctx, clamp((t - s6 - 1.3) / 0.7), c6, (400, 858), (110, 940), "OFFSET BENDS", a=gone(t, s7 + 0.2))
    label(ctx, clamp((t - s6 - 2.1) / 0.7), c6, (DPX - 11, 1030), (110, 1030), "DOWNPIPE", a=gone(t, s7 + 0.2))

    # ---- 7 sweep bend into the stormwater pipe, running to the street or a tank
    ksw = prog(t, s7 + 0.2, 1.6)
    tube(ctx, SW, ksw, c7 if t < r0 else WHITE, 1.0, w=24)
    kar = prog(t, s7 + 1.6, 0.4) * gone(t, s8, 0.4)
    if kar > 0:
        fill_poly(ctx, [(70, 1192), (92, 1180), (92, 1204)], c7, kar)
    label(ctx, clamp((t - s7 - 1.0) / 0.7), c7, (420, 1187), (330, 1010), "STORMWATER", a=gone(t, s8 + 0.2))
    label(ctx, clamp((t - s7 - 1.8) / 0.7), c7, (100, 1191), (110, 1070), "TO STREET OR TANK", a=gone(t, s8 + 0.2))

    # ---- 8 overflow test: heavy rain, the gutter fills and spills over the front, never back into the eave
    if s8 <= t < r0:
        kw = prog(t, s8 + 0.1, 0.4) * gone(t, r0 - 0.5, 0.35)
        rain(ctx, t, kw)
        flow(ctx, [P(RA, BH + 9), P(-36, BH + 9)], t, kw * prog(t, s8 + 0.4, 0.4), w=4)
        lvl = 772 - 48 * prog(t, s8 + 0.6, 1.2)
        gutter_fill(ctx, max(lvl, 725), kw)
        ksp = prog(t, s8 + 1.7, 0.9)
        if ksp > 0 and kw > 0:                                                          # spill over the front lip
            st = [(186, 722), (166, 736), (146, 770), (132, 840), (124, 960), (120, 1126)]
            q = part_path(st, ksp)
            stroke_path(ctx, q, WATER, 0.85 * kw, 9)
            if ksp >= 1:
                for dx in (-22, -10, 10, 22):                                           # splash at the ground
                    polyline(ctx, [(120, 1126), (120 + dx, 1112 - abs(dx) * 0.3)], 1, WATER, 2, alpha=0.8 * kw)
        kx = prog(t, s8 + 2.2, 0.5) * gone(t, r0 - 0.5, 0.35)
        if kx > 0:                                                                      # NOT back into the eave
            polyline(ctx, [(268, 708), (292, 690), (318, 704), (330, 732)], 1, c8, 2.5, alpha=kx, dash=[6, 5])
            fill_poly(ctx, [(333, 744), (322, 728), (338, 726)], c8, kx)
            polyline(ctx, [(296, 696), (322, 724)], 1, c8, 4, alpha=kx)
            polyline(ctx, [(322, 696), (296, 724)], 1, c8, 4, alpha=kx)
    label(ctx, clamp((t - s8 - 0.6) / 0.7), c8, (370, 505), (110, 450), "HEAVY RAIN", a=gone(t, r0 - 0.3))
    label(ctx, clamp((t - s8 - 1.9) / 0.7), c8, (128, 900), (180, 990), "SPILLS OUT FRONT", a=gone(t, r0 - 0.3))
    label(ctx, clamp((t - s8 - 2.6) / 0.7), c8, (309, 710), (110, 560), "NOT INTO THE EAVE", a=gone(t, r0 - 0.3))

    # ---- result: water runs roof -> gutter -> downpipe -> drain, the punchline at the top
    if t >= r0:
        kr = prog(t, r0 + 0.2, 0.5) * gone(t, tl.end0 - 0.4, 0.4)
        rain(ctx, t, kr)
        flow(ctx, [P(RA, BH + 9), P(-36, BH + 9)], t, kr, w=4)
        gutter_fill(ctx, 760, kr)
        flow(ctx, DP, t, kr, w=6)
        flow(ctx, SW, t, kr, w=6)
        pt = prog(t, r0 + 0.6, 0.5)
        if pt > 0:
            ctx.set_source_rgba(*BG, 0.9 * pt); ctx.rectangle(130, 420, 470, 54); ctx.fill()
            text(ctx, "SPILLS OUT, NOT IN.", 365, 460, 38, ORANGE, alpha=pt, bold=True, anchor="c")


# ---------------------------------------------------------------- 3D model (mm)
def model3d():
    """A length of eave on a brick veneer house: slab, brick, trusses, fascia, gutter brackets, the gutter (front set
    low), sarking, battens and ribbed roof sheets, the eave lining, a downpipe with offset bends to the wall, and the
    stormwater pipe in an open trench running off to the street."""
    from engine.three_d import box, member, pipe
    P3 = []
    th = math.radians(22.5)
    tn = math.tan(th)
    ZL = 3600                              # length of eave shown (z)
    E = -600                               # truss tail (plumb cut), 600 out from the brick face (x = 0)
    def ytc(x): return 2850 + (x - 150) * tn          # top chord top surface
    YE = ytc(E)                            # ~2540
    YG = YE - 145                          # gutter sole
    YFR = YE - 75                          # gutter front top (back top is YE - 15)
    YS = YE - 210                          # eave lining (fascia bottom)
    ZD = 2400                              # downpipe position along the eave
    XR = 1700                              # roof drawn to here
    # ground with an open trench for the stormwater pipe, house slab
    for zz in ((-600, ZD - 300), (ZD + 300, ZL + 600)):
        g = box(-1800, XR + 300, -400, 0, zz[0], zz[1], 0, "ground"); g.base = True; P3.append(g)
    g = box(0, XR + 300, -400, 0, ZD - 300, ZD + 300, 0, "ground"); g.base = True; P3.append(g)
    g = box(-1800, 0, -400, -370, ZD - 300, ZD + 300, 0, "ground"); g.base = True; P3.append(g)
    P3.append(box(-10, XR + 300, -300, 150, -300, ZL + 300, 0, "concrete"))
    # brick veneer (stops under the eave lining)
    P3.append(box(0, 110, 150, YS - 20, -200, ZL + 200, 0, "brick"))
    # trusses: top chord to the plumb-cut tail, bottom chord, one web
    for z in range(0, ZL + 1, 600):
        zz = min(max(z, 18), ZL - 18)
        P3.append(member((E, YE - 49), (XR, ytc(XR) - 49), 90, zz - 18, zz + 18, 0, "timber"))
        P3.append(member((200, 2745), (XR, 2745), 90, zz - 18, zz + 18, 0, "timber"))
        P3.append(member((1200, 2790), (1200, ytc(1200) - 90), 70, zz - 18, zz + 18, 0, "timber"))
    # 1 fascia
    P3.append(box(E - 25, E, YS, YE + 5, -150, ZL + 150, 1, "steel"))
    # 2 gutter brackets (cradles under the gutter)
    for z in range(300, ZL, 900):
        P3.append(box(E - 195, E - 25, YG - 14, YG, z - 15, z + 15, 2, "steel"))
        P3.append(box(E - 197, E - 185, YG - 14, YFR + 5, z - 15, z + 15, 2, "steel"))
    # 3 gutter: back, sole, front (set lower than the back), bead, stop ends
    P3.append(box(E - 37, E - 25, YG, YE - 15, -150, ZL + 150, 3, "steel"))
    P3.append(box(E - 183, E - 25, YG, YG + 12, -150, ZL + 150, 3, "steel"))
    P3.append(box(E - 185, E - 173, YG, YFR, -150, ZL + 150, 3, "steel"))
    P3.append(box(E - 197, E - 173, YFR - 10, YFR + 6, -150, ZL + 150, 3, "steel"))
    for z0 in (-162, ZL + 150):
        P3.append(box(E - 185, E - 25, YG, YFR, z0, z0 + 12, 3, "steel"))
    # 4 sarking, battens, roof sheets (a thin sheet with ribs down the slope), ending over the gutter
    def S(x, h): return (x, ytc(x) + h)
    P3.append(member(S(E, 3), S(XR, 3), 6, -150, ZL + 150, 4, "membrane"))
    for x in range(E + 150, XR, 700):
        P3.append(member(S(x, 22), S(x + 60, 22), 40, -150, ZL + 150, 4, "timber"))
    xo = E - 90                                        # sheet overhang into the gutter
    P3.append(member((xo, ytc(xo) + 50), S(XR, 50), 8, -150, ZL + 150, 4, "steel"))
    for z in range(-90, ZL + 150, 190):
        P3.append(member((xo, ytc(xo) + 66), S(XR, 66), 28, z, z + 34, 4, "steel"))
    # 5 eave lining
    P3.append(box(E, 0, YS - 8, YS, -150, ZL + 150, 5, "board"))
    # 6 outlet + downpipe: offset bends back to the wall, down the wall, brackets
    xg = E - 100
    P3 += pipe((xg, YG + 10, ZD), (xg, YG - 200, ZD), 45, 6, "steel", sides=10)
    P3 += pipe((xg, YG - 200, ZD), (-55, YG - 650, ZD), 45, 6, "steel", sides=10)
    P3 += pipe((-55, YG - 650, ZD), (-55, -230, ZD), 45, 6, "steel", sides=10)
    for y in (1400, 450):
        P3.append(box(-110, 0, y - 25, y + 25, ZD - 60, ZD + 60, 6, "steel"))
    # 7 stormwater pipe in the trench, running out to the street
    P3 += pipe((-55, -230, ZD), (-120, -300, ZD), 55, 7, "pipe", sides=10)
    P3 += pipe((-120, -300, ZD), (-1800, -320, ZD), 55, 7, "pipe", sides=10)
    cfg = {"target": (-250, 1900, ZL / 2), "yaw": 42, "pitch": 14, "dist": 16000, "scale": 2.45,
           "cy_hook": 1066, "cy_result": 830, "cy_cover": 985, "cover_scale": 0.85}
    return P3, cfg
