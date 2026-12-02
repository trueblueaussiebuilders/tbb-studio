"""025 Precast stairs: a precast concrete stair flight craned into a stair shaft (structural)."""
import math
from engine.blueprint import *

META = {
    "category": "structural",
    "title": "PRECAST STAIRS",
    "subtitle": "STRUCTURAL  //  TYPICAL AU METHOD",
    "dwg": "025",
    "drawing": "PRECAST STAIR",
    "section_label": "SECTION THROUGH STAIR SHAFT  (NTS)",
    "hook": ["THESE STAIRS", "WERE CRANED IN", "IN ONE PIECE."],
    "hook_sub": "HOW A PRECAST STAIR GOES IN",
    "cover": ["THESE STAIRS", "WERE CRANED IN", "IN ONE PIECE."],
    "question": "Have you ever spotted the joint at each end of a concrete stair? Tell us below.",
    "hook_start": 0.6,                 # frame 0: shaft walls, landings and the first flights already in place
    "hook_hot": [3, 5, 7, 9],          # hook callout: the four precast flights (the parts that were craned in)
    "hook_tag": "PRECAST FLIGHTS",    # hook tag: names the callout parts on the model
    "xray": {"after_step": 6, "upto": 4, "hot": [3]},    # first flight seated; the rest of the core still to come
    "steps": [
        ("SHAFT WALLS", "The stair shaft walls go up first. These are usually concrete core walls."),
        ("LANDINGS", "Landings go in at each end, each with a ledge ready to carry the stairs."),
        ("MADE OFF-SITE", "The flight is cast in a factory mould, steps and all, then trucked to site."),
        ("CRANE LIFT", "A crane lifts the flight by its lifting points and lowers it into the shaft."),
        ("BEARING PADS", "Bearing pads go on the ledges, so the flight never sits concrete on concrete."),
        ("LAND + LOCATE", "The flight is lowered onto the pads. Steel dowels go into holes at each end."),
        ("GROUT", "The dowel holes are filled with grout, locking the flight in place."),
        ("HANDRAILS", "Handrails go on, and the stair can be used straight away."),
    ],
    "result": "No stair formwork on site. The whole flight was craned in, in one piece.",
}

NARRATION = {
    "hook": "These concrete stairs were craned in, in one piece.",
    "steps": [
        "First, the walls of the stair shaft go up. These are usually concrete core walls.",
        "Landings go in at each end. Each one has a ledge, ready to carry the stairs.",
        "The flight of stairs is cast in a factory mould, steps and all. Then it's trucked to site.",
        "A crane lifts the flight by its cast-in lifting points. It's lowered into the shaft.",
        "Bearing pads go on the ledges. The flight sits on these, not straight on the concrete.",
        "The flight is lowered onto the pads. Often, steel dowels at each end go into holes in the flight.",
        "The dowel holes are filled with grout. That locks the flight in place.",
        "Handrails go on, and the stair can be used straight away. No more ladders between floors.",
    ],
    "result": "There's no stair formwork on site. The whole flight was craned in, in one piece.",
    "end": "Follow for more.",
}

CAPTION = """These stairs were craned in, in one piece 👇 How a precast stair goes in.

Typical: in many Australian apartment, office and commercial buildings, the concrete stair flights are precast. Each flight is cast in a steel mould in a factory, steps and all, then trucked to site and craned into the stair shaft as the building goes up. The landings are built first, either cast in place or precast, with ledges (nibs or corbels) or steel brackets to carry each end of the flight. Bearing strips or pads are set on the ledges so the flight doesn't bear concrete on concrete. The flight is lowered onto them and located, commonly with steel dowels that go into holes or sleeves in the flight, which are then grouted. Temporary or permanent handrails go on and the stair can be used for access almost straight away, instead of ladders or temporary stairs.
Flight sizes, rises and goings, bearing details, connections and lifting points all depend on the building code, the precaster's details and the engineer's design.
Typical only. Your engineer's design governs.

#precast #stairs #concrete #structuralengineering #construction #builder #australia #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS)
WL = (100, 135)                       # left shaft wall
WR = (945, 980)                       # right shaft wall
W_TOP, W_BOT = 560, 1205              # wall top / bottom on the drawing
LL_TOP, LL_BOT = 1100, 1180           # lower landing top / underside
LEDGE_L = (268, 303, 1146)            # lower ledge: x0, x1, top
UL_TOP, UL_BOT = 740, 815             # upper landing top / underside
LEDGE_U = (742, 774, 786)             # upper ledge: x0, x1, top
RISE, GOING, NR = 45, 55, 8           # riser height, going, number of risers (on the drawing)
X1 = 305                              # first riser
DOWELS = [288, 758]                   # dowel x at each end


def flight_pts(dx=0.0, dy=0.0):
    """Outline of the precast flight (closed). dy < 0 = lifted above its seat."""
    pts = [(272, LL_TOP)]
    for k in range(NR):
        x = X1 + GOING * k
        y = LL_TOP - RISE * k
        pts += [(x, y), (x, y - RISE)]
        if k < NR - 1:
            pts.append((x + GOING, y - RISE))
    pts += [(772, UL_TOP), (772, UL_TOP + 40), (745, UL_TOP + 40), (X1, LL_TOP + 40), (272, LL_TOP + 40), (272, LL_TOP)]
    return [(x + dx, y + dy) for x, y in pts]


def inside_flight(x, y):
    """Point inside the seated flight (for the concrete stipple)."""
    if not 272 < x < 772: return False
    soffit = min(LL_TOP + 40, LL_TOP + 40 - (x - X1) * RISE / GOING) if x > X1 else LL_TOP + 40
    if x > 745: soffit = UL_TOP + 40
    k = min(NR - 1, max(0, int((x - X1) // GOING))) if x >= X1 else -1
    top = LL_TOP if x < X1 else (UL_TOP if x >= X1 + GOING * (NR - 1) else LL_TOP - RISE * (k + 1))
    return top + 3 < y < soffit - 3


def lower_landing_pts():
    x0, x1, yl = LEDGE_L
    return [(WL[1], LL_TOP), (x0, LL_TOP), (x0, yl), (x1, yl), (x1, LL_BOT), (WL[1], LL_BOT), (WL[1], LL_TOP)]


def upper_landing_pts():
    x0, x1, yl = LEDGE_U
    return [(x0, yl), (x1, yl), (x1, UL_TOP), (WR[0], UL_TOP), (WR[0], UL_BOT), (x0, UL_BOT), (x0, yl)]


WALL_CONC = [concrete_points(251, WL[0], W_TOP, WL[1], W_BOT, 40), concrete_points(252, WR[0], W_TOP, WR[1], W_BOT, 40)]
LAND_CONC = concrete_points(253, WL[1], LL_TOP, LEDGE_L[1], LL_BOT, 40,
                            inside=lambda x, y: x < LEDGE_L[0] - 3 or y > LEDGE_L[2] + 3) + \
    concrete_points(254, LEDGE_U[0], UL_TOP, WR[0], UL_BOT, 60, inside=lambda x, y: x > LEDGE_U[1] + 3 or y > LEDGE_U[2] + 3)
FLIGHT_CONC = concrete_points(255, 272, UL_TOP, 772, LL_TOP + 40, 260, inside=inside_flight)
LIFT_PTS = [(387, LL_TOP - 2 * RISE), (662, LL_TOP - 7 * RISE)]     # cast-in lifting points (tread tops)
HOOK = (525, 700)                                                   # crane hook when the flight is seated


def fill_poly(ctx, pts, col, alpha):
    ctx.set_source_rgba(*col, alpha); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.fill()


def arrow(ctx, x0, y0, x1, y1, col, p=1.0, a=1.0, head=14, width=4):
    if p <= 0: return
    xe, ye = x0 + (x1 - x0) * p, y0 + (y1 - y0) * p
    polyline(ctx, [(x0, y0), (xe, ye)], 1, col, width, alpha=a)
    ang = math.atan2(ye - y0, xe - x0)
    fill_poly(ctx, [(xe, ye), (xe - head * math.cos(ang - 0.5), ye - head * math.sin(ang - 0.5)),
                    (xe - head * math.cos(ang + 0.5), ye - head * math.sin(ang + 0.5))], col, a)


def ring(ctx, x, y, k, col):
    """Expanding ring (a 'touch down' flash)."""
    if not 0 < k < 1: return
    ctx.set_source_rgba(*col, 0.9 * (1 - k)); ctx.set_line_width(3)
    ctx.arc(x, y, 8 + 34 * k, 0, 2 * math.pi); ctx.stroke()


def flight_dy(t, tl):
    """Height of the flight above its seat: high in the factory (step 3), lowered by the crane (step 4), hovering
    over the pads (step 5), set down at the start of step 6."""
    s4, s6 = tl.s(4), tl.s(6)
    if t < s4 + 0.3: return -300.0
    if t < s6: return -300 + 210 * prog(t, s4 + 0.3, 2.6)
    return -90 * (1 - prog(t, s6 + 0.6, 1.3))


def draw_flight(ctx, t, tl, col, dy, fill=1.0, alpha=1.0, conc=1.0):
    pts = flight_pts(0, dy)
    fill_poly(ctx, pts, BG, alpha)
    if conc > 0:
        ctx.save(); ctx.translate(0, dy)
        draw_concrete(ctx, FLIGHT_CONC, WHITE, 0.35 * conc * alpha)
        ctx.restore()
    polyline(ctx, pts, fill, col, 3, alpha=alpha)
    # dowel holes through the end nibs (dashed)
    if fill >= 1:
        for x, y0 in ((DOWELS[0], LL_TOP), (DOWELS[1], UL_TOP)):
            polyline(ctx, rect_pts(x - 7, y0 + dy, x + 7, y0 + 40 + dy), 1, col, 1.6, alpha=0.7 * alpha, dash=[5, 4])


def draw_section(ctx, t, tl):
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0

    # ---- 1 shaft walls rise from the bottom
    c1 = tl.col(1, t)
    kw = prog(t, s1 + 0.1, 1.2)
    if kw > 0:
        yt = W_BOT - (W_BOT - W_TOP) * kw
        for (a, b), pts in zip((WL, WR), WALL_CONC):
            fill_poly(ctx, rect_pts(a, yt, b, W_BOT)[:4], BG, 1)
            clip_rect(ctx, a, yt, b, W_BOT); draw_concrete(ctx, pts, WHITE, 0.45); ctx.restore()
            polyline(ctx, [(a, W_BOT), (a, yt), (b, yt), (b, W_BOT)], 1, c1, 3)
    dim_h(ctx, 470, WL[1], WR[0], "STAIR SHAFT", prog(t, s1 + 1.4, 0.8) * gone(t, s3 + 0.2))
    label(ctx, clamp((t - s1 - 1.0) / 0.7), c1, (WL[1], 640), (300, 560), "CORE WALL", a=gone(t, s2 + 0.3))
    label(ctx, clamp((t - s1 - 1.4) / 0.7), c1, (WR[0], 640), (780, 560), "CORE WALL", anchor="r", a=gone(t, s2 + 0.3))

    # ---- 2 landings at each end, with the ledges that will carry the flight
    c2 = tl.col(2, t)
    for i, (pts, t0) in enumerate(((lower_landing_pts(), s2 + 0.2), (upper_landing_pts(), s2 + 0.6))):
        k = prog(t, t0, 0.8)
        if k <= 0: continue
        fill_poly(ctx, pts[:-1], BG, k)
        polyline(ctx, pts, k, c2, 3)
    kc = prog(t, s2 + 1.0, 0.5)
    if kc > 0:
        draw_concrete(ctx, LAND_CONC, WHITE, 0.4 * kc)
    kl = prog(t, s2 + 1.6, 0.5)
    if kl > 0 and t < s5 + 0.5:                         # the ledges glow until the pads go on
        a_ = kl * gone(t, s5)
        for x0, x1, y in (LEDGE_L, LEDGE_U):
            polyline(ctx, [(x0, y), (x1, y)], 1, ORANGE, 5, alpha=a_)
    label(ctx, clamp((t - s2 - 1.2) / 0.7), c2, (200, LL_TOP), (160, 1010), "LANDING", a=gone(t, s3 + 0.3))
    label(ctx, clamp((t - s2 - 1.6) / 0.7), c2, (860, UL_TOP), (930, 650), "LANDING", anchor="r", a=gone(t, s3 + 0.3))
    label(ctx, clamp((t - s2 - 2.2) / 0.7), c2, (LEDGE_U[0] + 16, LEDGE_U[2]), (930, 900), "LEDGE", anchor="r",
          a=gone(t, s3 + 0.3))

    # ---- 3 the flight is cast in a factory mould (drawn high above its seat), 4 craned down, 6 set on the pads
    c3 = tl.col(3, t)
    dy = flight_dy(t, tl)
    kf = prog(t, s3 + 0.2, 1.0)
    if kf > 0:
        km = prog(t, s3 + 0.1, 0.6) * (1 - prog(t, s4 + 0.1, 0.5))       # the mould: open box under the flight
        if km > 0:
            mp = [(262, LL_TOP + dy - 30), (262, LL_TOP + 50 + dy), (X1 - 4, LL_TOP + 50 + dy),
                  (749, UL_TOP + 50 + dy), (782, UL_TOP + 50 + dy), (782, UL_TOP + dy - 30)]
            polyline(ctx, mp, km, BLUE, 4, alpha=0.9)
        kconc = prog(t, s3 + 1.3, 1.0)
        col = c3
        if s4 <= t < s6: col = tl.col(4, t)                              # orange while it's on the crane
        elif t >= s6: col = mix(ORANGE, WHITE, clamp((t - s6 - 1.9) / 0.6))   # and while it's set down
        if t >= r0: col = mix(WHITE, ORANGE, prog(t, r0 + 0.2, 0.5))
        draw_flight(ctx, t, tl, col, dy, fill=kf, conc=kconc)
    label(ctx, clamp((t - s3 - 0.9) / 0.7), c3, (700, UL_TOP - 300 + 4), (930, 560), "PRECAST FLIGHT", anchor="r",
          a=gone(t, s4 + 0.3))
    label(ctx, clamp((t - s3 - 1.9) / 0.7), c3, (600, 612), (930, 900), "FACTORY MOULD", anchor="r",
          a=gone(t, s4 + 0.2))

    # ---- 4 crane: hook line from above, two slings to the cast-in lifting points
    c4 = tl.col(4, t)
    kh = prog(t, s4, 0.5) * (1 - prog(t, s6 + 2.0, 0.5))
    if kh > 0:
        hx, hy = HOOK[0], HOOK[1] + dy
        polyline(ctx, [(hx, 398), (hx, hy - 20)], 1, c4, 3, alpha=kh)
        polyline(ctx, [(hx - 12, hy - 20), (hx + 12, hy - 20), (hx + 12, hy), (hx, hy + 12), (hx - 12, hy)], 1, c4, 3,
                 alpha=kh)
        if hy + 12 > 405:
            for lx, ly in LIFT_PTS:
                polyline(ctx, [(hx, hy + 10), (lx, ly + dy)], 1, c4, 2.2, alpha=kh)
                dot(ctx, lx, ly + dy, 6, c4, kh)
    label(ctx, clamp((t - s4 - 1.2) / 0.7), c4, (LIFT_PTS[0][0], LIFT_PTS[0][1] + dy), (160, 700), "LIFTING POINT",
          a=gone(t, s5 + 0.3))

    # ---- 5 bearing pads on the ledges
    c5 = tl.col(5, t)
    for i, (x0, x1, y) in enumerate((LEDGE_L, LEDGE_U)):
        k = prog(t, s5 + 0.3 + 0.4 * i, 0.4)
        if k <= 0: continue
        pts = rect_pts(x0 + 8, y - 6 * k, x1 - 4, y)
        fill_poly(ctx, pts[:4], BLUE, 0.7)
        polyline(ctx, pts, 1, c5, 2)
    label(ctx, clamp((t - s5 - 1.2) / 0.7), c5, (LEDGE_U[0] + 18, LEDGE_U[2] - 3), (930, 900), "BEARING PAD",
          anchor="r", a=gone(t, s6 + 0.3))

    # ---- 6 dowels stand up out of the ledges; the flight comes down over them
    c6 = tl.col(6, t)
    for i, (x, y0) in enumerate(((DOWELS[0], LEDGE_L[2]), (DOWELS[1], LEDGE_U[2]))):
        k = prog(t, s6 + 0.1 + 0.2 * i, 0.4)
        if k <= 0: continue
        top = y0 - 6 - 40 * k
        fill_poly(ctx, rect_pts(x - 3, top, x + 3, y0 + 20)[:4], c6, 0.95)
    for x, y in ((DOWELS[0], LL_TOP + 40), (DOWELS[1], UL_TOP + 40)):
        ring(ctx, x, y, (t - s6 - 1.9) / 0.6, ORANGE)
    label(ctx, clamp((t - s6 - 1.4) / 0.7), c6, (DOWELS[1] + 3, UL_TOP + 8), (930, 960), "STEEL DOWEL", anchor="r",
          a=gone(t, s7 + 0.3))
    label(ctx, clamp((t - s6 - 2.0) / 0.7), c6, (LEDGE_L[0] + 10, LL_TOP + 40), (160, 1010), "SEATED", a=gone(t, s7 + 0.3))

    # ---- 7 grout fills the dowel holes from the bottom up
    c7 = tl.col(7, t)
    for i, (x, y0) in enumerate(((DOWELS[0], LL_TOP), (DOWELS[1], UL_TOP))):
        k = prog(t, s7 + 0.2 + 0.4 * i, 0.9)
        if k <= 0: continue
        fill_poly(ctx, rect_pts(x - 7, y0 + 40 - 40 * k, x + 7, y0 + 40)[:4], c7, 0.8)
    label(ctx, clamp((t - s7 - 1.0) / 0.7), c7, (DOWELS[1], UL_TOP + 12), (930, 1020), "GROUTED", anchor="r",
          a=gone(t, s8 + 0.3))

    # ---- 8 handrail along the nosings, then someone walks up it straight away
    c8 = tl.col(8, t)
    kr = prog(t, s8 + 0.2, 0.9)
    if kr > 0:
        rail = [(X1 - 20, LL_TOP - 100), (X1 + GOING * (NR - 1) + 10, UL_TOP - 100), (772, UL_TOP - 100)]
        polyline(ctx, rail, kr, c8, 3)
        for k in (0, 3, 7):
            x = X1 + GOING * k + 20
            y = LL_TOP - RISE * (k + 1)
            polyline(ctx, [(x, y), (x, y - 100)], prog(t, s8 + 0.5 + 0.1 * k, 0.4), c8, 2.5)
    kwk = clamp((t - s8 - 1.6) / 2.2)
    if 0 < kwk and t < r0 + 0.3:
        j = kwk * NR                                  # a person (dot) climbs one riser at a time
        k = min(NR - 1, int(j)); f = j - k
        x = X1 - 20 + GOING * (k + ease(f))
        y = LL_TOP - RISE * (k + ease(clamp(f * 2))) - 24
        dot(ctx, x, y, 10, ORANGE, 1.0)
    label(ctx, clamp((t - s8 - 0.9) / 0.7), c8, (X1 + GOING * 6, UL_TOP - 55), (930, 600), "HANDRAIL", anchor="r",
          a=gone(t, r0))
    stamp(ctx, "IN USE", 360, 560, prog(t, s8 + 2.2, 0.4) * gone(t, r0, 0.4), ORANGE)

    # ---- result: both ends bear on the pads, the whole flight glows as one piece
    ka = prog(t, r0 + 0.3, 0.4)
    if ka > 0:
        for j, (x, y) in enumerate(((DOWELS[0] - 4, LL_TOP), (DOWELS[1] + 4, UL_TOP))):
            ph = (t * 1.2 + j * 0.5) % 1
            arrow(ctx, x, y - 120 + 20 * ph, x, y - 40 + 20 * ph, ORANGE, 1, a=ka * (0.5 + 0.5 * math.sin(math.pi * ph)))
    pt = prog(t, r0 + 0.8, 0.5)
    if pt > 0:
        text(ctx, "CRANED IN. ONE PIECE.", 540, 560, 34, ORANGE, alpha=pt, bold=True, anchor="c")


# ---------------------------------------------------------------- 3D model (mm): a dog-leg precast stair core, two floors
def model3d():
    from engine.three_d import box, member3d
    P = []
    LX, LZ = 4600, 2500                    # shaft inside: length (x), width (z)
    FF = 3000                              # floor to floor
    NRS, RS, GO = 9, FF / 2 / 9, 250       # risers per flight, rise, going
    LAND = 1200                            # landing depth
    LW = (LZ - 100) / 2                    # flight width (two lanes, 100 gap)
    g_ = box(-1600, LX + 1400, -300, 0, -1500, LZ + 1500, 0, "ground"); g_.base = True; P.append(g_)
    # 1 core walls: back (far, z < 0) and the end wall (x > LX), cut low at the near end so the stairs show
    TOPW = 2 * FF + 300
    P.append(box(-200, LX + 200, 0, TOPW, -200, 0, 1, "concrete"))
    P.append(box(LX, LX + 200, 0, TOPW, 0, LZ, 1, "concrete"))
    P.append(box(-200, 0, 0, TOPW, -200, LZ * 0.35, 1, "concrete"))

    def flight(y0, x_start, direction, z0, order):
        """One precast flight: a sloped waist slab + the steps on top (all one order)."""
        run = GO * (NRS - 1)
        xa, xb = x_start, x_start + direction * run
        zc = z0 + LW / 2
        # waist slab along the pitch
        P.append(member3d((xa - direction * 150, y0 - 120, zc), (xb + direction * 150, y0 + FF / 2 - 120 - RS, zc),
                          LW, 200, order, "precast"))
        for i in range(NRS - 1):
            x0 = xa + direction * GO * i
            x1 = x0 + direction * GO
            yt = y0 + RS * (i + 1)
            P.append(box(min(x0, x1), max(x0, x1), yt - RS - 140, yt, z0, z0 + LW, order, "precast"))

    def landing(y, x0, x1, order):
        P.append(box(x0, x1, y - 200, y, 0, LZ, order, "concrete"))

    o = 2
    landing(150, 0, LAND, o)                                          # 2 ground landing
    for lvl in range(2):
        y0 = 150 + FF * lvl
        flight(y0, LAND, 1, 0, o + 1)                                 # up along the near lane (+x)
        landing(y0 + FF / 2, LAND + GO * (NRS - 1), LX, o + 2)         # half landing at the end wall
        flight(y0 + FF / 2, LAND + GO * (NRS - 1), -1, LW + 100, o + 3)   # back along the far lane (-x)
        landing(y0 + FF, 0, LAND, o + 4)                              # floor landing
        o += 4
    # 11 handrails (steel) on the inner edge of the flights + posts
    for lvl in range(2):
        y0 = 150 + FF * lvl
        for (ya, yb, xa, xb, z) in ((y0, y0 + FF / 2, LAND, LAND + GO * (NRS - 1), LW + 30),
                                    (y0 + FF / 2, y0 + FF, LAND + GO * (NRS - 1), LAND, LW + 70)):
            P.append(member3d((xa, ya + 900, z), (xb, yb + 900, z), 50, 50, o, "steel"))
            for f in (0.0, 0.5, 1.0):
                x = xa + (xb - xa) * f; y = ya + (yb - ya) * f
                P.append(member3d((x, y, z), (x, y + 900, z), 40, 40, o, "steel"))
    cfg = {"target": (LX / 2, FF, LZ / 2), "yaw": 32, "pitch": 22, "dist": 30000, "scale": 2.6,
           "cy_hook": 1112, "cy_result": 830, "cy_cover": 985, "cover_scale": 0.85}
    return P, cfg
