"""055 Cantilevered balcony: steel beams set on the wall and run out past it with props under the tips, the back span
inside the house, the back ends held down (load at the tip, the wall the pivot, the back end trying to lift), joists
between the beams set to fall, sheet flooring and a membrane turned up the wall, tiles, a balustrade bolted to the
beams, then the props come out last (structural)."""
import math
from engine.blueprint import *

META = {
    "category": "structural",
    "title": "CANTILEVER BALCONY",
    "subtitle": "STRUCTURAL  //  TYPICAL AU METHOD",
    "dwg": "055",
    "drawing": "CANTILEVERED BALCONY",
    "section_label": "SECTION THROUGH BALCONY AND FLOOR  (NTS)",
    "hook": ["THIS BALCONY", "HAS NO", "POSTS."],
    "hook_sub": "HOW A CANTILEVER HOLDS ON",
    "cover": ["THIS BALCONY", "HAS NO", "POSTS."],
    "question": "Would you stand on the edge? Tell us below.",
    "hook_start": 1.0,                 # frame 0: the finished balcony, nothing under it
    "hook_hot": [1],                   # hook callout: the steel beams, tip to back end
    "hook_tag": "BEAMS RUN INSIDE",
    "xray": [{"after_step": 3, "upto": 3, "hot": [3], "tag": "HELD DOWN"},
             {"after_step": 7, "upto": 7, "hot": ["removed"], "tag": "PROPS STILL IN", "secs": 1.8}],   # step 7 is short: labels done by 1.7s
    "steps": [
        ("STEEL BEAMS", "Steel beams sit on the wall and run out past it. Props hold the ends for now."),
        ("BACK SPAN", "Inside, each beam runs well back past the wall. That's the back span."),
        ("HELD DOWN", "The back ends are bolted down. Under load, they try to lift."),
        ("JOISTS", "Timber joists fit between the beams, set to fall away from the house."),
        ("WATERPROOFED", "Sheet flooring goes down, then a membrane turned up the wall."),
        ("TILED", "Tiles go down on top. Water runs off the edge, away from the house."),
        ("BALUSTRADE", "Balustrade posts are bolted through to the ends of the beams."),
        ("PROPS OUT", "Last of all, the props come out. The beams hold it on their own."),
    ],
    "result_line": "HELD FROM INSIDE.",
    "result": "The wall is the pivot. The beams inside hold the balcony up.",
}

# sound cues (engine audio.spec_cues): the beam landing on the wall, the hold-down bolt, the props dropping out;
# the "NO POSTS" stamp gets its thud from the engine
SFX_CUES = [(1, 0.75, "clack"), (3, 1.55, "clack"), (8, 0.9, "thud")]

NARRATION = {
    "hook": "This balcony has no posts. It's held up from inside the house.",
    "steps": [
        "Steel beams are set on the wall, and run out past it. Temporary props hold the ends for now.",
        "Inside the house, each beam runs well back past the wall. That's called the back span.",
        "The back ends are bolted down to the structure below. Under load, they try to lift.",
        "Timber joists are fixed between the beams. They're set to fall gently away from the house.",
        "Sheet flooring goes down. Then a waterproof membrane, turned up at the wall and the door.",
        "The tiles go down on top. Rain runs off the edge, away from the house.",
        "Balustrade posts are bolted through to the ends of the beams.",
        "Last of all, the props come out. The beams now hold the balcony on their own.",
    ],
    "result": "The wall is the pivot. The beams inside the house hold the balcony up, with nothing underneath.",
    "end": "Follow for more.",
}

CAPTION = """This balcony has no posts 👇 How a cantilevered balcony is held up from inside the house.

Typical: on a double-storey Australian house, a cantilevered balcony is usually carried on steel beams (or a concrete slab) that sit on the external wall and run well back into the upper floor. The wall acts as the pivot. Load on the balcony pushes down on the wall and tries to lift the back end of each beam, so the back ends are held down to the structure below with connections designed by the engineer, and the wall under the beams is built to take the extra load. The beams are propped while the balcony is built. Timber or steel joists go between the beams, set to fall away from the house, then compressed fibre cement or similar sheet flooring, a waterproofing membrane turned up at the wall and the door sill, and tiles with the fall running to the edge or an outlet. Balustrade posts are fixed through to the structure, not just the tiles, and the balustrade height and gaps follow the NCC. The props come out last, once everything is fixed.
Never cut, notch or drill a cantilever beam without the engineer's approval.
Typical only. Your engineer's design governs.

#balcony #structuralengineering #steelbeam #doublestorey #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS): section along one beam
GL = 1150                              # ground outside (and the underside of the ground floor slab)
FL = 1122                              # top of the ground floor slab
WX = (452, 474)                        # external wall frame (lower and upper storey)
IX = (880, 902)                        # internal wall under the back end of the beam
BT, BB = 800, 830                      # steel beam top / bottom (sits on the top plates)
TIP, BACK = 140, 930                   # beam tip (balcony edge) and back end
CEIL = 560                             # upper ceiling
DH = 622                               # sliding door head
FLR = 790                              # top of the upper floor sheet (inside)
PROPS = (210, 380)                     # temporary props under the beam
POSTX = (142, 154)                     # balustrade post, fixed to the face of the beam's tip
RAIL = 688                             # balustrade top rail
DIM = mix(WHITE, BLUE, 0.45)

SLAB_PTS = concrete_points(5501, WX[0], FL, 1060, GL, 40)


def deck_y(x):
    """Top of the balcony joists: falls from the wall (BT) to the tip (BT + 9)."""
    return BT + (WX[0] - x) / (WX[0] - TIP) * 9


def fill_poly(ctx, pts, col, alpha):
    ctx.set_source_rgba(*col, alpha); ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.fill()


def box_(ctx, x0, y0, x1, y1, col, a=1.0, fill=0.12, w=2.2):
    if a <= 0: return
    fill_poly(ctx, rect_pts(x0, y0, x1, y1)[:4], mix(BG, col, fill), 0.95 * a)
    polyline(ctx, rect_pts(x0, y0, x1, y1), 1, col, w, alpha=a)


def arrow(ctx, p0, p1, col, a, k=1.0, w=4, head=18):
    """A force arrow from p0 towards p1, drawn on as k goes 0 -> 1."""
    if a <= 0 or k <= 0: return
    x1 = p0[0] + (p1[0] - p0[0]) * k; y1 = p0[1] + (p1[1] - p0[1]) * k
    polyline(ctx, [p0, (x1, y1)], 1, col, w, alpha=a)
    ang = math.atan2(y1 - p0[1], x1 - p0[0])
    l = (x1 - head * math.cos(ang - 0.45), y1 - head * math.sin(ang - 0.45))
    r = (x1 - head * math.cos(ang + 0.45), y1 - head * math.sin(ang + 0.45))
    fill_poly(ctx, [(x1 + 4 * math.cos(ang), y1 + 4 * math.sin(ang)), l, r], col, a)


def beam(ctx, x1, col, a=1.0, w=2.5):
    """The steel beam in elevation from the tip to x1: web filled, flange lines inside the outline."""
    if a <= 0 or x1 <= TIP: return
    fill_poly(ctx, rect_pts(TIP, BT, x1, BB)[:4], mix(BG, col, 0.16), 0.97 * a)
    polyline(ctx, rect_pts(TIP, BT, x1, BB), 1, col, w, alpha=a)
    for y in (BT + 6, BB - 6):
        polyline(ctx, [(TIP + 2, y), (x1 - 2, y)], 1, col, 1.4, alpha=0.75 * a)


def prop(ctx, x, col, a, k=1.0, drop=0.0):
    """An adjustable steel prop from the ground up to the beam's underside, grows up with k, slides down by drop px."""
    if a <= 0 or k <= 0: return
    top = GL - (GL - BB) * k + drop
    box_(ctx, x - 17, GL - 6, x + 17, GL, col, a, fill=0.3, w=2)                 # base plate
    box_(ctx, x - 7, max(top, 990), x + 7, GL - 6, col, a, fill=0.2, w=2)        # outer tube
    if top < 990:
        box_(ctx, x - 4, top + 6, x + 4, 990, col, a, fill=0.2, w=1.8)          # inner tube
        box_(ctx, x - 15, top, x + 15, top + 6, col, a, fill=0.3, w=2)          # head plate
        dot(ctx, x, 984, 3.5, col, a)                                            # pin


# ---------------------------------------------------------------- drawing
def draw_section(ctx, t, tl):
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0
    k0 = prog(t, s1 - 0.3, 0.5)
    if k0 <= 0: return
    c1, c2, c3, c4 = tl.col(1, t), tl.col(2, t), tl.col(3, t), tl.col(4, t)
    c5, c6, c7, c8 = tl.col(5, t), tl.col(6, t), tl.col(7, t), tl.col(8, t)
    hot = prog(t, r0 + 0.3, 0.5) * gone(t, tl.end0 - 0.6, 0.5) if t >= r0 else 0.0

    # ---- the house below the floor: the ground, the slab, the lower walls (there from the start)
    earth_hatch(ctx, 20, GL + 4, 1060, 1420, BLUE, 0.22 * k0)
    polyline(ctx, [(20, GL), (WX[0], GL)], k0, DIM, 2.5)
    fill_poly(ctx, rect_pts(WX[0], FL, 1060, GL)[:4], mix(BG, WHITE, 0.06), 0.97 * k0)
    ctx.save(); ctx.rectangle(WX[0], FL, 1060 - WX[0], GL - FL); ctx.clip()
    draw_concrete(ctx, SLAB_PTS, BLUE, 0.45 * k0); ctx.restore()
    polyline(ctx, [(WX[0], GL), (WX[0], FL), (1060, FL)], k0, DIM, 2.2)
    for x0, x1 in (WX, IX):
        box_(ctx, x0, BB, x1, FL, DIM, k0, fill=0.1, w=2)
        polyline(ctx, [(x0, BB + 10), (x1, BB + 10)], k0, DIM, 1.4, alpha=0.7)     # top plate
    kh = k0 * gone(t, s2 + 0.2, 0.4)
    text(ctx, "BALCONY", 300, 700, 26, DIM, alpha=0.75 * kh, bold=True, anchor="c", spacing=2)
    text(ctx, "INSIDE", 690, 700, 26, DIM, alpha=0.75 * kh, bold=True, anchor="c", spacing=2)

    # ---- 1 the steel beam slides out over the wall to its tip; props go up under it
    cb = mix(c1 if t < s2 else WHITE, ORANGE, hot)
    kbm = prog(t, s1 + 0.1, 0.7)
    if kbm > 0:
        x1 = BACK
        sh = (1 - kbm) * (BACK - TIP)                                            # the beam slides in from the left
        ctx.save(); ctx.translate(-sh, 0); beam(ctx, x1, cb, 1.0); ctx.restore()
    kdrop = prog(t, s8 + 0.5, 0.6)                                               # step 8: props let down and out
    ap = 1 - prog(t, s8 + 0.9, 0.5)
    cp = c1 if t < s2 else (c8 if t >= s8 else WHITE)
    for i, x in enumerate(PROPS):
        prop(ctx, x, cp, ap, prog(t, s1 + 1.0 + 0.3 * i, 0.5), drop=14 * kdrop)
    label(ctx, clamp((t - s1 - 1.0) / 0.7), c1, (660, BB - 14), (680, 960), "STEEL BEAM", a=gone(t, s2 + 0.2))
    label(ctx, clamp((t - s1 - 1.9) / 0.7), c1, (PROPS[1] - 7, 1020), (235, 1060), "PROPS", a=gone(t, s2 + 0.2))

    # ---- 2 the upper floor and walls inside; the back span against the cantilever
    kf = prog(t, s2 + 0.1, 0.7)
    cf = c2 if t < s3 else WHITE
    if kf > 0:
        x1 = WX[1] + (1060 - WX[1]) * kf
        fill_poly(ctx, rect_pts(WX[1], FLR, x1, BT)[:4], mix(BG, cf, 0.14), 0.97)
        polyline(ctx, rect_pts(WX[1], FLR, x1, BT), 1, cf, 2)
        polyline(ctx, [(WX[1], BB + 16), (x1, BB + 16)], 1, DIM, 1.6, alpha=0.7)  # ceiling under the floor
    kw = prog(t, s2 + 0.5, 0.6)
    if kw > 0:                                                                   # the upper wall and the door
        ytop = FLR - (FLR - CEIL) * kw
        polyline(ctx, [(WX[0], FLR), (WX[0], ytop)], 1, cf, 2.2)
        polyline(ctx, [(WX[1], FLR), (WX[1], ytop)], 1, cf, 2.2)
        if ytop < DH:
            box_(ctx, WX[0], CEIL if kw >= 1 else ytop, WX[1], DH, cf, 1.0, fill=0.2, w=2.2)  # door head
        polyline(ctx, [(WX[0] + 11, FLR - 4), (WX[0] + 11, max(ytop, DH))], 1, cf, 1.4, alpha=0.7)  # glass
        if kw >= 1:
            polyline(ctx, [(WX[0], CEIL), (1060, CEIL)], 1, cf, 2.2)
    dim_h(ctx, 640, TIP, WX[0], "CANTILEVER", prog(t, s2 + 1.0, 0.6) * gone(t, s3 + 0.2, 0.4), c2)
    dim_h(ctx, 760, WX[1], BACK, "BACK SPAN", prog(t, s2 + 1.8, 0.6) * gone(t, s3 + 0.2, 0.4), c2)

    # ---- 3 the back end held down; the forces: load down at the tip, the wall the pivot, the back end lifting
    ch = mix(c3 if t < s4 else WHITE, ORANGE, hot)
    khd = prog(t, s3 + 1.3, 0.4)
    if khd > 0:
        box_(ctx, IX[1], BB - 24, IX[1] + 8, BB + (900 - BB) * khd, ch, 1.0, fill=0.5, w=2)
        for y in (BB - 14, 870):
            if BB + (900 - BB) * khd > y: dot(ctx, IX[1] + 4, y, 3.5, ch)
    fa = gone(t, s4 + 0.1, 0.4)
    arrow(ctx, (250, 640), (250, 770), c3, fa, prog(t, s3 + 0.1, 0.5))
    text(ctx, "LOAD", 270, 668, 26, c3, alpha=fa * prog(t, s3 + 0.4, 0.3), bold=True)
    kpv = prog(t, s3 + 0.6, 0.4) * fa
    if kpv > 0:
        cx = (WX[0] + WX[1]) / 2
        fill_poly(ctx, [(cx, BB + 2), (cx - 20, BB + 34), (cx + 20, BB + 34)], mix(BG, c3, 0.3), kpv)
        polyline(ctx, [(cx, BB + 2), (cx - 20, BB + 34), (cx + 20, BB + 34), (cx, BB + 2)], 1, c3, 3, alpha=kpv)
    arrow(ctx, (915, 780), (915, 660), c3, fa, prog(t, s3 + 0.9, 0.5))
    text(ctx, "LIFT", 900, 690, 26, c3, alpha=fa * prog(t, s3 + 1.2, 0.3), bold=True, anchor="r")
    label(ctx, clamp((t - s3 - 0.7) / 0.7), c3, ((WX[0] + WX[1]) / 2 + 18, BB + 30), (560, 900), "PIVOT",
          a=gone(t, s4 + 0.2))
    label(ctx, clamp((t - s3 - 1.6) / 0.7), c3, (IX[1] + 8, 880), (780, 1010), "HOLD-DOWN", anchor="r",
          a=gone(t, s4 + 0.2))

    # ---- 4 joists between the beams (cut), set to fall; a fall arrow over the deck
    cj = c4 if t < s5 else WHITE
    for i, x in enumerate(range(190, 441, 50)):
        kj = prog(t, s4 + 0.2 + 0.12 * (5 - i), 0.3)
        if kj > 0:
            y = deck_y(x)
            box_(ctx, x - 8, y, x + 8, y + 28 * kj, cj, 1.0, fill=0.25, w=1.8)
            polyline(ctx, [(x - 8, y), (x + 8, y + 28 * kj)], 1, cj, 1.2, alpha=0.6)
    kfa = prog(t, s4 + 1.2, 0.6) * gone(t, s5 + 0.1, 0.4)
    arrow(ctx, (420, 740), (210, 752), c4, kfa, prog(t, s4 + 1.2, 0.6), w=3, head=14)
    text(ctx, "FALL", 315, 728, 24, c4, alpha=kfa, bold=True, anchor="c")
    label(ctx, clamp((t - s4 - 0.8) / 0.7), c4, (290, deck_y(290) + 14), (240, 920), "JOISTS", a=gone(t, s5 + 0.2))

    # ---- 5 sheet flooring, then the membrane turned up the wall
    cs = c5 if t < s6 else WHITE
    ksh = prog(t, s5 + 0.2, 0.7)
    if ksh > 0:
        x0 = WX[0] - (WX[0] - TIP - 4) * ksh
        pts = [(x0, deck_y(x0) - 8), (WX[0], deck_y(WX[0]) - 8), (WX[0], deck_y(WX[0])), (x0, deck_y(x0))]
        fill_poly(ctx, pts, mix(BG, cs, 0.2), 0.97)
        polyline(ctx, pts + [pts[0]], 1, cs, 2)
    km = prog(t, s5 + 1.2, 0.8)
    cm = c5 if t < s6 else mix(WHITE, BLUE, 0.35)
    if km > 0:
        xe = WX[0] - (WX[0] - TIP - 4) * clamp(km * 1.4)
        polyline(ctx, [(xe, deck_y(xe) - 10), (WX[0] - 2, deck_y(WX[0]) - 10)], 1, cm, 3)
        ku = clamp(km * 1.4 - 0.4) / 1.0
        if ku > 0:
            polyline(ctx, [(WX[0] - 2, deck_y(WX[0]) - 10), (WX[0] - 2, deck_y(WX[0]) - 10 - 60 * ku)], 1, cm, 3)
    label(ctx, clamp((t - s5 - 0.6) / 0.7), c5, (330, deck_y(330) - 4), (290, 640), "SHEET FLOOR", anchor="r",
          a=gone(t, s6 + 0.2))
    label(ctx, clamp((t - s5 - 1.8) / 0.7), c5, (WX[0] - 2, deck_y(WX[0]) - 50), (560, 700), "MEMBRANE",
          a=gone(t, s6 + 0.2))

    # ---- 6 tiles on top, falling to the edge; a drip off the edge
    ct = c6 if t < s7 else WHITE
    for i, x in enumerate(range(WX[0] - 4, TIP + 8, -30)):
        kt = prog(t, s6 + 0.2 + 0.09 * i, 0.25)
        if kt > 0:
            xa = max(x - 26, TIP + 6)
            ya, yb = deck_y(x) - 12, deck_y(xa) - 12
            pts = [(xa, yb - 9 * kt), (x, ya - 9 * kt), (x, ya), (xa, yb)]
            fill_poly(ctx, pts, mix(BG, ct, 0.22), 0.97)
            polyline(ctx, pts + [pts[0]], 1, ct, 1.8)
    for j in range(3):                                                           # drops running off the edge
        u = (t - s6 - 1.6 - 0.45 * j) / 0.9
        if 0 < u < 1 and t < s7:
            dot(ctx, TIP + 2, deck_y(TIP) - 16 + 70 * u * u, 4, BLUE, 1 - u)
    label(ctx, clamp((t - s6 - 0.8) / 0.7), c6, (300, deck_y(300) - 18), (330, 640), "TILES", a=gone(t, s7 + 0.2))
    label(ctx, clamp((t - s6 - 1.7) / 0.7), c6, (TIP + 2, deck_y(TIP) + 30), (240, 920), "RUNS OFF",
          a=gone(t, s7 + 0.2))

    # ---- 7 the balustrade: a post bolted to the face of the beam's tip, a top rail, glass along the side
    cB = c7 if t < s8 else WHITE
    kps = prog(t, s7 + 0.2, 0.6)
    if kps > 0:
        ytop = BB - 2 - (BB - 2 - RAIL) * kps
        box_(ctx, POSTX[0], ytop, POSTX[1], BB - 2, cB, 1.0, fill=0.3, w=2)
        for y in (BT + 8, BB - 10):
            if ytop < y: dot(ctx, (POSTX[0] + POSTX[1]) / 2, y, 3, cB)
    kr = prog(t, s7 + 0.6, 0.5)
    if kr > 0:
        box_(ctx, POSTX[0] - 4, RAIL - 8, POSTX[0] - 4 + (WX[0] - POSTX[0]) * kr, RAIL, cB, 1.0, fill=0.3, w=2)
        fill_poly(ctx, rect_pts(POSTX[1] + 4, RAIL + 6, POSTX[1] + 4 + (WX[0] - 8 - POSTX[1]) * kr,
                                deck_y(300) - 26)[:4], mix(BG, BLUE, 0.2), 0.5)
    label(ctx, clamp((t - s7 - 0.35) / 0.6), c7, (POSTX[1], RAIL + 20), (250, 620), "BALUSTRADE", a=gone(t, s8 + 0.2))
    label(ctx, clamp((t - s7 - 0.95) / 0.6), c7, ((POSTX[0] + POSTX[1]) / 2, BB - 10), (240, 920), "BOLTED",
          a=gone(t, s8 + 0.2))

    # ---- 8 the props out (above); the stamp
    stamp(ctx, "NO POSTS", 300, 1010, prog(t, s8 + 1.5, 0.35) * gone(t, r0 - 0.2, 0.4), ORANGE, fade=0.0)

    # ---- result: the punchline in the top band
    if t >= r0:
        pt = prog(t, r0 + 0.6, 0.5)
        if pt > 0:
            ctx.set_source_rgba(*BG, 0.9 * pt); ctx.rectangle(330, 448, 420, 54); ctx.fill()
            text(ctx, "HELD FROM INSIDE.", 540, 488, 38, ORANGE, alpha=pt, bold=True, anchor="c")


# ---------------------------------------------------------------- 3D model (mm)
def model3d():
    """A slice of a double-storey house at a cantilevered balcony, cut square at the front (z = ZF) through one of the
    beams so the cut face reads like the 2D section: the ground floor slab and walls, three steel beams sitting on the
    external wall and running back to an internal wall, hold-downs at the back ends, the upper floor and wall with a
    door, the balcony joists, sheet, membrane and tiles, a balustrade, and the props that come out last."""
    from engine.three_d import box, cyl, member, removed
    P = []
    Z0, ZF = -1000, 3000                   # depth of house shown; the cut face (balcony side edge) is at ZF
    WO, WI = 0, 90                         # external wall frame (outer, inner face); the balcony is at x < 0
    IW = (3600, 3690)                      # internal wall under the back ends
    X_TIP, X_BACK, X_END = -1800, 3850, 4300
    FLm, TPm = 150, 2850                   # ground floor slab top, lower top plate
    BTm = TPm + 250                        # beam top
    FALL = 40
    dy = lambda x: BTm - (0 - x) / (0 - X_TIP) * FALL if x < 0 else BTm          # balcony joist top (falls to tip)
    # ---- 0 ground, slab, lower walls
    g = box(-3000, X_END + 300, -300, 0, Z0 - 300, ZF + 600, 0, "ground"); g.base = True; P.append(g)
    P.append(box(WO, X_END, 0, FLm, Z0, ZF, 0, "concrete"))
    P.append(box(WO, WI, FLm, TPm, Z0, ZF, 0, "board"))
    P.append(box(IW[0], IW[1], FLm, TPm, Z0, ZF, 0, "board"))
    # ---- 1 three steel beams, tip to back end, sitting on the wall; props under the tips (out at order 8)
    for zc in (150, 1500, ZF - 75):
        P.append(box(X_TIP, X_BACK, TPm, BTm, zc - 75, zc + 75, 1, "steel"))
        for xp in (-1500, -650):
            P += removed(cyl(xp, zc, 45, 0, TPm, 1, "steel", sides=8), 8)
    # ---- 2 the upper floor inside and the upper wall with a door opening
    P.append(box(WI, X_END, BTm, BTm + 25, Z0, ZF, 2, "board"))
    UT = BTm + 25 + 2500
    P.append(box(WO, WI, BTm + 25, UT, Z0, 700, 2, "board"))
    P.append(box(WO, WI, BTm + 25, UT, 2500, ZF, 2, "board"))
    P.append(box(WO, WI, UT - 350, UT, 700, 2500, 2, "board"))
    P.append(box(WO + 30, WI - 30, BTm + 25, UT - 350, 700, 2500, 2, "glass"))
    # ---- 3 hold-downs at the back ends: a steel strap down the face of the internal wall at each beam
    for zc in (150, 1500, ZF - 75):
        P.append(box(IW[1], IW[1] + 20, TPm - 700, BTm, zc - 60, zc + 60, 3, "steel"))
    # ---- 4 balcony joists between the beams, running along the wall, set to fall
    for x in (-250, -650, -1050, -1450, -1760):
        P.append(box(x - 22, x + 22, dy(x) - 200, dy(x), 0, ZF, 4, "timber"))
    # ---- 5 sheet flooring and the membrane, turned up the wall
    P.append(member((X_TIP, dy(X_TIP) + 10), (WO, BTm + 10), 20, 0, ZF, 5, "board"))
    P.append(member((X_TIP, dy(X_TIP) + 26), (WO, BTm + 26), 12, 0, ZF, 5, "membrane"))
    P.append(box(WO - 12, WO, BTm + 20, BTm + 200, 0, ZF, 5, "membrane"))
    # ---- 6 tiles
    for i in range(6):
        xa, xb = -300 * (i + 1) + 10, -300 * i - 10
        for j in range(10):
            za, zb = 300 * j + 10, 300 * (j + 1) - 10
            y = dy((xa + xb) / 2) + 32
            P.append(box(xa, xb, y, y + 18, za, zb, 6, "precast"))
    # ---- 7 balustrade: posts on the tip and the two sides, a top rail, glass panels
    yt = dy(X_TIP) + 50
    for z in (60, 1000, 2000, ZF - 60):
        P.append(box(X_TIP - 60, X_TIP, dy(X_TIP) - 200, yt + 1000, z - 30, z + 30, 7, "steel"))
    P.append(box(X_TIP - 60, X_TIP, yt + 960, yt + 1030, 0, ZF, 7, "steel"))
    P.append(box(X_TIP - 40, X_TIP - 20, yt + 100, yt + 900, 80, ZF - 80, 7, "glass"))
    for z in (30, ZF - 30):
        for x in (-900, -60):
            P.append(box(x - 30, x + 30, dy(x) + 50, yt + 1000, z - 30, z + 30, 7, "steel"))
        P.append(box(X_TIP - 60, -60, yt + 960, yt + 1030, z - 30, z + 30, 7, "steel"))
        P.append(box(X_TIP, -60, yt + 100, yt + 900, z - 10, z + 10, 7, "glass"))
    cfg = {"target": (600, 2800, 1000), "yaw": -24, "pitch": 10, "dist": 30000, "scale": 3.0,
           "cy_hook": 1080, "cy_result": 830, "cy_cover": 985, "cover_scale": 0.85}
    return P, cfg
