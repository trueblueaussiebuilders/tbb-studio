"""044 Raised access floor: slab set out, pedestals, levelled, stringers, cables, panels, floor box, carpet tiles (commercial)."""
import math
from engine.blueprint import *

META = {
    "category": "commercial",
    "title": "ACCESS FLOOR",
    "subtitle": "COMMERCIAL  //  TYPICAL AU METHOD",
    "dwg": "044",
    "drawing": "RAISED ACCESS FLOOR",
    "section_label": "SECTION THROUGH THE OFFICE FLOOR  (NTS)",
    "hook": ["THIS OFFICE", "FLOOR STANDS ON", "STEEL LEGS."],
    "hook_sub": "HOW A RAISED ACCESS FLOOR IS BUILT",
    "cover": ["THIS OFFICE", "FLOOR STANDS ON", "STEEL LEGS."],
    "question": "Ever seen someone lift a floor panel at work? Tell us below.",
    "hook_start": 1.0,                 # frame 0: the finished floor, front panels left out so the legs show
    "hook_hot": [2],                   # hook callout: the pedestals
    "hook_tag": "PEDESTALS",
    "xray": {"after_step": 5, "upto": 5, "hot": [5], "tag": "CABLES"},
    "focus": {2: (540, 805, 1.0)},     # detail A sits in the top band
    "steps": [
        ("SET OUT", "The concrete slab is cleaned, sealed and set out on a grid."),
        ("PEDESTALS", "Steel pedestals are fixed to the slab, one at every panel corner."),
        ("LEVELLED", "Each pedestal head is screwed up or down to one level."),
        ("STRINGERS", "In many systems, stringers clip between the heads for stiffness."),
        ("CABLES", "Power and data cables run through the void under the floor."),
        ("PANELS IN", "Heavy floor panels drop in. Each sits on four pedestal heads."),
        ("FLOOR BOX", "Where a desk needs power, a floor box is cut into a panel."),
        ("CARPET TILES", "Carpet tiles go on top. Any panel can be lifted out."),
    ],
    "result_line": "THE FLOOR IS A LID.",
    "result": "Lift a panel and the cables are right there. Moving desks doesn't mean digging up the floor.",
}

NARRATION = {
    "hook": "This office floor is standing on little steel legs.",
    "steps": [
        "First, the concrete slab is cleaned, sealed, and set out on a grid.",
        "Steel pedestals are fixed to the slab, one at every panel corner.",
        "Each pedestal head is screwed up or down, to one level across the whole floor.",
        "In many systems, stringers clip between the heads to stiffen the grid.",
        "Power and data cables run through the void under the floor.",
        "Heavy floor panels drop in. Each one sits on four pedestal heads.",
        "Where a desk needs power, a floor box is cut into a panel.",
        "Carpet tiles go on top. Any panel can be lifted out with a suction lifter.",
    ],
    "result": "The floor is a lid. Lift a panel, and the cables are right there. Moving desks doesn't mean digging up the floor.",
    "end": "Follow for more.",
}

CAPTION = """This office floor stands on steel legs 👇 How a raised access floor is built.

Typical: many offices, computer rooms and control rooms have a raised access floor, a floor of removable panels sitting on adjustable steel pedestals above the concrete slab. The slab is cleaned, sealed and set out on a grid, often 600 x 600 mm. A pedestal goes at every panel corner, its base plate fixed to the slab with adhesive or anchors as the system specifies. Each pedestal has a threaded stem, so the heads are screwed up or down to one level across the floor, usually checked with a laser. Many systems add stringers between the heads for stiffness. Power and data run through the void underneath, and sometimes air for the air conditioning. The panels, often a steel shell with a cement-based or timber-based core, drop in onto the heads. Floor boxes are cut in where desks need power and data, and carpet tiles go on top. Any panel can be lifted out with a suction lifter, so cables can be changed without touching the slab.
Void heights, panel types and load ratings come from the system manufacturer and the project specification.
Typical only. Your engineer's design governs.

#accessfloor #officefitout #commercialconstruction #interiors #construction #building #australia #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS): section, slab at the bottom
SLT, SLB = 1080, 1170                  # slab top / bottom
HEAD = 836                             # top of the pedestal heads = underside of the panels
PT = 800                               # top of the panels
CT = 788                               # top of the carpet tiles
PEDS = (120, 400, 680, 960)            # pedestal centres (one grid space = 600 typ.)
NUT_Y = 1000
OFFS = (16, -12, 10, -8)               # pedestal heads before levelling (px off the final level)
BOX = (500, 600, PT, 930)              # floor box in the middle panel
BUND = ((250, 1050), (820, 1050))      # cable bundles on the slab
SLAB_PTS = concrete_points(4401, 66, SLT + 4, 1014, SLB - 4, 110)


def fill_poly(ctx, pts, col, alpha):
    ctx.set_source_rgba(*col, alpha); ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.fill()


def box_(ctx, x0, y0, x1, y1, col, alpha=1.0, fill=0.12, w=2.5):
    if alpha <= 0: return
    fill_poly(ctx, rect_pts(x0, y0, x1, y1)[:4], mix(BG, col, fill), 0.95 * alpha)
    polyline(ctx, rect_pts(x0, y0, x1, y1), 1, col, w, alpha=alpha)


def pedestal(ctx, x, head_y, col, a, ybot=SLT):
    """A pedestal in section: base plate, threaded stem, lock nut, head plate (top at head_y)."""
    if a <= 0: return
    box_(ctx, x - 34, ybot - 10, x + 34, ybot, col, a, fill=0.3, w=2)
    box_(ctx, x - 8, head_y + 12, x + 8, ybot - 10, col, a, fill=0.2, w=2)
    for y in range(int(head_y) + 20, int(ybot) - 14, 10):                     # thread
        polyline(ctx, [(x - 8, y), (x + 8, y + 4)], 1, col, 1, alpha=0.6 * a)
    box_(ctx, x - 16, NUT_Y, x + 16, NUT_Y + 16, col, a, fill=0.35, w=2)
    box_(ctx, x - 34, head_y, x + 34, head_y + 12, col, a, fill=0.35, w=2)


def panel(ctx, x0, x1, col, a, dy=0.0):
    if a <= 0: return
    box_(ctx, x0 + 2, PT + dy, x1 - 2, HEAD + dy, col, a, fill=0.2)
    polyline(ctx, [(x0 + 2, PT + 6 + dy), (x1 - 2, PT + 6 + dy)], 1, col, 1.2, alpha=0.6 * a)      # steel skin
    polyline(ctx, [(x0 + 2, HEAD - 6 + dy), (x1 - 2, HEAD - 6 + dy)], 1, col, 1.2, alpha=0.6 * a)


def bundle(ctx, cx, cy, col, a, n=7):
    if a <= 0: return
    for i in range(n):
        r = 9
        x = cx + (i % 4) * 19 - 28 + (9 if i >= 4 else 0)
        y = cy - (16 if i >= 4 else 0)
        ctx.set_source_rgba(*mix(BG, col, 0.3), 0.95 * a); ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(*col, a); ctx.set_line_width(2); ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi)
        ctx.stroke()


# ---------------------------------------------------------------- detail A: one pedestal, close up
def detail_a(ctx, t, tl, k):
    a = detail_open(ctx, k, (540, 416, 980, 720), src=(400, 960, 40), title="DETAIL A")
    if not a: return
    s2 = tl.s(2)
    text(ctx, "PEDESTAL", 560, 446, 22, BLUE, bold=True, spacing=1)
    x = 670
    box_(ctx, x - 70, 680, x + 70, 698, WHITE, 1, fill=0.3, w=2)             # base plate
    box_(ctx, x - 14, 500, x + 14, 680, WHITE, 1, fill=0.2, w=2)             # stem
    for y in range(506, 676, 12):
        polyline(ctx, [(x - 14, y), (x + 14, y + 6)], 1, WHITE, 1.2, alpha=0.6)
    kn = prog(t, s2 + 1.0, 0.5)
    box_(ctx, x - 32, 610, x + 32, 636, ORANGE, kn, fill=0.4, w=2)          # lock nut
    kh = prog(t, s2 + 1.5, 0.5)
    box_(ctx, x - 70, 478, x + 70, 500, ORANGE, kh, fill=0.4, w=2)          # head
    text(ctx, "HEAD", 770, 496, 22, ORANGE, alpha=kh, bold=True)
    text(ctx, "LOCK NUT", 770, 630, 22, ORANGE, alpha=kn, bold=True)
    text(ctx, "THREADED", 770, 570, 22, WHITE, bold=True)
    text(ctx, "BASE PLATE", 770, 696, 22, WHITE, bold=True)
    detail_close(ctx, a)


# ---------------------------------------------------------------- drawing
def draw_section(ctx, t, tl):
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0
    hot = prog(t, r0 + 0.3, 0.5) * gone(t, tl.end0 - 0.6, 0.5) if t >= r0 else 0.0
    k0 = prog(t, s1 - 0.3, 0.5)
    if k0 <= 0: return

    # ---- the existing slab
    fill_poly(ctx, rect_pts(64, SLT, 1016, SLB)[:4], mix(BG, WHITE, 0.1), 0.95 * k0)
    draw_concrete(ctx, SLAB_PTS, BLUE, 0.55 * k0)
    polyline(ctx, rect_pts(64, SLT, 1016, SLB), k0, mix(WHITE, BLUE, 0.4), 2)

    # ---- 1 cleaned + sealed, grid marks
    c1 = tl.col(1, t)
    ks = prog(t, s1 + 0.3, 1.0)
    if ks > 0:
        polyline(ctx, [(64, SLT - 2), (64 + 952 * ks, SLT - 2)], 1, c1 if t < s2 else mix(WHITE, BLUE, 0.5), 4)
    for i, x in enumerate(PEDS):
        km = prog(t, s1 + 1.0 + 0.2 * i, 0.4)
        if km > 0 and t < s2 + 0.6:
            am = km * gone(t, s2 + 0.1, 0.5)
            polyline(ctx, [(x - 16, SLT - 16), (x + 16, SLT + 16)], 1, c1, 2.5, alpha=am)
            polyline(ctx, [(x - 16, SLT + 16), (x + 16, SLT - 16)], 1, c1, 2.5, alpha=am)
    dim_h(ctx, 1030, PEDS[1], PEDS[2], "600", prog(t, s1 + 1.8, 0.6) * gone(t, s2 + 0.2), c1)
    label(ctx, clamp((t - s1 - 1.0) / 0.7), c1, (PEDS[0], SLT + 4), (150, 1185), "SET OUT GRID", a=gone(t, s2 + 0.2))
    label(ctx, clamp((t - s1 - 1.7) / 0.7), c1, (900, SLT - 2), (930, 1185), "SEALED SLAB", anchor="r",
          a=gone(t, s2 + 0.2))

    # ---- 2 pedestals (heads a little off level), 3 levelled to the laser line
    c2, c3 = tl.col(2, t), tl.col(3, t)
    kl = prog(t, s3 + 0.7, 1.4)
    for i, x in enumerate(PEDS):
        kp = prog(t, s2 + 0.2 + 0.25 * i, 0.5)
        if kp <= 0: continue
        dy = -80 * (1 - kp)
        hy = HEAD + OFFS[i] * (1 - kl)
        pc = c2 if t < s3 else (c3 if t < s4 else mix(WHITE, ORANGE, hot))
        ctx.save(); ctx.translate(0, dy); pedestal(ctx, x, hy, pc, min(1, kp * 2)); ctx.restore()
    detail_a(ctx, t, tl, prog(t, s2 + 0.6, 0.6) * gone(t, s3 - 0.45, 0.45))
    label(ctx, clamp((t - s2 - 1.2) / 0.7), c2, (PEDS[0] + 8, 960), (150, 700), "PEDESTALS", a=gone(t, s3 + 0.2))

    kla = prog(t, s3 + 0.3, 0.5) * gone(t, s4 - 0.3, 0.4)
    if kla > 0:                                                               # laser line across the heads
        polyline(ctx, [(64, HEAD - 2), (1016, HEAD - 2)], 1, c3, 2, alpha=kla, dash=[14, 8])
        box_(ctx, 990, HEAD - 22, 1012, HEAD + 18, c3, kla, fill=0.5, w=2)
    label(ctx, clamp((t - s3 - 1.0) / 0.7), c3, (PEDS[1] + 8, NUT_Y + 8), (150, 700), "SCREWED UP OR DOWN",
          a=gone(t, s4 + 0.2))
    label(ctx, clamp((t - s3 - 1.8) / 0.7), c3, (PEDS[2] + 30, HEAD - 2), (930, 700), "ONE LEVEL", anchor="r",
          a=gone(t, s4 + 0.2))

    # ---- 4 stringers between the heads
    c4 = tl.col(4, t)
    for i in range(3):
        ks4 = prog(t, s4 + 0.3 + 0.3 * i, 0.5)
        if ks4 <= 0: continue
        dy = -40 * (1 - ks4)
        box_(ctx, PEDS[i] + 34, HEAD + dy, PEDS[i + 1] - 34, HEAD + 22 + dy, c4 if t < s5 else WHITE, ks4,
             fill=0.25, w=2)
    label(ctx, clamp((t - s4 - 1.2) / 0.7), c4, (260, HEAD + 12), (150, 700), "STRINGERS", a=gone(t, s5 + 0.2))

    # ---- 5 cables on the slab, void dimension
    c5 = tl.col(5, t)
    for j, (bx, by) in enumerate(BUND):
        kb = prog(t, s5 + 0.3 + 0.4 * j, 0.5)
        bundle(ctx, bx + 60 * (1 - kb) * (1 if j else -1), by, c5 if t < s6 else mix(WHITE, BLUE, 0.3), kb)
    dim_v(ctx, 560, HEAD + 24, SLT - 2, "VOID", prog(t, s5 + 1.4, 0.6) * gone(t, s6 + 0.2), c5)
    label(ctx, clamp((t - s5 - 0.9) / 0.7), c5, (BUND[0][0], BUND[0][1] - 20), (150, 1185), "POWER + DATA",
          a=gone(t, s6 + 0.2))

    # ---- 6 panels drop in, one by one
    c6 = tl.col(6, t)
    edges = (64,) + PEDS + (1016,)
    lift = prog(t, s8 + 1.6, 0.5) * gone(t, s8 + 2.9, 0.5) if t < r0 else 0.0     # step 8: a panel lifts out
    for i in range(len(edges) - 1):
        kp = prog(t, s6 + 0.2 + 0.3 * i, 0.5)
        if kp <= 0: continue
        dy = -120 * (1 - kp) - (70 * lift if i == 3 else 0)
        pcol = c6 if t < s7 else WHITE
        x0, x1 = edges[i], edges[i + 1]
        if i == 2 and t >= s7 + 0.3:                                          # floor box cut into the middle panel
            kcut = prog(t, s7 + 0.3, 0.5)
            panel(ctx, x0, BOX[0], pcol, 1, dy); panel(ctx, BOX[1], x1, pcol, 1, dy)
            panel(ctx, BOX[0], BOX[1], pcol, 1 - kcut, dy)
        else:
            panel(ctx, x0, x1, pcol, min(1, kp * 2), dy)
    label(ctx, clamp((t - s6 - 1.4) / 0.7), c6, (PEDS[1], HEAD - 6), (930, 700), "SITS ON THE HEADS", anchor="r",
          a=gone(t, s7 + 0.2))

    # ---- 7 floor box with a cable up into it
    c7 = tl.col(7, t)
    kfb = prog(t, s7 + 0.7, 0.6)
    if kfb > 0:
        bc = c7 if t < s8 else WHITE
        dy = -80 * (1 - kfb)
        box_(ctx, BOX[0], BOX[2] + dy, BOX[1], BOX[3] + dy, bc, kfb, fill=0.15)
        box_(ctx, BOX[0] - 6, BOX[2] - 4 + dy, BOX[1] + 6, BOX[2] + 8 + dy, bc, kfb, fill=0.4, w=2)   # lid, flush
        for j in range(3):
            box_(ctx, BOX[0] + 12 + 28 * j, 860 + dy, BOX[0] + 32 + 28 * j, 880 + dy, bc, kfb, fill=0.3, w=1.5)
    kcb = prog(t, s7 + 1.3, 0.7)
    if kcb > 0:
        pts = [(BUND[1][0] - 40, BUND[1][1] - 6), (700, 1040), (600, 1010), (560, 960), (550, 930)]
        n = max(2, int(len(pts) * kcb + 0.999))
        polyline(ctx, pts[:n], 1, c7 if t < s8 else mix(WHITE, BLUE, 0.4), 4)
    label(ctx, clamp((t - s7 - 1.1) / 0.7), c7, (BOX[1], 840), (930, 700), "FLOOR BOX", anchor="r",
          a=gone(t, s8 + 0.2))
    label(ctx, clamp((t - s7 - 1.8) / 0.7), c7, (640, 1012), (930, 1185), "CABLE UP", anchor="r", a=gone(t, s8 + 0.2))

    # ---- 8 carpet tiles roll across, the suction lifter lifts a panel and puts it back
    c8 = tl.col(8, t)
    kc = prog(t, s8 + 0.2, 1.2)
    if kc > 0:
        cc = c8 if t < r0 else WHITE
        xe = 64 + 952 * kc
        edges = (64,) + PEDS + (1016,)
        tiles = []
        for i in range(len(edges) - 1):                                       # two tiles per panel, joints on the panel's
            m = (edges[i] + edges[i + 1]) / 2
            tiles += [(edges[i], m, i), (m, edges[i + 1], i)]
        for x0, x1, i in tiles:
            if x0 >= xe: break
            x1 = min(x1, xe)
            ldy = -70 * lift if i == 3 else 0
            box_(ctx, x0 + 1, CT + ldy, x1 - 1, PT + ldy, cc, 1, fill=0.45, w=1.5)
    if lift > 0:
        lx = (PEDS[2] + PEDS[3]) / 2
        box_(ctx, lx - 70, CT - 26 - 70 * lift, lx + 70, CT - 70 * lift, c8, lift, fill=0.4, w=2)    # cups
        polyline(ctx, [(lx - 40, CT - 26 - 70 * lift), (lx - 40, CT - 90 - 70 * lift), (lx + 40, CT - 90 - 70 * lift),
                       (lx + 40, CT - 26 - 70 * lift)], 1, c8, 5, alpha=lift)                          # handle
    label(ctx, clamp((t - s8 - 1.0) / 0.7), c8, (300, CT + 6), (150, 700), "CARPET TILES", a=gone(t, r0 + 0.1))
    label(ctx, clamp((t - s8 - 1.8) / 0.7), c8, ((PEDS[2] + PEDS[3]) / 2 + 60, CT + 4), (930, 600), "LIFTS OUT",
          anchor="r", a=gone(t, r0 + 0.1))

    # ---- result
    if t >= r0:
        pt = prog(t, r0 + 0.6, 0.5)
        if pt > 0:
            ctx.set_source_rgba(*BG, 0.9 * pt); ctx.rectangle(330, 560, 420, 54); ctx.fill()
            text(ctx, "THE FLOOR IS A LID.", 540, 600, 38, ORANGE, alpha=pt, bold=True, anchor="c")


# ---------------------------------------------------------------- 3D model (mm)
def model3d():
    """A corner of an office floor on its pedestals: the front row of panels is left out so the legs, stringers
    and cables show; a floor box sits in one panel."""
    from engine.three_d import box, member3d
    P = []
    S, V, PTH = 600, 350, 35               # grid, void (slab to head top), panel thickness
    XS = [-1200, -600, 0, 600, 1200]
    ZS = [-900, -300, 300, 900]
    g_ = box(-1600, 1600, -200, 0, -1300, 1300, 0, "concrete"); g_.base = True; P.append(g_)
    # 2 pedestals
    for x in XS:
        for z in ZS:
            P.append(box(x - 50, x + 50, 0, 10, z - 50, z + 50, 2, "steel"))
            P.append(member3d((x, 10, z), (x, V - 15, z), 34, 34, 2, "steel"))
            P.append(box(x - 45, x + 45, V - 15, V, z - 45, z + 45, 2, "steel"))
    # 4 stringers along x between heads
    for z in ZS:
        for i in range(4):
            P.append(box(XS[i] + 45, XS[i + 1] - 45, V - 40, V, z - 12, z + 12, 4, "steel"))
    # 5 cable bundles along x on the slab
    for z in (-600, 0, 520):
        P.append(member3d((-1500, 30, z), (1500, 30, z), 80, 50, 5, "pipe"))
    # 6 panels: every cell except the front row (z 300..900), which keeps only its left panel
    for i in range(4):
        for j in range(3):
            if j == 2 and i > 0: continue
            if (i, j) == (2, 1):                                               # the panel with the floor box
                x0, z0 = XS[i], ZS[j]
                P.append(box(x0 + 3, x0 + S - 3, V, V + PTH, z0 + 3, z0 + 170, 6, "board"))
                P.append(box(x0 + 3, x0 + S - 3, V, V + PTH, z0 + 430, z0 + S - 3, 6, "board"))
                P.append(box(x0 + 3, x0 + 170, V, V + PTH, z0 + 170, z0 + 430, 6, "board"))
                P.append(box(x0 + 430, x0 + S - 3, V, V + PTH, z0 + 170, z0 + 430, 6, "board"))
                # 7 floor box hanging in the void, lid flush
                P.append(box(x0 + 175, x0 + 425, V - 160, V + PTH - 8, z0 + 175, z0 + 425, 7, "steel"))
                P.append(box(x0 + 165, x0 + 435, V + PTH - 8, V + PTH, z0 + 165, z0 + 435, 7, "steel"))
                continue
            P.append(box(XS[i] + 3, XS[i] + S - 3, V, V + PTH, ZS[j] + 3, ZS[j] + S - 3, 6, "board"))
            # 8 carpet tile on top
            P.append(box(XS[i] + 3, XS[i] + S - 3, V + PTH, V + PTH + 10, ZS[j] + 3, ZS[j] + S - 3, 8, "membrane"))
    cfg = {"target": (0, 150, 0), "yaw": -32, "pitch": 30, "dist": 9000, "scale": 2.35,
           "cy_hook": 1110, "cy_result": 830, "cy_cover": 985, "cover_scale": 0.85}
    return P, cfg
