"""052 Footbridge lift: bored piles and piers each side of the road, bearings, the steel truss bolted together beside
the road on temporary stands, deck, screens and roof fitted near the ground, the road closed for the night, a mobile
crane on steel mats, the span lifted and swung over the road, landed on its bearings, then stairs and lighting
(infrastructure)."""
import math
import cairo
from engine.blueprint import *

META = {
    "category": "infrastructure",
    "title": "FOOTBRIDGE LIFT",
    "subtitle": "INFRASTRUCTURE  //  TYPICAL AU METHOD",
    "dwg": "052",
    "drawing": "STEEL FOOTBRIDGE",
    "section_label": "ELEVATION ACROSS THE ROAD  (NTS)",
    "hook": ["THIS BRIDGE", "WAS BUILT", "BESIDE THE ROAD."],
    "hook_sub": "HOW A FOOTBRIDGE IS LIFTED IN",
    "cover": ["THIS BRIDGE", "WAS BUILT", "BESIDE THE ROAD."],
    "question": "Have you ever seen a bridge lifted in at night? Tell us below.",
    "focus": {3: (540, 805, 1.0), 4: (540, 805, 1.0)},   # the insets span the top band
    "hook_start": 1.0,                 # frame 0: the finished footbridge, the truss glowing
    "hook_hot": [3],                   # hook callout: the steel truss
    "hook_tag": "STEEL TRUSS",
    "xray": [{"after_step": 2, "upto": 2, "hot": [2], "tag": "PIERS"},
             {"after_step": 7, "upto": 7, "hot": [3, 4], "tag": "LIFTED IN"}],
    "steps": [
        ("BORED PILES", "Piles are drilled and filled with concrete, each side of the road."),
        ("PIERS", "Concrete piers rise on the piles. Bearings are set on top."),
        ("TRUSS", "The steel truss is bolted together beside the road, on stands."),
        ("FIT-OUT", "The deck, screens and roof go on while it's near the ground."),
        ("ROAD CLOSED", "On the night of the lift, the road closes. A big crane sets up."),
        ("THE LIFT", "The crane picks up the whole span and swings it over the road."),
        ("LANDED", "It's lowered onto the bearings and bolted down. The road reopens."),
        ("STAIRS + LIGHTS", "Stairs join each end, then the lighting goes in."),
    ],
    "result_line": "BUILT BESIDE, LIFTED IN.",
    "result": "Built beside the road and lifted in overnight, so the road only closes for the lift.",
}

# sound cues (engine audio.spec_cues): the truss settling on its stands (step 3), landing on the bearings (step 7);
# the "ROAD CLOSED" stamp gets its thud from the engine
SFX_CUES = [(3, 1.3, "clack"), (7, 1.2, "thud")]

NARRATION = {
    "hook": "This footbridge was built beside the road, then lifted in overnight.",
    "steps": [
        "First, bored piles are drilled and filled with concrete, on each side of the road.",
        "Concrete piers are built on the piles. Steel bearings are set on top, ready for the bridge.",
        "Meanwhile, the steel truss is bolted together beside the road. It sits on temporary stands.",
        "The deck, the safety screens and the roof all go on here, close to the ground.",
        "On the night of the lift, the road is closed. A large mobile crane sets up on steel mats.",
        "The crane picks up the whole span. It lifts it high, and swings it out over the road.",
        "The bridge is lowered onto its bearings, and bolted down. Then the road reopens.",
        "Finally, stairs are joined to each end, and the lighting goes in.",
    ],
    "result": "Built beside the road, and lifted in overnight. So the road only closes for the lift.",
    "end": "Follow for more.",
}

CAPTION = """This footbridge was built beside the road, then lifted in overnight 👇 How a steel footbridge goes in.

Typical: many pedestrian bridges over Australian roads and rail lines are steel trusses, built on piers or abutments that sit on bored piles. The truss is usually fabricated in a workshop in segments, trucked to site and bolted or welded together on temporary stands in a work area beside the road. Much of the fit-out (deck, balustrades, safety or anti-throw screens, roof and lighting conduits) is often fitted at ground level, where the work is easier and safer than working at height over traffic. The road is closed for the lift, often overnight or over a weekend, and a large mobile crane sets up on its outriggers with crane mats under them. The span is rigged from designed lifting points, lifted, slewed over the road and lowered onto its bearings, then held down. Stairs, ramps or lift towers are connected at each end.
Road bridges in Australia are designed to AS 5100, and lifts like this follow an engineered lift plan and the road authority's closure approvals.
Typical only. Your engineer's design governs.

#footbridge #bridgeconstruction #cranelift #infrastructure #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS): elevation across the road
GL = 1010                              # ground / road level
RD = (340, 760)                        # road (between the kerbs)
MED = 550                              # median barrier
PL, PR = 210, 870                      # pier centres
HS = (750, 770)                        # headstock top, bottom (y)
BRG = 742                              # bearing top = truss underside, final
TL_, TW, TH_ = 780, 90, 120            # truss length, width (seen end on), height (px)
XC0, YB0 = 287, 960                    # truss centre x / underside y on its stands beside the road
YLIFT = 720                            # underside while it is swung over (above the bearings)
XCF = 540                              # final centre
NP = 8                                 # truss panels
PIV = (936, 905)                       # crane boom pivot
TIPY = 432                             # boom tip height
STEEL = mix(WHITE, BLUE, 0.15)
DIM = mix(WHITE, BLUE, 0.45)

PILE_PTS = concrete_points(5201, 0, 0, 30, 160, 10)
CAP_PTS = concrete_points(5202, 0, 0, 130, 40, 12)
COL_PTS = concrete_points(5203, 0, 0, 40, 240, 16)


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


def stroke_path(ctx, pts, col, a, w, dash=None, offset=0.0):
    ctx.set_source_rgba(*col, a); ctx.set_line_width(w)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_BUTT)
    ctx.set_dash(dash or [], offset)
    ctx.new_path(); ctx.move_to(*pts[0])
    for q in pts[1:]: ctx.line_to(*q)
    ctx.stroke(); ctx.set_dash([])


def concrete_rect(ctx, x0, y0, x1, y1, pts, col, a=1.0):
    if a <= 0: return
    ctx.set_source_rgba(*mix(BG, WHITE, 0.07), 0.97 * a); ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.fill()
    ctx.save(); ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.clip()
    ctx.translate(x0, y0); draw_concrete(ctx, pts, BLUE, 0.5 * a); ctx.restore()
    polyline(ctx, rect_pts(x0, y0, x1, y1), 1, col, 2.5, alpha=a)


def arrow_head(ctx, tip, frm, col, a, size=16):
    ang = math.atan2(tip[1] - frm[1], tip[0] - frm[0])
    l = (tip[0] - size * math.cos(ang - 0.45), tip[1] - size * math.sin(ang - 0.45))
    r = (tip[0] - size * math.cos(ang + 0.45), tip[1] - size * math.sin(ang + 0.45))
    fill_poly(ctx, [tip, l, r], col, a)


def bez(p0, p1, p2, n=24):
    return [((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0],
             (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1]) for u in (i / n for i in range(n + 1))]


# ---------------------------------------------------------------- the truss, seen at any slew angle
def side_truss(ctx, x0, x1, yb, col, a, w=3.0):
    """One side truss in elevation from x0 to x1 (already foreshortened): chords, posts, diagonals."""
    if a <= 0: return
    yt = yb - TH_
    if x1 - x0 < 3:                                            # end on: just the end post
        polyline(ctx, [(x0, yb), (x0, yt)], 1, col, w + 1, alpha=a); return
    polyline(ctx, [(x0, yb), (x1, yb)], 1, col, w + 2, alpha=a)
    polyline(ctx, [(x0, yt), (x1, yt)], 1, col, w + 2, alpha=a)
    dx = (x1 - x0) / NP
    for i in range(NP + 1):
        x = x0 + dx * i
        polyline(ctx, [(x, yb), (x, yt)], 1, col, w if i in (0, NP) else w - 1, alpha=a)
    for i in range(NP):                                        # Pratt: diagonals slope down towards mid-span
        xa, xb = x0 + dx * i, x0 + dx * (i + 1)
        if i < NP // 2: polyline(ctx, [(xa, yt), (xb, yb)], 1, col, w - 1, alpha=a)
        else: polyline(ctx, [(xa, yb), (xb, yt)], 1, col, w - 1, alpha=a)


def truss(ctx, xc, yb, th, col, a, fit=0.0, lights=0.0):
    """The bridge in elevation, centred on xc with its underside at yb, slewed th radians from lying along the road
    (0: seen end on, a box TW wide) to spanning the road (pi/2: the full side elevation). fit: deck, screens, roof."""
    if a <= 0: return
    lp, wp = TL_ * math.sin(th), TW * math.cos(th)
    nx0, nx1 = xc - lp / 2 - wp / 2, xc + lp / 2 - wp / 2       # near side
    fx0, fx1 = nx0 + wp, nx1 + wp                               # far side
    yt = yb - TH_
    lo, hi = min(nx0, fx0), max(nx1, fx1)
    fill_poly(ctx, [(lo, yt), (hi, yt), (hi, yb), (lo, yb)], BG, 0.85 * a)     # hide the road behind the frame
    if fit > 0:                                                 # screens: fine mesh in the near side's panels
        ctx.save(); ctx.rectangle(lo, yt + 4, hi - lo, TH_ - 8); ctx.clip()
        n = int((hi - lo) / 9) + 1
        for i in range(n):
            x = lo + 4 + i * 9
            polyline(ctx, [(x, yt), (x, yb)], 1, mix(BG, col, 0.5), 1.2, alpha=0.55 * a * fit)
        ctx.restore()
    side_truss(ctx, fx0, fx1, yb, mix(BG, col, 0.55), a)
    for x0_, x1_ in ((nx0, fx0), (nx1, fx1)):                   # end frames (portals) between the two sides
        if abs(x1_ - x0_) > 2:
            polyline(ctx, [(x0_, yb), (x1_, yb)], 1, col, 4, alpha=a)
            polyline(ctx, [(x0_, yt), (x1_, yt)], 1, col, 4, alpha=a)
            polyline(ctx, [(x0_, yb), (x1_, yt)], 1, mix(BG, col, 0.6), 1.5, alpha=a)
    side_truss(ctx, nx0, nx1, yb, col, a)
    if fit > 0:
        polyline(ctx, [(lo + 2, yb - 9), (hi - 2, yb - 9)], 1, col, 5, alpha=a * fit)          # deck
        ry = yt - 12
        shape(ctx, [(lo - 12, ry + 4), (hi + 12, ry + 4), (hi + 12, ry - 4), (lo - 12, ry - 4)], col, a * fit,
              fill=0.3, w=2)                                                                  # roof
        if lights > 0:
            for i in range(NP):
                x = nx0 + (nx1 - nx0) * (i + 0.5) / NP
                ctx.set_source_rgba(*WHITE, 0.18 * lights * a); ctx.arc(x, yt + 12, 14, 0, 2 * math.pi); ctx.fill()
                dot(ctx, x, yt + 10, 4, WHITE, lights * a)


def pose(t, tl):
    """(centre x, underside y, slew angle) of the truss at time t."""
    s6, s7 = tl.s(6), tl.s(7)
    if t < s6: return XC0, YB0, 0.0
    if t < s7:
        d6 = s7 - s6
        ky = prog(t, s6 + 0.2, 1.1)
        ks = prog(t, s6 + 1.0, max(1.2, d6 - 1.5))
        return XC0 + (XCF - XC0) * ks, YB0 + (YLIFT - YB0) * ky, math.pi / 2 * ks
    kl = prog(t, s7 + 0.2, 1.0)
    return XCF, YLIFT + (BRG - YLIFT) * kl, math.pi / 2


# ---------------------------------------------------------------- crane
def crane(ctx, xc, hook_y, col, a, slings=None):
    """Mobile crane on the right verge: carrier on outriggers and mats, cab, counterweight, boom to a tip over xc,
    hook rope down to the hook block at hook_y, and slings from the hook to `slings` points."""
    if a <= 0: return
    for x0, x1 in ((772, 812), (994, 1022)):                    # steel mats under the outrigger pads
        box_(ctx, x0, GL - 6, x1, GL, col, a, fill=0.3, w=1.6)
    polyline(ctx, [(790, 975), (1008, 975)], 1, col, 4, alpha=a)                       # outrigger beams
    for x in (792, 1008):
        polyline(ctx, [(x, 975), (x, GL - 8)], 1, col, 4, alpha=a)
    box_(ctx, 812, 948, 1000, 984, col, a, fill=0.18)                                  # carrier
    for x in (836, 872, 948, 982):
        ctx.set_source_rgba(*BG, a); ctx.arc(x, 992, 11, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(*col, a); ctx.set_line_width(2); ctx.arc(x, 992, 11, 0, 2 * math.pi); ctx.stroke()
    box_(ctx, 952, 902, 1010, 944, col, a, fill=0.22)                                  # counterweight
    box_(ctx, 870, 910, 930, 948, col, a, fill=0.12)                                   # cab
    tip = (xc, TIPY)
    stroke_path(ctx, [PIV, tip], col, a, 14)                                           # boom
    stroke_path(ctx, [PIV, tip], BG, a, 7)
    dot(ctx, PIV[0], PIV[1], 7, col, a)
    polyline(ctx, [tip, (xc, hook_y - 10)], 1, col, 2, alpha=a)                        # hook rope
    box_(ctx, xc - 9, hook_y - 12, xc + 9, hook_y + 6, col, a, fill=0.4, w=1.8)        # hook block
    if slings:
        for p in slings:
            polyline(ctx, [(xc, hook_y + 6), p], 1, ORANGE, 2.5, alpha=a)


# ---------------------------------------------------------------- insets
INSET = (330, 432, 1000, 712)


def inset_plan(ctx, t, tl, k):
    """Plan: the road, the two piers, the truss lying on stands along the verge, and its swing into place."""
    a = detail_open(ctx, k, INSET, src=None, title="PLAN", tag="")
    if not a: return
    s3 = tl.s(3)
    x0, y0, x1, y1 = INSET
    ctx.set_source_rgba(*mix(BG, BLUE, 0.12), 1); ctx.rectangle(640, y0, 160, y1 - y0); ctx.fill()   # road
    for xk in (640, 800):
        polyline(ctx, [(xk, y0), (xk, y1)], 1, DIM, 2)
    polyline(ctx, [(720, y0), (720, y1)], 1, DIM, 2, dash=[14, 12])
    text(ctx, "ROAD", 720, 700, 20, DIM, bold=True, anchor="c")
    for px in (612, 828):                                                              # piers
        box_(ctx, px - 11, 560, px + 11, 582, WHITE, 1.0, fill=0.3, w=2)
    kd = prog(t, s3 + 0.3, 0.5)
    polyline(ctx, rect_pts(600, 558, 840, 584), kd, WHITE, 2, dash=[8, 6])            # final position
    text(ctx, "FINAL POSITION", 720, 616, 20, WHITE, alpha=kd, bold=True, anchor="c")
    kt = prog(t, s3 + 0.8, 0.8)                                                        # the truss on its stands
    if kt > 0:
        ty1 = 452 + 240 * kt
        box_(ctx, 520, 452, 546, ty1, ORANGE, 1.0, fill=0.25, w=2.5)
        for i in range(1, 8):
            y = 452 + 30 * i
            if y < ty1: polyline(ctx, [(520, y), (546, y + 30 if y + 30 < ty1 else ty1)], 1, ORANGE, 1.5)
    kx = prog(t, s3 + 1.6, 0.4)
    text(ctx, "TRUSS", 352, 560, 22, ORANGE, alpha=kx, bold=True)
    text(ctx, "ON STANDS", 352, 588, 22, ORANGE, alpha=kx, bold=True)
    ka = prog(t, s3 + 2.2, 0.8)                                                        # lifted and swung in
    if ka > 0:
        path = bez((558, 500), (600, 470), (650, 548))
        n = max(2, int(len(path) * ka))
        stroke_path(ctx, path[:n], ORANGE, 1.0, 3, dash=[10, 7])
        if ka >= 1: arrow_head(ctx, path[-1], path[-4], ORANGE, 1.0)
    detail_close(ctx, a)


def inset_section(ctx, t, tl, k):
    """Section A through the bridge: the two side trusses, floor beams, deck, screens and roof."""
    a = detail_open(ctx, k, INSET, src=(XC0, YB0 - TH_ / 2, 78), title="SECTION A")
    if not a: return
    s4 = tl.s(4)
    c = STEEL
    for x in (480, 640):                                                               # side trusses (chords)
        box_(ctx, x - 12, 486, x + 12, 506, c, 1.0, fill=0.3)
        box_(ctx, x - 12, 650, x + 12, 670, c, 1.0, fill=0.3)
        polyline(ctx, [(x, 506), (x, 650)], 1, c, 3)
    box_(ctx, 468, 670, 652, 684, c, 1.0, fill=0.25)                                   # floor beam
    box_(ctx, 468, 476, 652, 486, c, 1.0, fill=0.25)                                   # top tie
    kd = prog(t, s4 + 0.2, 0.6)
    if kd > 0:                                                                         # deck
        box_(ctx, 494, 670 - 16 * kd, 626, 670, ORANGE, 1.0, fill=0.3, w=2)
    ks = prog(t, s4 + 1.0, 0.6)
    for x in (496, 624):                                                               # screens
        polyline(ctx, [(x, 654), (x, 654 - 150 * ks)], 1, ORANGE, 2, dash=[5, 4])
    kr = prog(t, s4 + 1.8, 0.6)
    if kr > 0:                                                                         # roof
        ry = 470 - 30 * (1 - kr)
        shape(ctx, [(436, ry), (560, ry - 22), (684, ry), (684, ry - 8), (560, ry - 30), (436, ry - 8)], ORANGE,
              kr, fill=0.3, w=2)
    label(ctx, clamp((t - s4 - 0.6) / 0.6), ORANGE, (600, 660), (700, 640), "DECK", size=24)
    label(ctx, clamp((t - s4 - 1.4) / 0.6), ORANGE, (624, 580), (700, 580), "SCREENS", size=24)
    label(ctx, clamp((t - s4 - 2.2) / 0.6), ORANGE, (660, 462), (720, 500), "ROOF", size=24)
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

    # ---- existing: ground, road with kerbs, lanes and a median barrier
    ctx.save(); ctx.new_path(); ctx.rectangle(64, GL, 952, 1205 - GL); ctx.clip()
    earth_hatch(ctx, 64, GL + 16, 1016, 1205, BLUE, 0.24 * k0); ctx.restore()
    polyline(ctx, [(64, GL), (1016, GL)], k0, DIM, 2.5)
    box_(ctx, RD[0], GL, RD[1], GL + 16, DIM, k0, fill=0.22, w=1.8)                    # pavement
    for x in (RD[0], RD[1]):
        box_(ctx, x - 8 if x == RD[0] else x, GL - 10, x if x == RD[0] else x + 8, GL, DIM, k0, fill=0.2, w=1.6)
    shape(ctx, [(MED - 14, GL), (MED + 14, GL), (MED + 6, GL - 30), (MED - 6, GL - 30)], DIM, k0, fill=0.15, w=1.8)
    for x in (445, 655):
        polyline(ctx, [(x - 14, GL - 1), (x + 14, GL - 1)], k0, DIM, 3)

    # ---- 1 bored piles under each pier, pile caps
    for i, pc in enumerate((PL, PR)):
        for j, dx in enumerate((-36, 36)):
            kp = prog(t, s1 + 0.3 + 0.35 * (2 * i + j), 0.8)
            if kp <= 0: continue
            x0 = pc + dx - 15
            concrete_rect(ctx, x0, 1046, x0 + 30, 1046 + 154 * kp, PILE_PTS, c1)
        kc = prog(t, s1 + 1.9 + 0.3 * i, 0.5)
        concrete_rect(ctx, pc - 65, GL + 2, pc + 65, 1046, CAP_PTS, c1, kc)
    label(ctx, clamp((t - s1 - 1.3) / 0.7), c1, (PR + 36, 1150), (760, 1120), "BORED PILES", anchor="r",
          a=gone(t, s2 + 0.2))
    label(ctx, clamp((t - s1 - 2.2) / 0.7), c1, (PL + 50, 1030), (330, 1070), "PILE CAP", a=gone(t, s2 + 0.2))

    # ---- 2 piers on the caps, headstocks, bearings
    for i, pc in enumerate((PL, PR)):
        kc = prog(t, s2 + 0.2 + 0.3 * i, 0.9)
        if kc > 0:
            ytop = GL - (GL - HS[1]) * kc
            concrete_rect(ctx, pc - 20, ytop, pc + 20, GL, COL_PTS, c2)
        kh = prog(t, s2 + 1.1 + 0.2 * i, 0.4)
        concrete_rect(ctx, pc - 56, HS[0], pc + 56, HS[1], CAP_PTS, c2, kh)
        kb = prog(t, s2 + 1.6 + 0.2 * i, 0.3)
        box_(ctx, pc - 26, BRG, pc + 26, HS[0], c2 if t < r0 else mix(c2, ORANGE, hot * 0.0), kb, fill=0.45, w=1.8)
    label(ctx, clamp((t - s2 - 1.0) / 0.7), c2, (PL + 20, 880), (330, 860), "PIERS", a=gone(t, s3 + 0.2))
    label(ctx, clamp((t - s2 - 1.8) / 0.7), c2, (PR - 26, 746), (760, 690), "BEARINGS", anchor="r",
          a=gone(t, s3 + 0.2))

    # ---- 5 (drawn first, behind the bridge) the crane; road closed barriers
    xc, yb, th = pose(t, tl)
    kcr = prog(t, s5 + 0.9, 0.9) * gone(t, s8 + 0.1, 0.6)
    hook_y = yb - TH_ - 100
    if t >= s7 + 1.4:                                                  # slings off, hook goes back up
        hook_y -= 120 * prog(t, s7 + 1.4, 0.8)
    if t < s6:                                                         # waiting: hook hangs just above the truss
        hook_y = yb - TH_ - 100 + 40 * (1 - prog(t, s5 + 1.6, 1.0))
    crane(ctx, xc, hook_y, c5 if t < s6 else (c6 if t < s7 else c7), kcr)
    kbar = prog(t, s5 + 0.3, 0.5) * gone(t, s7 + 1.6, 0.6)
    if kbar > 0:                                                       # barriers across both carriageways
        for x in (RD[0] + 4, MED + 20):
            box_(ctx, x, GL - 30, x + 186, GL - 16, c5 if t < s6 else WHITE, kbar, fill=0.1, w=1.8)
            for k in range(6):
                polyline(ctx, [(x + 10 + 30 * k, GL - 16), (x + 26 + 30 * k, GL - 30)], 1, ORANGE, 3,
                         alpha=kbar)
            for xl in (x + 20, x + 166):
                polyline(ctx, [(xl, GL - 16), (xl, GL)], 1, WHITE, 2, alpha=kbar)
    stamp(ctx, "ROAD CLOSED", 560, 870, prog(t, s5 + 0.2, 0.4) * gone(t, s7 + 0.7, 0.5), ORANGE, fade=0.0) if t < s7 + 1.3 else None
    label(ctx, clamp((t - s5 - 1.6) / 0.7), c5, (600, 660), (110, 560), "MOBILE CRANE", a=gone(t, s6 + 0.2))
    label(ctx, clamp((t - s5 - 2.3) / 0.7), c5, (1004, GL - 4), (960, 1110), "STEEL MATS", anchor="r",
          a=gone(t, s6 + 0.2))

    # ---- 3/4/6/7 the truss: on its stands beside the road, fitted out, lifted, swung and landed
    kt = prog(t, s3 + 0.3, 1.0)
    if kt > 0:
        if t < s6 + 0.3:                                               # temporary stands
            ks_ = gone(t, s6 + 0.1, 0.3)
            for x in (XC0 - 40, XC0 + 40):
                polyline(ctx, [(x - 10, GL), (x, YB0), (x + 10, GL)], 1, c3 if t < s4 else DIM, 2.5, alpha=ks_ * kt)
                polyline(ctx, [(x - 14, YB0), (x + 14, YB0)], 1, c3 if t < s4 else DIM, 3, alpha=ks_ * kt)
        ct = c3 if t < s6 else (c6 if t < s7 else c7)
        ct = mix(ct, ORANGE, hot)
        fit = prog(t, s4 + 0.2, 1.4)
        truss(ctx, xc, yb + 40 * (1 - kt), th, ct, kt, fit=fit, lights=prog(t, s8 + 1.4, 0.8))
    if kcr > 0 and s6 - 0.2 < t < s7 + 1.6:                            # slings from the hook to the top chord
        lp = TL_ * math.sin(th)
        wp = TW * math.cos(th)
        yt = yb - TH_
        pts = [(xc - wp / 2 - 0.3 * lp, yt), (xc - wp / 2 + 0.3 * lp, yt)]
        ksl = prog(t, s6 - 0.2, 0.3) * gone(t, s7 + 1.2, 0.3)
        for p in pts:
            polyline(ctx, [(xc, hook_y + 6), p], 1, ORANGE, 2.5, alpha=ksl * kcr)
    label(ctx, clamp((t - s3 - 1.0) / 0.7), c3, (XC0 + 20, YB0 - 60), (420, 800), "STEEL TRUSS", a=gone(t, s4 + 0.2))
    label(ctx, clamp((t - s3 - 1.8) / 0.7), c3, (XC0 + 40, 985), (420, 920), "TEMPORARY STANDS", a=gone(t, s4 + 0.2))
    inset_plan(ctx, t, tl, prog(t, s3 + 0.1, 0.6) * gone(t, s4 - 0.45, 0.45))
    inset_section(ctx, t, tl, prog(t, s4 + 0.05, 0.6) * gone(t, s5 - 0.45, 0.45))

    # ---- 6 the lift: the path it swings along
    if s6 <= t < s7 + 0.5:
        kp = prog(t, s6 + 0.6, 0.6) * gone(t, s7 + 0.1, 0.4)
        if kp > 0:
            path = bez((XC0, 640), (260, 470), (XCF - 120, 560))
            stroke_path(ctx, path, ORANGE, 0.7 * kp, 3, dash=[10, 8])
            arrow_head(ctx, path[-1], path[-4], ORANGE, 0.8 * kp)
    label(ctx, clamp((t - s6 - 1.4) / 0.7), c6, (XC0 + 120, 515), (110, 470), "LIFTED + SWUNG", a=gone(t, s7 + 0.1))

    # ---- 7 landed on the bearings, bolted down; clearance to the road; road reopens
    label(ctx, clamp((t - s7 - 0.8) / 0.7), c7, (PL, BRG), (330, 860), "ON THE BEARINGS", a=gone(t, s8 + 0.2))
    dim_v(ctx, 640, BRG, GL - 2, "CLEARANCE", prog(t, s7 + 1.4, 0.9) * gone(t, s8 + 0.2, 0.4), col=c7 if t < s8 else DIM)

    # ---- 8 stair towers at each end, lighting
    for side in (0, 1):
        ksx = prog(t, s8 + 0.3 + 0.4 * side, 1.2)
        if ksx <= 0: continue
        cs_ = c8 if t < r0 else WHITE
        X = (lambda x: x) if side == 0 else (lambda x: 1080 - x)
        for xp in (68, 144):
            polyline(ctx, [(X(xp), GL), (X(xp), GL - (GL - BRG + 16) * ksx)], 1, cs_, 2.5)
        ys = [GL - (GL - BRG + 14) * i / 4 for i in range(5)]
        fl = []
        for i in range(4):
            fl += [(X(144 if i % 2 == 0 else 72), ys[i]), (X(72 if i % 2 == 0 else 144), ys[i + 1])]
        n = int(len(fl) * ksx)
        for i in range(0, n - 1, 2):
            polyline(ctx, [fl[i], fl[i + 1]], 1, cs_, 4)
            polyline(ctx, [(X(66), fl[i + 1][1]), (X(146), fl[i + 1][1])], 1, cs_, 2.5)        # landing
    label(ctx, clamp((t - s8 - 1.0) / 0.7), c8, (110, 880), (330, 860), "STAIRS", a=gone(t, r0 + 0.2))
    label(ctx, clamp((t - s8 - 1.8) / 0.7), c8, (XCF + 150, BRG - TH_ + 10), (760, 560), "LIGHTING", anchor="r",
          a=gone(t, r0 + 0.2))

    # ---- result: the swing path again, the punchline at the top
    if t >= r0:
        kr = prog(t, r0 + 0.2, 0.6) * gone(t, tl.end0 - 0.4, 0.4)
        if kr > 0:
            path = bez((XC0, 900), (200, 520), (XCF - 160, 580))
            n = max(2, int(len(path) * kr))
            stroke_path(ctx, path[:n], ORANGE, 0.8, 3, dash=[10, 8])
            if kr >= 1: arrow_head(ctx, path[-1], path[-4], ORANGE, 0.9)
        pt = prog(t, r0 + 0.6, 0.5)
        if pt > 0:
            ctx.set_source_rgba(*BG, 0.9 * pt); ctx.rectangle(220, 420, 640, 54); ctx.fill()
            text(ctx, "BUILT BESIDE, LIFTED IN.", 540, 460, 38, ORANGE, alpha=pt, bold=True, anchor="c")


# ---------------------------------------------------------------- 3D model (mm)
def model3d():
    """A steel truss footbridge over a divided road: pile caps and twin-column piers with headstocks and bearings,
    the Pratt truss with floor beams, deck, mesh screens and a roof, and a stair tower at each end."""
    from engine.three_d import box, member3d
    P3 = []
    ZR = 9000                              # road shown along z: -ZR..ZR
    XS = 12000                             # half span
    YB = 6200                              # truss underside (on the bearings)
    HT = 2600                              # truss height
    WB = 1600                              # half width (side truss centrelines at z = +-WB)
    g = box(-17500, 17500, -400, 0, -ZR, ZR, 0, "ground"); g.base = True; P3.append(g)
    P3.append(box(-8600, 8600, 0, 60, -ZR, ZR, 0, "concrete"))                           # pavement
    P3.append(box(-300, 300, 60, 900, -ZR, ZR, 0, "precast"))                            # median barrier
    for x in (-4300, 4300):
        for z in range(-ZR + 500, ZR, 3000):
            P3.append(box(x - 80, x + 80, 60, 75, z, z + 1500, 0, "board"))              # lane lines
    for sx in (-1, 1):
        xp = sx * (XS - 600)
        # 1 pile cap
        P3.append(box(xp - 1300, xp + 1300, -500, 250, -2600, 2600, 1, "concrete"))
        # 2 twin columns, headstock, bearings
        for zc in (-1300, 1300):
            P3.append(box(xp - 450, xp + 450, 250, YB - 900, zc - 450, zc + 450, 2, "concrete"))
        P3.append(box(xp - 800, xp + 800, YB - 900, YB - 150, -2300, 2300, 2, "concrete"))
        for zc in (-WB, WB):
            P3.append(box(xp - 300, xp + 300, YB - 150, YB, zc - 300, zc + 300, 2, "steel"))
    # 3 the truss: two Pratt side trusses, floor beams and top ties
    n = 8
    xs = [-XS + 2 * XS * i / n for i in range(n + 1)]
    yt = YB + HT
    for zc in (-WB, WB):
        P3.append(member3d((-XS, YB + 175, zc), (XS, YB + 175, zc), 350, 350, 3, "steel"))
        P3.append(member3d((-XS, yt - 175, zc), (XS, yt - 175, zc), 350, 350, 3, "steel"))
        for i, x in enumerate(xs):
            P3.append(member3d((x, YB + 350, zc), (x, yt - 350, zc), 250, 250, 3, "steel"))
        for i in range(n):
            if i < n // 2: a, b = (xs[i], yt - 350), (xs[i + 1], YB + 350)
            else: a, b = (xs[i], YB + 350), (xs[i + 1], yt - 350)
            P3.append(member3d((a[0], a[1], zc), (b[0], b[1], zc), 200, 200, 3, "steel"))
    for x in xs:
        P3.append(member3d((x, YB + 120, -WB), (x, YB + 120, WB), 240, 240, 3, "steel"))
        P3.append(member3d((x, yt - 120, -WB), (x, yt - 120, WB), 200, 200, 3, "steel"))
    # 4 deck, mesh screens, roof
    P3.append(box(-XS, XS, YB + 300, YB + 450, -WB + 120, WB - 120, 4, "concrete"))
    for zc in (-WB + 200, WB - 200):
        P3.append(box(-XS + 100, XS - 100, YB + 450, yt - 400, zc - 15, zc + 15, 4, "glass"))
    P3.append(box(-XS - 300, XS + 300, yt + 100, yt + 220, -WB - 500, WB + 500, 4, "steel"))
    # 8 stair towers at each end: posts, two flights, landings
    for sx in (-1, 1):
        x0, x1 = sx * (XS + 300), sx * (XS + 3800)
        xa, xb = min(x0, x1), max(x0, x1)
        for x in (xa, xb):
            for z in (-WB, WB):
                P3.append(box(x - 120, x + 120, 0, YB + 450, z - 120, z + 120, 8, "steel"))
        ym = (YB + 450) / 2
        xm0, xm1 = min(x0, x0 + sx * 900), max(x0, x0 + sx * 900)
        P3.append(member3d((x1, 0, -WB / 2), (x0 + sx * 900, ym, -WB / 2), WB - 200, 220, 8, "steel"))
        P3.append(box(xm0, xm1, ym - 150, ym, -WB, WB, 8, "steel"))                       # mid landing
        P3.append(member3d((x0 + sx * 900, ym, WB / 2), (x1, YB + 300, WB / 2), WB - 200, 220, 8, "steel"))
        P3.append(box(xa, xb, YB + 300, YB + 450, -WB, WB, 8, "steel"))                   # top walkway
    cfg = {"target": (0, 4200, 0), "yaw": -26, "pitch": 16, "dist": 90000, "scale": 2.3,
           "cy_hook": 1080, "cy_result": 830, "cy_cover": 985, "cover_scale": 0.85}
    return P3, cfg
