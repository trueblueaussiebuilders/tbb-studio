"""023 Steel re-roof: an old concrete tile roof replaced with a steel sheet roof (reno)."""
import math
from engine.blueprint import *

META = {
    "category": "reno",
    "title": "TILES TO STEEL ROOF",
    "subtitle": "RENOVATION  //  TYPICAL AU METHOD",
    "dwg": "023",
    "drawing": "STEEL RE-ROOF",
    "section_label": "SECTION THROUGH ROOF  (NTS)",
    "hook": ["A LIGHTER ROOF", "NEEDS MORE", "HOLDING DOWN."],
    "hook_sub": "HOW A TILE ROOF GOES STEEL",
    "cover": ["A LIGHTER ROOF", "NEEDS MORE", "HOLDING DOWN."],
    "question": "Is your roof tiles or steel? Tell us below.",
    "hook_start": 0.85,                # frame 0: frame, tie-down straps, battens, blanket and most of the sheets (orange)
    "hook_hot": [9, 12, 13, 14, 15],   # hook callout: the light steel sheets + the tie-down straps holding them down
    "xray": {"after_step": 4, "upto": 10, "hot": [9, 10]},   # straps + new battens in; blanket, sheets still ghosts
    "steps": [
        ("TILES OFF", "The old concrete tiles and the tile battens are stripped off."),
        ("FRAME CHECK", "With the roof open, the frame is checked and damaged timber is repaired."),
        ("TIE-DOWNS", "Extra tie-downs go in. Wind can lift a light roof, so it must be held down."),
        ("NEW BATTENS", "Battens for the steel roof go on, spaced much wider than tile battens."),
        ("MESH + BLANKET", "Safety mesh and a foil insulation blanket roll out over the battens."),
        ("STEEL SHEETS", "Long steel sheets run from gutter to ridge, ribs running down the slope."),
        ("SCREWS", "Each sheet is screwed down through the ribs into every batten."),
        ("FLASHINGS", "Ridge capping, flashings and new gutters seal the edges."),
    ],
    "result": "Many times lighter than tiles, and tied down all the way to the slab.",
}

NARRATION = {
    "hook": "A light steel roof needs more holding down than heavy tiles.",
    "steps": [
        "First, the old concrete tiles come off. Then the tile battens are stripped too.",
        "With the roof open, the frame is checked. Any damaged timber is repaired.",
        "Now extra tie-downs go in. Heavy tiles helped hold the old roof down. A light roof can be lifted by the wind.",
        "New battens for the steel roof are fixed on. They're spaced much wider than tile battens.",
        "Safety mesh and a foil insulation blanket are rolled out over the battens.",
        "Long steel sheets are laid from the gutter to the ridge, with the ribs running down the slope.",
        "Each sheet is screwed down through the ribs, into every batten.",
        "Ridge capping, flashings and new gutters finish the edges.",
    ],
    "result": "The new roof is many times lighter. And it's tied down from the sheets, all the way to the slab.",
    "end": "Follow for more.",
}

CAPTION = """A lighter roof needs more holding down 👇 How a tile roof is replaced with steel.

Typical: many older Australian houses have concrete or terracotta tile roofs, and a common renovation is replacing them with pre-painted steel sheet roofing. Steel sheeting is many times lighter than tiles per square metre. That takes a lot of weight off the frame, but it also means the roof's own weight does less to hold it down, so wind uplift matters more.
The tiles and tile battens are stripped and taken down. With the roof open, the rafters or trusses are checked and any rotten or damaged timber is repaired. The roof frame's tie-downs to the walls are checked for the lighter roof and upgraded where needed, often with extra straps or brackets. New battens to suit the sheet roof are fixed on, usually much further apart than tile battens. Safety mesh and a foil-faced insulation blanket are commonly rolled out over the battens. The sheets run from the gutter to the ridge with the ribs down the slope, and are screwed through the ribs into the battens at the spacing the manufacturer specifies. Ridge capping, barge and apron flashings and new gutters finish the job.
Batten size and spacing, screw patterns and tie-down upgrades depend on the wind area, the sheet maker's tables and the engineer or builder's design.
Typical only. Your engineer's design governs.

#reroof #steelroof #roofing #renovation #homerenovation #construction #australia #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS)
SX0, SX1 = 120, 960                   # ground slab extent
ST, SB = 1140, 1185                   # slab top / bottom
WALLS = [(170, 200), (880, 910)]      # wall frames (outside face, inside face)
TP, TPB = 900, 915                    # top plate top / bottom
BP_T = 1125                           # bottom plate top
BC_T = 880                            # bottom chord top (bottom chord = BC_T..TP)
SLOPE = 0.5                           # roof pitch on the drawing (NTS)
EAVE_X, RIDGE_X = 105, 540            # eave end of the top chord, ridge
CH = 26.8                             # top chord depth, measured vertically


def under(x):
    """Underside of the left top chord at x (it runs from the heel at x=175 up to the ridge)."""
    return BC_T - (x - 175) * SLOPE


OX, OY = EAVE_X, under(EAVE_X) - CH   # local slope frame origin: top of the top chord at the eave
_DX, _DY = RIDGE_X - OX, (under(RIDGE_X) - CH) - OY
LS = math.hypot(_DX, _DY)              # slope length in px (eave to ridge, along the top of the chord)
ANG = math.atan2(_DY, _DX)
CA, SA = math.cos(ANG), math.sin(ANG)

TILE_B = [12 + 34 * k for k in range(14)]          # old tile battens (close together)
NEW_B = [30, 140, 250, 360, 462]                    # new battens for the steel roof (much wider apart)
WEBS = [((540, BC_T), (540, under(540))), ((540, BC_T), (357, under(357))), ((357, BC_T), (357, under(357)))]

SLAB_CONC = concrete_points(231, SX0, ST, SX1, SB, 120)


def g(u, v, side=0):
    """Local slope coordinates (u along the slope from the eave, v < 0 above the roof) -> drawing px.
    side 1 = the right-hand slope (mirror about the ridge)."""
    x = OX + u * CA - v * SA
    y = OY + u * SA + v * CA
    return (2 * RIDGE_X - x if side else x), y


def ua(v):
    """u where a layer at height v meets the ridge line."""
    return (RIDGE_X - OX + v * SA) / CA


def mirror(ctx, side):
    ctx.save()
    if side:
        ctx.translate(2 * RIDGE_X, 0); ctx.scale(-1, 1)


def slope(ctx, side):
    """ctx.save() + transform into one slope's local frame. Caller must ctx.restore()."""
    mirror(ctx, side)
    ctx.translate(OX, OY); ctx.rotate(ANG)


def fill_poly(ctx, pts, col, alpha):
    ctx.set_source_rgba(*col, alpha); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.fill()


def timber_cut(ctx, x0, y0, x1, y1, col, p, alpha=1.0, width=2.5):
    """Cut timber: box with a diagonal cross."""
    if p <= 0: return
    fill_poly(ctx, rect_pts(x0, y0, x1, y1)[:4], BG, 1)
    polyline(ctx, rect_pts(x0, y0, x1, y1), p, col, width, alpha=alpha)
    polyline(ctx, [(x0, y0), (x1, y1)], p, col, 1.4, alpha=0.7 * alpha)
    polyline(ctx, [(x1, y0), (x0, y1)], p, col, 1.4, alpha=0.7 * alpha)


def member_outline(ctx, p0, p1, w, p, col, width=2.2, alpha=1.0):
    """Outline of a straight member of width w from p0 to p1 (a truss web seen in elevation)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L * w / 2, dx / L * w / 2
    pts = [(p0[0] + nx, p0[1] + ny), (p1[0] + nx, p1[1] + ny), (p1[0] - nx, p1[1] - ny), (p0[0] - nx, p0[1] - ny)]
    fill_poly(ctx, pts, BG, alpha * min(1, p * 3))
    polyline(ctx, pts + [pts[0]], p, col, width, alpha=alpha)


def arrow(ctx, x0, y0, x1, y1, col, p=1.0, a=1.0, head=14):
    if p <= 0: return
    xe, ye = x0 + (x1 - x0) * p, y0 + (y1 - y0) * p
    polyline(ctx, [(x0, y0), (xe, ye)], 1, col, 4, alpha=a)
    ang = math.atan2(ye - y0, xe - x0)
    fill_poly(ctx, [(xe, ye), (xe - head * math.cos(ang - 0.5), ye - head * math.sin(ang - 0.5)),
                    (xe - head * math.cos(ang + 0.5), ye - head * math.sin(ang + 0.5))], col, a)


def tile_pts(ub):
    a = ub - 24
    return [(a, -12), (a + 40, -21), (a + 40, -29), (a, -20), (a, -12)]


def top_hat(u):
    return [(u - 13, 0), (u - 8, 0), (u - 6, -12), (u + 6, -12), (u + 8, 0), (u + 13, 0)]


def strap_pts(side):
    pts = [(184, 844), (204, 834), (204, 1000)]
    return [(2 * RIDGE_X - x, y) for x, y in pts] if side else pts


def uplift_xs():
    return [(230, 0), (340, 0), (230, 1), (340, 1)]


def draw_section(ctx, t, tl):
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0

    # ---- the house (always there from step 1): slab, wall frames, ceiling, roof trusses, fascias
    pg = prog(t, s1 - 0.1, 0.7)
    if pg > 0:
        polyline(ctx, [(SX0, ST), (SX1, ST)], pg, WHITE, 3)
        polyline(ctx, [(SX0, SB), (SX1, SB)], pg, WHITE, 2, alpha=0.6)
        draw_concrete(ctx, SLAB_CONC, WHITE, 0.4 * pg)
        for (a, b) in WALLS:
            timber_cut(ctx, a, BP_T, b, ST, WHITE, pg)
            polyline(ctx, rect_pts(a + 6, TPB, b - 6, BP_T), pg, WHITE, 2.5)
            timber_cut(ctx, a, TP, b, TPB, WHITE, pg)
        polyline(ctx, rect_pts(WALLS[0][1], TP, WALLS[1][0], TP + 6), pg, WHITE, 1.6, alpha=0.5)   # ceiling
        polyline(ctx, rect_pts(160, BC_T, 920, TP), pg, WHITE, 2.5)                                # bottom chord
        for side in (0, 1):
            mirror(ctx, side)
            pts = [(EAVE_X, under(EAVE_X) - CH), (RIDGE_X, under(RIDGE_X) - CH), (RIDGE_X, under(RIDGE_X)),
                   (EAVE_X, under(EAVE_X))]
            fill_poly(ctx, pts, BG, pg)
            polyline(ctx, pts + [pts[0]], pg, WHITE, 2.5)                                          # top chord
            for p0, p1 in WEBS:
                member_outline(ctx, p0, p1, 12, pg, WHITE, alpha=0.8)
            polyline(ctx, rect_pts(EAVE_X - 9, under(EAVE_X) - CH - 2, EAVE_X, under(EAVE_X) + 22), pg, WHITE, 2.2)
            ctx.restore()

    # ---- 1 old tiles + tile battens: drawn on, then stripped (tiles lift off from the ridge down)
    c1 = tl.col(1, t)
    kt = prog(t, s1 + 0.1, 0.5)
    n = len(TILE_B)
    for side in (0, 1):
        for i, ub in enumerate(TILE_B):
            kb = 1 - prog(t, s1 + 2.9 + 0.05 * i, 0.4)             # battens stripped after the tiles
            if kt > 0 and kb > 0:
                slope(ctx, side)
                col = mix(WHITE, c1, 1 - kb) if t > s1 + 2.8 else WHITE
                polyline(ctx, rect_pts(ub - 6, -12, ub + 6, 0), kt, col, 1.8, alpha=0.9 * kb)
                ctx.restore()
            off = prog(t, s1 + 1.1 + 0.08 * (n - 1 - i) + 0.03 * side, 0.45)   # ridge first
            if kt > 0 and off < 1:
                slope(ctx, side)
                ctx.translate(0, -70 * off)
                col = mix(WHITE, c1, clamp(off * 3)) if off > 0 else WHITE
                pts = tile_pts(ub)
                fill_poly(ctx, pts[:4], BG, kt * (1 - off))
                polyline(ctx, pts, kt, col, 2.2, alpha=1 - off)
                ctx.restore()
    kr = 1 - prog(t, s1 + 0.95, 0.4)                                # old ridge tile goes first
    if kt > 0 and kr > 0:
        ctx.save(); ctx.translate(0, -70 * (1 - kr))
        a, b = g(462, -27), g(462, -27, 1)
        polyline(ctx, [a, (RIDGE_X, a[1] - 22), b], kt, mix(c1, WHITE, kr), 2.5, alpha=kr)
        ctx.restore()
    label(ctx, clamp((t - s1 - 0.4) / 0.7), c1, g(200, -24), (130, 560), "OLD CONCRETE TILES", a=gone(t, s1 + 1.7))
    label(ctx, clamp((t - s1 - 2.0) / 0.7), c1, g(250, -10, 1), (950, 560), "TILE BATTENS", anchor="r",
          a=gone(t, s1 + 3.3))

    # ---- 2 frame check: a scan runs up each top chord, a damaged length is repaired
    c2 = tl.col(2, t)
    for side in (0, 1):
        k = prog(t, s2 + 0.2 + 0.3 * side, 1.4)
        if 0 < k and t < tl.step_end(2) + 0.6:
            slope(ctx, side)
            a = 1 - clamp((t - tl.step_end(2)) / 0.6)
            polyline(ctx, [(0, 2), (ua(0), 2)], k, c2, 3, alpha=0.9 * a, dash=[12, 8])
            if 0 < k < 1:
                dot(ctx, ua(0) * k, 13, 7, ORANGE, 0.9)
            ctx.restore()
    kp = prog(t, s2 + 1.9, 0.6)
    if kp > 0:
        slope(ctx, 0)
        fill_poly(ctx, rect_pts(210, 3, 300, 24)[:4], BG, kp)
        polyline(ctx, rect_pts(210, 3, 300, 24), kp, c2, 3)
        for u in (225, 255, 285):
            dot(ctx, u, 13, 3, c2, 0.9 * kp)
        ctx.restore()
    label(ctx, clamp((t - s2 - 1.0) / 0.7), c2, (540, 820), (590, 980), "FRAME CHECKED", a=gone(t, s3 + 0.3))
    label(ctx, clamp((t - s2 - 2.3) / 0.7), c2, g(255, 4), (130, 620), "REPAIR", a=gone(t, s3 + 0.3))

    # ---- 3 tie-down straps at both heels, wind uplift arrows
    c3 = tl.col(3, t)
    for side in (0, 1):
        k = prog(t, s3 + 0.3 + 0.4 * side, 0.7)
        if k <= 0: continue
        polyline(ctx, strap_pts(side), k, c3, 5)
        if k >= 1:
            x = strap_pts(side)[1][0]
            for y in (870, 905, 940, 975):
                dot(ctx, x, y, 3, BG, 1); dot(ctx, x, y, 2, c3, 0.9)
    ku = prog(t, s3 + 1.6, 0.4) * gone(t, s4 + 0.2)
    if ku > 0:
        for j, (x, side) in enumerate(uplift_xs()):
            xg = 2 * RIDGE_X - x if side else x
            y0 = under(x) - CH - 45
            ph = ((t * 1.1) + j * 0.25) % 1
            arrow(ctx, xg, y0 - 20 * ph, xg, y0 - 80 - 20 * ph, c3, 1, a=ku * (0.5 + 0.5 * math.sin(math.pi * ph)))
    label(ctx, clamp((t - s3 - 1.0) / 0.7), c3, (204, 975), (260, 1000), "TIE-DOWN STRAP", a=gone(t, s4 + 0.3))
    label(ctx, clamp((t - s3 - 2.0) / 0.7), c3, (340, under(340) - CH - 140), (130, 500), "WIND UPLIFT",
          a=gone(t, s4 + 0.3))

    # ---- 4 new battens (wide spacing); the old tile batten spacing shows faintly for comparison
    c4 = tl.col(4, t)
    kg_ = prog(t, s4 + 1.6, 0.5) * gone(t, s5 + 0.2)
    for side in (0, 1):
        slope(ctx, side)
        if kg_ > 0:
            for ub in TILE_B:
                polyline(ctx, rect_pts(ub - 6, -12, ub + 6, 0), 1, WHITE, 1.2, alpha=0.3 * kg_, dash=[4, 4])
        for i, u in enumerate(NEW_B):
            k = prog(t, s4 + 0.2 + 0.12 * i + 0.25 * side, 0.4)
            if k > 0:
                fill_poly(ctx, top_hat(u)[1:5], BG, k)
                polyline(ctx, top_hat(u), k, c4, 2.5)
        ctx.restore()
    label(ctx, clamp((t - s4 - 1.0) / 0.7), c4, g(140, -12), (130, 600), "STEEL ROOF BATTENS", a=gone(t, s5 + 0.3))
    label(ctx, clamp((t - s4 - 2.0) / 0.7), c4, g(250, -12, 1), (950, 600), "WIDER SPACING", anchor="r",
          a=gone(t, s5 + 0.3))

    # ---- 5 safety mesh, then the insulation blanket, rolled from the eave to the ridge
    c5 = tl.col(5, t)
    for side in (0, 1):
        km = prog(t, s5 + 0.2 + 0.2 * side, 1.0)
        kb = prog(t, s5 + 1.1 + 0.2 * side, 1.2)
        if km <= 0: continue
        slope(ctx, side)
        polyline(ctx, [(-6, -13), (ua(-13), -13)], km, c5, 2, dash=[6, 5])
        if kb > 0:
            ue = -6 + (ua(-21) + 6) * kb
            fill_poly(ctx, rect_pts(-6, -21, ue, -13)[:4], BLUE, 0.35)
            polyline(ctx, [(-6, -21), (ue, -21)], 1, c5, 2.5)
        ctx.restore()
    label(ctx, clamp((t - s5 - 0.8) / 0.7), c5, g(320, -13), (130, 540), "SAFETY MESH", a=gone(t, s6 + 0.3))
    label(ctx, clamp((t - s5 - 1.8) / 0.7), c5, g(320, -18, 1), (950, 540), "INSULATION BLANKET", anchor="r",
          a=gone(t, s6 + 0.3))

    # ---- 6 steel sheets, gutter to ridge
    c6 = tl.col(6, t)
    for side in (0, 1):
        k = prog(t, s6 + 0.3 + 0.4 * side, 1.1)
        if k <= 0: continue
        slope(ctx, side)
        u0 = -14; ue = u0 + (ua(-31) - u0) * k
        fill_poly(ctx, [(u0, -31), (ue, -31), (ue, -22), (u0, -22)], BLUE, 0.22)
        polyline(ctx, [(u0, -22), (u0 + (ua(-22) - u0) * k, -22)], 1, c6, 2.2)
        polyline(ctx, [(u0, -31), (ue, -31)], 1, c6, 3)
        polyline(ctx, [(u0, -22), (u0, -31)], 1, c6, 2.2)
        ctx.restore()
    label(ctx, clamp((t - s6 - 1.0) / 0.7), c6, g(200, -31), (130, 480), "STEEL ROOF SHEET", a=gone(t, s7 + 0.3))
    label(ctx, clamp((t - s6 - 2.0) / 0.7), c6, g(200, -31, 1), (950, 480), "RIBS RUN DOWN SLOPE", anchor="r",
          a=gone(t, s7 + 0.3))

    # ---- 7 screws through the ribs into every batten
    c7 = tl.col(7, t)
    for side in (0, 1):
        slope(ctx, side)
        for i, u in enumerate(NEW_B):
            k = prog(t, s7 + 0.3 + 0.15 * i + 0.4 * side, 0.3)
            if k <= 0: continue
            polyline(ctx, [(u, -38), (u, -38 + 32 * k)], 1, c7, 3)
            dot(ctx, u, -38, 5, c7, 1)
        ctx.restore()
    label(ctx, clamp((t - s7 - 1.0) / 0.7), c7, g(250, -40), (130, 540), "SCREWED INTO BATTENS", a=gone(t, s8 + 0.3))

    # ---- 8 ridge capping, new gutters
    c8 = tl.col(8, t)
    kc = prog(t, s8 + 0.3, 0.7)
    if kc > 0:
        a, b = g(430, -31), g(430, -31, 1)
        top = (RIDGE_X, g(ua(-44), -44)[1])
        polyline(ctx, [a, g(436, -40), top, g(436, -40, 1), b], kc, c8, 3)
    for side in (0, 1):
        k = prog(t, s8 + 1.1 + 0.3 * side, 0.6)
        if k <= 0: continue
        mirror(ctx, side)
        x1 = EAVE_X - 10; y0 = under(EAVE_X) - 18
        polyline(ctx, [(x1, y0), (x1, y0 + 34), (x1 - 34, y0 + 34), (x1 - 38, y0 - 4)], k, c8, 3)
        ctx.restore()
    label(ctx, clamp((t - s8 - 0.7) / 0.7), c8, (RIDGE_X + 6, g(ua(-44), -44)[1]), (620, 520), "RIDGE CAPPING",
          a=gone(t, r0))
    label(ctx, clamp((t - s8 - 1.7) / 0.7), c8, (EAVE_X - 40, under(EAVE_X) - 18), (110, 620), "NEW GUTTER",
          a=gone(t, r0))

    # ---- result: wind pulls up, the load path runs sheet -> screw -> batten -> truss -> strap -> wall -> slab
    ka = prog(t, r0 + 0.3, 0.4)
    if ka > 0:
        for j, (x, side) in enumerate(uplift_xs()):
            xg = 2 * RIDGE_X - x if side else x
            y0 = under(x) - CH - 50
            ph = ((t * 1.1) + j * 0.25) % 1
            arrow(ctx, xg, y0 - 20 * ph, xg, y0 - 80 - 20 * ph, ORANGE, 1, a=ka * (0.5 + 0.5 * math.sin(math.pi * ph)))
    kl = prog(t, r0 + 0.7, 1.3)
    if kl > 0:
        for side in (0, 1):
            pts = [g(250, -38, side), g(250, 12, side), g(95, 12, side)]
            x = strap_pts(side)[1][0]
            pts += [(x, 880), (x, BP_T), (x, ST)]
            polyline(ctx, pts, kl, ORANGE, 5, alpha=0.95)
    pt = prog(t, r0 + 1.0, 0.5)
    if pt > 0:
        text(ctx, "LIGHT ROOF. TIED DOWN TO THE SLAB.", 540, 1080, 30, ORANGE, alpha=pt, bold=True, anchor="c")


# ---------------------------------------------------------------- 3D model (mm): a strip of house with the new roof
def model3d():
    from engine.three_d import box, member3d
    P = []
    SP, LZ, WH = 7200, 6300, 2400              # span (x), length along the ridge (z), wall height
    FL = 100                                    # slab top
    TPL = FL + WH                               # top of the wall top plates
    PITCH = math.tan(math.radians(22.5))
    OV = 500                                    # eave overhang
    g_ = box(-1500, SP + 1500, -300, 0, -1200, LZ + 1200, 0, "ground"); g_.base = True; P.append(g_)
    P.append(box(-100, SP + 100, 0, FL, -100, LZ + 100, 0, "concrete"))
    # 1 wall frames: the two long walls (plates + studs)
    for x0 in (0, SP - 90):
        P.append(box(x0, x0 + 90, FL, FL + 45, 0, LZ, 1)); P.append(box(x0, x0 + 90, TPL - 90, TPL, 0, LZ, 1))
        for z in range(0, LZ, 600):
            P.append(box(x0, x0 + 90, FL + 45, TPL - 90, z, z + 45, 1))
    # 2..8 roof trusses, one order each
    def top_y(x):                               # top of the top chord at x (also past the walls, in the eaves)
        return TPL + 140 + min(x, SP - x) * PITCH
    zs = list(range(300, LZ, 900))
    for k, z in enumerate(zs):
        o = 2 + k; zc = z + 22
        P.append(box(0, SP, TPL, TPL + 90, z, z + 45, o))                                     # bottom chord
        for xe in (-OV, SP + OV):                                                             # top chords
            P.append(member3d((xe, top_y(xe) - 45, zc), (SP / 2, top_y(SP / 2) - 45, zc), 45, 90, o))
        P.append(member3d((SP / 2, TPL + 90, zc), (SP / 2, top_y(SP / 2) - 90, zc), 45, 70, o))  # king post
        for xa in (SP * 0.25, SP * 0.75):
            P.append(member3d((SP / 2, TPL + 90, zc), (xa, top_y(xa) - 90, zc), 45, 70, o))
            P.append(member3d((xa, TPL + 90, zc), (xa, top_y(xa) - 90, zc), 45, 70, o))
    o = 2 + len(zs)                              # 9
    # tie-down straps down the inside face of both walls at every truss (drawn a bit chunky so they read)
    for z in zs:
        for x in (100, SP - 100):
            P.append(member3d((x, TPL + 160, z + 22), (x, TPL - 700, z + 22), 90, 16, o, "steel"))
    o += 1                                       # 10 new battens (wide spacing) over both slopes
    for d in range(0, int(SP / 2 + OV), 900):
        for side in (0, 1):
            x = -OV + 150 + d if side == 0 else SP + OV - 150 - d
            if not -OV < x < SP + OV or abs(x - SP / 2) < 150: continue
            y = top_y(x)
            P.append(box(x - 30, x + 30, y, y + 40, -150, LZ + 150, o, "steel"))
    o += 1                                       # 11 foil blanket over the far part only (near part left open)
    ZS = 3450                                    # sheets + blanket cover z = -150 .. ZS (the far half)
    yr = top_y(SP / 2) + 40
    ye = top_y(-OV) + 40
    for xe in (-OV, SP + OV):
        P.append(member3d((xe, ye + 12, (ZS - 150) / 2), (SP / 2, yr + 12, (ZS - 150) / 2), ZS + 150, 20, o, "board"))
    o += 1                                       # 12..14 steel sheets, one pair (both slopes) per order
    W3 = (ZS + 150) / 3
    for k in range(3):
        zc = -150 + W3 * (k + 0.5)
        for xe in (-OV - 60, SP + OV + 60):
            P.append(member3d((xe, ye + 30 - 60 * PITCH, zc), (SP / 2, yr + 40, zc), W3 - 40, 40, o, "steel"))
        o += 1
    # 15 ridge capping over the sheets
    P.append(member3d((SP / 2, yr + 90, -150), (SP / 2, yr + 90, ZS), 500, 70, o, "steel")); o += 1
    # 16 fascias + new gutters along both eaves
    for side in (0, 1):
        x0 = -OV - 40 if side == 0 else SP + OV
        P.append(box(x0, x0 + 40, ye - 260, ye + 10, -150, LZ + 150, o))
        gx = x0 - 160 if side == 0 else x0 + 40
        P.append(box(gx, gx + 160, ye - 320, ye - 120, -150, LZ + 150, o, "steel"))
    cfg = {"target": (SP / 2, 2300, LZ / 2), "yaw": 40, "pitch": 26, "dist": 30000, "scale": 2.0,
           "cy_hook": 1110, "cy_result": 830, "cy_cover": 1000, "cover_scale": 0.9}
    return P, cfg
