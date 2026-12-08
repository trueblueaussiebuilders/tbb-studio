"""032 Suspended ceiling: an exposed-grid ceiling hung from the structure above, with lay-in tiles (commercial)."""
import math
from engine.blueprint import *

META = {
    "category": "commercial",
    "title": "SUSPENDED CEILING",
    "subtitle": "COMMERCIAL  //  TYPICAL AU METHOD",
    "dwg": "032",
    "drawing": "SUSPENDED CEILING",
    "section_label": "SECTION THROUGH CEILING  (NTS)",
    "hook": ["THESE TILES", "AREN'T FIXED", "AT ALL."],
    "hook_sub": "HOW A SUSPENDED CEILING GOES IN",
    "cover": ["THESE TILES", "AREN'T FIXED", "AT ALL."],
    "question": "Ever lifted a ceiling tile to see what's up there? Tell us below.",
    "hook_start": 1.0,                 # frame 0: the finished ceiling (the claim is the tiles, the last thing in)
    "hook_hot": [8],                   # hook callout: the tiles
    "hook_tag": "LAY-IN TILES",       # hook tag: names the callout parts on the model
    "xray": {"after_step": 5, "upto": 6, "hot": [5, 6]},       # grid hung; bracing, fittings and tiles to come
    "focus": {5: (540, 805, 1.0)},     # detail A spans the room below the ceiling
    "steps": [
        ("LASER + WALL ANGLE", "A laser sets the ceiling height. Steel angle is fixed to the walls."),
        ("SERVICES FIRST", "Ducts, pipes and cables go into the ceiling space first."),
        ("HANGERS", "Hangers are fixed to the structure above and drop to the ceiling line."),
        ("MAIN TEES", "Main tees hang from the hangers. Each one is levelled to the laser."),
        ("CROSS TEES", "Cross tees click in between the mains, making the grid."),
        ("BRACING", "Where the design needs it, brace wires stop the grid swaying."),
        ("LIGHTS + VENTS", "Light fittings and air vents drop into grid openings."),
        ("TILES DROP IN", "Tiles tilt up through the grid and drop in. Gravity holds them."),
    ],
    "result": "Hung from above, gridded in steel. The tiles just sit on top.",
}

NARRATION = {
    "hook": "These ceiling tiles aren't fixed at all. They just sit there.",
    "steps": [
        "A laser sets the ceiling height. A steel angle is fixed around the walls at that line.",
        "Ducts, pipes and cables go into the ceiling space first.",
        "Hangers are fixed to the structure above. They drop down to the ceiling line.",
        "Main tees hang from the hangers. Each one is levelled to the laser.",
        "Cross tees click in between the main tees. Together they make the grid.",
        "Where the design needs it, brace wires stop the grid from swaying.",
        "Light fittings and air vents drop into openings in the grid.",
        "Last, the tiles are tilted up through the grid, and dropped in. Gravity holds them there.",
    ],
    "result": "Hung from above, and gridded in steel. The tiles just sit on top.",
    "end": "Follow for more.",
}

CAPTION = """These ceiling tiles aren't fixed at all 👇 How a suspended ceiling goes in.

Typical: many Australian offices, schools and shops have an exposed-grid suspended ceiling. The installer sets the ceiling height with a laser and fixes a perimeter wall angle around the room at that line. Services in the ceiling space (ducts, sprinkler pipes, cable trays) are usually roughed in first. Hangers (rods or wires) are fixed to the structure above at regular spacings, and the main tees hang from them and are levelled to the laser. Cross tees click into slots in the main tees to form the grid, commonly 1200 x 600 or 600 x 600. Where the ceiling design calls for it, bracing is added so the grid can't sway, for example in an earthquake. Light fittings and air diffusers are set into the grid, then the tiles are tilted up through the openings and dropped onto the grid's flanges, with cut tiles at the edges. Standard lay-in tiles simply rest on the grid, which is why they lift out for access to the services above. Hold-down clips are added where the design needs them, for example near external doors where wind can lift tiles.
Hanger spacing, bracing, grid and tile types come from the ceiling system and the ceiling design (in Australia, AS/NZS 2785 covers suspended ceilings).
Typical only. Your engineer's design governs.

#suspendedceiling #ceilings #fitout #commercialconstruction #construction #australia #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS): section across the main tees
SL0, SL1 = 420, 470                   # slab above (top, soffit)
XR = 1010                             # drawing cut at the right
WX0, WX1 = 70, 100                    # wall on the left (stud wall, lined)
FLOOR = 1190
CY = 900                              # ceiling line (underside of the grid)
MX = [230, 410, 590, 770, 950]        # main tees (and the steel beams above them)
BT, BB = SL1, 560                     # beams: top (under the slab), bottom flange
BW = 34                               # beam half flange width
HB = 852                              # hanger bottom (the main tee's bulb)
TT, TB = 885, 897                     # tile top / bottom (tiles rest on the tee flanges)
FW = 14                               # tee flange half width
# bays between the mains (A cut tile at the wall, F cut by the drawing edge)
BAYS = [(WX1 + 30, MX[0] - FW), (MX[0] + FW, MX[1] - FW), (MX[1] + FW, MX[2] - FW), (MX[2] + FW, MX[3] - FW),
        (MX[3] + FW, MX[4] - FW), (MX[4] + FW, XR)]
TILE_BAYS = [0, 1, 3, 5]              # bays that get tiles (2 has a light, 4 an air vent); 3 is the hero drop
PIPE = (680, 640, 16)                 # sprinkler pipe (between the beams at 590 and 770)
TRAY = (455, 545, 600)                # cable tray x0, x1, y
DUCT = (812, 908, 612, 712)           # duct between the beams at 770 and 950
LIGHT = (MX[1] + 18, MX[2] - 18, 850)  # light fitting x0, x1, top
VENT = (MX[3] + 30, MX[4] - 30, 846)  # air vent plenum x0, x1, top
LASER_X = 300

SLAB_PTS = concrete_points(3201, 64, SL0 + 4, XR - 4, SL1 - 4, 150)


def fill_poly(ctx, pts, col, alpha):
    ctx.set_source_rgba(*col, alpha); ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.fill()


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


def wavy(x0, y0, x1, y1, amp=5, n=7):
    """A wavy line (flexible duct / cable) from (x0, y0) to (x1, y1)."""
    pts = []
    for i in range(n * 4 + 1):
        u = i / (n * 4)
        x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * u
        L = math.hypot(x1 - x0, y1 - y0) or 1
        o = amp * math.sin(u * n * 2 * math.pi)
        pts.append((x + o * (y1 - y0) / L * -1, y + o * (x1 - x0) / L))
    return pts


def tee(ctx, x, col, alpha=1.0, dy=0.0):
    """Main tee in section: bulb, web and flange (exaggerated)."""
    if alpha <= 0: return
    fill_poly(ctx, rect_pts(x - 5, HB - 6 + dy, x + 5, HB + 8 + dy)[:4], col, alpha)
    polyline(ctx, [(x, HB + 8 + dy), (x, CY - 3 + dy)], 1, col, 3, alpha=alpha)
    fill_poly(ctx, rect_pts(x - FW, CY - 4 + dy, x + FW, CY + dy)[:4], col, alpha)


def tile(ctx, cx, cy, L, ang, col, alpha=1.0, fillk=0.14):
    """A ceiling tile (section) centred at (cx, cy), length L, rotated ang."""
    if alpha <= 0: return
    c, s = math.cos(ang), math.sin(ang)
    h = (TB - TT) / 2
    pts = [(cx + dx * c - dy * s, cy + dx * s + dy * c) for dx, dy in ((-L / 2, -h), (L / 2, -h), (L / 2, h), (-L / 2, h))]
    fill_poly(ctx, pts, mix(BG, col, fillk), alpha)
    polyline(ctx, pts + [pts[0]], 1, col, 2.5, alpha=alpha)
    for k in (0.25, 0.5, 0.75):                                   # fissured face (dots along the underside)
        x = cx + (-L / 2 + L * k) * c - h * 0.3 * s; y = cy + (-L / 2 + L * k) * s + h * 0.3 * c
        dot(ctx, x, y, 1.8, col, 0.7 * alpha)


def ibeam(ctx, x, col, alpha=1.0):
    fill_poly(ctx, rect_pts(x - BW, BT, x + BW, BT + 10)[:4], mix(BG, col, 0.1), alpha)
    polyline(ctx, rect_pts(x - BW, BT, x + BW, BT + 10), 1, col, 2, alpha=alpha)
    polyline(ctx, rect_pts(x - 5, BT + 10, x + 5, BB - 10), 1, col, 2, alpha=alpha)
    fill_poly(ctx, rect_pts(x - BW, BB - 10, x + BW, BB)[:4], mix(BG, col, 0.1), alpha)
    polyline(ctx, rect_pts(x - BW, BB - 10, x + BW, BB), 1, col, 2, alpha=alpha)


# ---------------------------------------------------------------- detail A (room below): plan of the grid
IX0, IY0, IX1, IY1 = 300, 948, 1000, 1180
PM = [380, 560, 740, 920]             # mains in plan (same 180px pitch as the section)
PC = [1012, 1102]                     # cross tees in plan (half the main spacing: 600 vs 1200)


def detail(ctx, t, tl, k):
    a = detail_open(ctx, k, (IX0, IY0, IX1, IY1), src=(MX[2], CY - 20, 30), title="DETAIL A")
    if not a: return
    s5, s6 = tl.s(5), tl.s(6)
    text(ctx, "PLAN OF GRID", IX0 + 16, IY0 + 28, 18, BLUE, bold=True, spacing=1)
    for x in PM:                                                  # mains (already hung)
        polyline(ctx, [(x, IY0 + 40), (x, IY1 - 8)], 1, WHITE, 4)
    for j, y in enumerate(PC):                                    # cross tees click in one bay at a time
        for i in range(len(PM) - 1):
            n = i + j * (len(PM) - 1)
            kc = prog(t, s5 + 0.3 + 0.28 * n, 0.25)
            if kc <= 0: continue
            col = ORANGE if t < s6 else WHITE
            x0, x1 = PM[i] + 4, PM[i + 1] - 4
            xm = (x0 + x1) / 2
            polyline(ctx, [(xm - (xm - x0) * kc, y), (xm + (x1 - xm) * kc, y)], 1, col, 3)
            kf = prog(t, s5 + 0.55 + 0.28 * n, 0.08) * gone(t, s5 + 0.7 + 0.28 * n, 0.2)
            if kf > 0:                                            # click
                for x in (x0, x1):
                    for m in range(4):
                        an = m * math.pi / 2 + 0.78
                        polyline(ctx, [(x + 6 * math.cos(an), y + 6 * math.sin(an)),
                                       (x + 15 * math.cos(an), y + 15 * math.sin(an))], 1, ORANGE, 2, alpha=kf)
    kd = prog(t, s5 + 2.2, 0.6)
    if kd > 0:
        dim_h(ctx, IY0 + 52, PM[1], PM[2], "1200", kd)
        dim_v(ctx, 966, PC[0], PC[1], "600", kd)
    detail_close(ctx, a)


def tile_pose(t, s8):
    """The hero tile (bay 3): tilted up through the opening, turned flat above the grid, dropped onto the flanges."""
    x0, x1 = BAYS[3]
    cx, L = (x0 + x1) / 2, x1 - x0 + 2 * FW - 6
    rest = (TT + TB) / 2
    u1 = prog(t, s8 + 0.2, 0.9)                     # rises from the room, tilted
    u2 = prog(t, s8 + 1.1, 0.5)                     # turns flat above the grid
    u3 = prog(t, s8 + 1.6, 0.35)                    # drops onto the flanges
    y = 1050 + (800 - 1050) * u1 + (rest - 800) * u3
    ang = -0.95 * (1 - u2)
    return cx, y, L, ang


def draw_section(ctx, t, tl):
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0

    # ---- existing: slab above with steel beams, the wall, the floor (white from the start)
    k0 = prog(t, s1 - 0.4, 0.6)
    if k0 > 0:
        fill_poly(ctx, rect_pts(60, SL0, XR, SL1)[:4], BG, k0)
        polyline(ctx, [(XR, SL0), (60, SL0), (60, SL1), (XR, SL1)], 1, WHITE, 3, alpha=k0)
        draw_concrete(ctx, SLAB_PTS, WHITE, 0.45 * k0)
        polyline(ctx, zigzag_v(XR, SL0, SL1), 1, WHITE, 2, alpha=0.8 * k0)
        for x in MX: ibeam(ctx, x, WHITE, 0.9 * k0)
        fill_poly(ctx, rect_pts(WX0, SL1, WX1, FLOOR)[:4], mix(BG, WHITE, 0.05), k0)
        polyline(ctx, rect_pts(WX0, SL1, WX1, FLOOR), 1, WHITE, 2.5, alpha=k0)
        polyline(ctx, [(WX1 - 8, SL1), (WX1 - 8, FLOOR)], 1, WHITE, 1.5, alpha=0.6 * k0)    # lining
        polyline(ctx, [(WX1, FLOOR), (XR, FLOOR)], 1, WHITE, 3, alpha=k0)
        for x in range(WX1 + 10, XR, 30):
            polyline(ctx, [(x, FLOOR + 2), (x - 14, FLOOR + 16)], 1, WHITE, 1.5, alpha=0.4 * k0)
    label(ctx, clamp((t - s1) / 0.7), WHITE, (140, SL1 - 20), (130, 540), "SLAB ABOVE", a=gone(t, s2 + 0.2))

    # ---- 1 laser on a tripod sets the ceiling line, wall angle fixed to the wall
    c1 = tl.col(1, t)
    kl = prog(t, s1 + 0.2, 0.5) * gone(t, s5 + 0.2, 0.5)
    if kl > 0:
        for dx in (-34, 34):
            polyline(ctx, [(LASER_X + dx, FLOOR), (LASER_X, 1080)], 1, ORANGE, 2.5, alpha=kl)
        polyline(ctx, [(LASER_X, 1080), (LASER_X, CY + 24)], 1, ORANGE, 3, alpha=kl)
        fill_poly(ctx, rect_pts(LASER_X - 16, CY + 6, LASER_X + 16, CY + 26)[:4], BG, kl)
        polyline(ctx, rect_pts(LASER_X - 16, CY + 6, LASER_X + 16, CY + 26), 1, ORANGE, 3, alpha=kl)
        kb = prog(t, s1 + 0.7, 0.7)
        if kb > 0:                                                # the laser plane, sweeping out to both sides
            sw = 0.6 + 0.4 * math.sin(t * 9)
            polyline(ctx, [(LASER_X, CY), (LASER_X - (LASER_X - WX1) * kb, CY)], 1, ORANGE, 2, alpha=kl * sw,
                      dash=[10, 7])
            polyline(ctx, [(LASER_X, CY), (LASER_X + (XR - LASER_X) * kb, CY)], 1, ORANGE, 2, alpha=kl * sw,
                      dash=[10, 7])
    ka = prog(t, s1 + 1.6, 0.5)
    if ka > 0:                                                    # wall angle (L) on the wall face
        ca = c1 if t < r0 else WHITE
        fill_poly(ctx, [(WX1, CY - 30), (WX1 + 4, CY - 30), (WX1 + 4, CY - 4), (WX1 + 30, CY - 4), (WX1 + 30, CY),
                        (WX1, CY)], ca, ka)
        kf = prog(t, s1 + 2.0, 0.2) * gone(t, s1 + 2.3, 0.2)
        if kf > 0:                                                # fixing
            dot(ctx, WX1 - 6, CY - 18, 6, ORANGE, kf)
    label(ctx, clamp((t - s1 - 0.8) / 0.7), c1, (LASER_X + 18, CY + 16), (380, 1000), "LASER", a=gone(t, s2 + 0.2))
    label(ctx, clamp((t - s1 - 1.2) / 0.7), c1, (700, CY), (720, 1060), "CEILING LINE", a=gone(t, s2 + 0.2))
    label(ctx, clamp((t - s1 - 1.9) / 0.7), c1, (WX1 + 18, CY - 2), (160, 1130), "WALL ANGLE", a=gone(t, s2 + 0.2))

    # ---- 2 services in the ceiling space: sprinkler pipe, cable tray, duct
    c2 = tl.col(2, t)
    kp = prog(t, s2 + 0.1, 0.5)
    if kp > 0:
        x, y, r = PIPE
        polyline(ctx, [(x, SL1), (x, y - r - 6)], 1, c2, 2, alpha=kp)
        ctx.set_source_rgba(*c2, kp); ctx.set_line_width(3); ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.stroke()
        ctx.new_path(); ctx.arc(x, y, r + 6, 0.15 * math.pi, 0.85 * math.pi); ctx.set_line_width(2); ctx.stroke()
    kt = prog(t, s2 + 0.5, 0.5)
    if kt > 0:
        x0, x1, y = TRAY
        for x in (x0 + 8, x1 - 8):
            polyline(ctx, [(x, SL1), (x, y + 12)], 1, c2, 2, alpha=kt)
        polyline(ctx, [(x0, y - 10), (x0, y + 12), (x1, y + 12), (x1, y - 10)], 1, c2, 3, alpha=kt)
        for x in range(x0 + 16, x1 - 8, 16):
            dot(ctx, x, y + 4, 5, c2, kt)
    kd = prog(t, s2 + 0.9, 0.5)
    if kd > 0:
        x0, x1, y0, y1 = DUCT
        fill_poly(ctx, rect_pts(x0, y0, x1, y1)[:4], BG, kd)
        polyline(ctx, rect_pts(x0, y0, x1, y1), 1, c2, 3, alpha=kd)
        polyline(ctx, [(x0, y0), (x1, y1)], 1, c2, 1.5, alpha=0.7 * kd)
        polyline(ctx, [(x1, y0), (x0, y1)], 1, c2, 1.5, alpha=0.7 * kd)
        for x in (x0 + 10, x1 - 10):
            polyline(ctx, [(x, SL1), (x, y0)], 1, c2, 2, alpha=kd)
    label(ctx, clamp((t - s2 - 0.4) / 0.7), c2, (PIPE[0] - 10, PIPE[1] + 14), (640, 790), "SPRINKLER PIPE", anchor="r",
          a=gone(t, s3 + 0.2))
    label(ctx, clamp((t - s2 - 0.8) / 0.7), c2, (TRAY[0] + 20, TRAY[2] + 12), (380, 700), "CABLES", anchor="r",
          a=gone(t, s3 + 0.2))
    label(ctx, clamp((t - s2 - 1.2) / 0.7), c2, (DUCT[0] + 40, DUCT[3]), (880, 790), "DUCT", anchor="r",
          a=gone(t, s3 + 0.2))

    # ---- 3 hangers: clamped to the beams' bottom flanges, dropping to just above the ceiling line
    c3 = tl.col(3, t)
    for j, x in enumerate(MX):
        kh = prog(t, s3 + 0.3 + 0.25 * j, 0.6)
        if kh <= 0: continue
        ch = c3 if t < r0 else WHITE
        fill_poly(ctx, rect_pts(x - 12, BB, x + 12, BB + 12)[:4], ch, kh)                # beam clamp
        polyline(ctx, [(x, BB + 12), (x, BB + 12 + (HB - 8 - BB - 12) * kh)], 1, ch, 2.5)
        if kh >= 1:                                               # twisted loop at the bottom
            ctx.set_source_rgba(*ch, 1); ctx.set_line_width(2.5); ctx.new_path()
            ctx.arc(x, HB - 14, 6, 0, 2 * math.pi); ctx.stroke()
    label(ctx, clamp((t - s3 - 0.9) / 0.7), c3, (MX[1], 720), (300, 760), "HANGER", anchor="r", a=gone(t, s4 + 0.2))
    label(ctx, clamp((t - s3 - 1.6) / 0.7), c3, (MX[3] + 12, BB + 6), (980, 580), "CLAMP", anchor="r",
          a=gone(t, s4 + 0.2))
    label(ctx, clamp((t - s3 - 1.2) / 0.7), c3, (MX[1] + 30, BB - 5), (560, 520), "STEEL BEAM",
          a=gone(t, s4 + 0.2))

    # ---- 4 main tees hung on the hangers, levelled to the laser
    c4 = tl.col(4, t)
    for j, x in enumerate(MX):
        km = prog(t, s4 + 0.2 + 0.25 * j, 0.4)
        if km <= 0: continue
        lev = prog(t, s4 + 1.6, 0.6)                              # each one nudged level to the laser line
        dy = (1 - lev) * (6 if j % 2 else -6) + (1 - km) * -30
        tee(ctx, x, c4 if t < r0 else WHITE, km, dy)
    kv = prog(t, s4 + 1.4, 0.4) * gone(t, s4 + 2.6, 0.4)
    if kv > 0:                                                    # level check ticks
        for x in MX:
            polyline(ctx, [(x - 22, CY + 12), (x + 22, CY + 12)], 1, ORANGE, 2, alpha=kv)
    label(ctx, clamp((t - s4 - 0.8) / 0.7), c4, (MX[2] + FW, CY - 2), (680, 1060), "MAIN TEE", a=gone(t, s5 - 0.1))
    label(ctx, clamp((t - s4 - 1.6) / 0.7), c4, (MX[4] - 20, CY + 12), (900, 1000), "LEVEL TO LASER", anchor="r",
          a=gone(t, s5 - 0.1))

    # ---- 5 cross tees (seen beyond, running across the section between the mains)
    c5 = tl.col(5, t)
    for i in range(len(MX) - 1):
        kx = prog(t, s5 + 0.3 + 0.3 * i, 0.4)
        if kx <= 0: continue
        cc = c5 if t < r0 else WHITE
        x0, x1 = MX[i] + 6, MX[i + 1] - 6
        polyline(ctx, [(x0, CY - 18), (x0 + (x1 - x0) * kx, CY - 18)], 1, cc, 1.5, alpha=0.8)
        polyline(ctx, [(x0, CY - 2), (x0 + (x1 - x0) * kx, CY - 2)], 1, cc, 1.5, alpha=0.8)
    label(ctx, clamp((t - s5 - 1.2) / 0.7), c5, (MX[1] - 60, CY - 18), (300, 800), "CROSS TEE", anchor="r",
          a=gone(t, s6 + 0.2))
    detail(ctx, t, tl, prog(t, s5 + 0.05, 0.6) * gone(t, s6 - 0.45, 0.45))

    # ---- 6 brace wires from the grid up to the slab (both ways), so it can't sway
    c6 = tl.col(6, t)
    for tx in (120, 340):
        kw = prog(t, s6 + 0.3 + (0.4 if tx > 200 else 0), 0.6)
        if kw > 0:
            cw = c6 if t < r0 else WHITE
            polyline(ctx, [(MX[0], HB - 4), (tx, SL1)], kw, cw, 2.5)
            if kw >= 1:
                fill_poly(ctx, rect_pts(tx - 8, SL1, tx + 8, SL1 + 8)[:4], cw, 1)
    ksw = prog(t, s6 + 1.4, 0.3) * gone(t, s6 + 3.2, 0.4)
    if ksw > 0:                                                   # sway arrows, then a cross through them
        arrow(ctx, [(MX[0] - 10, CY + 40), (MX[0] - 70, CY + 40)], ksw, ORANGE, 3, head=10)
        arrow(ctx, [(MX[0] + 10, CY + 40), (MX[0] + 70, CY + 40)], ksw, ORANGE, 3, head=10)
        kx = prog(t, s6 + 2.0, 0.3)
        if kx > 0:
            polyline(ctx, [(MX[0] - 20, CY + 22), (MX[0] + 20, CY + 58)], kx, ORANGE, 4, alpha=ksw)
            polyline(ctx, [(MX[0] + 20, CY + 22), (MX[0] - 20, CY + 58)], kx, ORANGE, 4, alpha=ksw)
    label(ctx, clamp((t - s6 - 0.9) / 0.7), c6, (300, 620), (380, 700), "BRACE WIRES", a=gone(t, s7 + 0.2))
    label(ctx, clamp((t - s6 - 2.0) / 0.7), c6, (MX[0] + 70, CY + 40), (400, 1000), "NO SWAY", a=gone(t, s7 + 0.2))

    # ---- 7 light fitting (bay 2) and air vent (bay 4) drop in, connected above
    c7 = tl.col(7, t)
    kl7 = prog(t, s7 + 0.2, 0.6)
    if kl7 > 0:
        x0, x1, y0 = LIGHT
        dy = (1 - kl7) * 70
        cl = c7 if t < r0 else WHITE
        fill_poly(ctx, rect_pts(x0, y0 + dy, x1, CY - 4 + dy)[:4], BG, kl7)
        polyline(ctx, rect_pts(x0, y0 + dy, x1, CY - 4 + dy), 1, cl, 3, alpha=kl7)
        for x in range(int(x0) + 14, int(x1) - 6, 18):
            polyline(ctx, [(x, CY - 10 + dy), (x + 8, CY - 10 + dy)], 1, cl, 2, alpha=kl7)
        kc = prog(t, s7 + 0.9, 0.5)
        if kc > 0:
            polyline(ctx, wavy(500, TRAY[2] + 12, 500, y0, amp=4, n=5), kc, cl, 2)
    kv7 = prog(t, s7 + 1.0, 0.6)
    if kv7 > 0:
        x0, x1, y0 = VENT
        dy = (1 - kv7) * 70
        cv = c7 if t < r0 else WHITE
        fill_poly(ctx, [(x0 + 20, y0 + dy), (x1 - 20, y0 + dy), (x1, CY - 4 + dy), (x0, CY - 4 + dy)], BG, kv7)
        polyline(ctx, [(x0 + 20, y0 + dy), (x1 - 20, y0 + dy), (x1, CY - 4 + dy), (x0, CY - 4 + dy),
                       (x0 + 20, y0 + dy)], 1, cv, 3, alpha=kv7)
        for k in range(1, 4):
            xx = x0 + (x1 - x0) * k / 4
            polyline(ctx, [(xx - 8, CY - 6 + dy), (xx + 8, CY - 6 + dy)], 1, cv, 2, alpha=kv7)
        kf = prog(t, s7 + 1.6, 0.6)
        if kf > 0:
            xm = (DUCT[0] + DUCT[1]) / 2
            for o in (-14, 14):
                polyline(ctx, wavy(xm + o, DUCT[3], (x0 + x1) / 2 + o, y0, amp=4, n=6), kf, cv, 2)
    label(ctx, clamp((t - s7 - 0.7) / 0.7), c7, ((LIGHT[0] + LIGHT[1]) / 2, CY), (520, 1000), "LIGHT",
          a=gone(t, s8 + 0.2))
    label(ctx, clamp((t - s7 - 1.4) / 0.7), c7, ((VENT[0] + VENT[1]) / 2, CY), (880, 1060), "AIR VENT", anchor="r",
          a=gone(t, s8 + 0.2))
    label(ctx, clamp((t - s7 - 2.0) / 0.7), c7, ((DUCT[0] + DUCT[1]) / 2 + 14, 780), (1000, 760), "FLEX DUCT",
          anchor="r", a=gone(t, s8 + 0.2))

    # ---- 8 tiles: the hero tile tilts up through bay 3 and drops in; the others drop into their bays
    c8 = tl.col(8, t)
    rest = (TT + TB) / 2
    hot = 0.0
    if t >= r0:                                                   # result: the tiles glow (they just sit there)
        hot = prog(t, r0 + 0.3, 0.5) * gone(t, tl.end0 - 0.6, 0.5)
    for n, b in enumerate(TILE_BAYS):
        x0, x1 = BAYS[b]
        L = x1 - x0 + (2 * FW - 6 if b not in (0, 5) else FW)
        cx = (x0 + x1) / 2 + (FW / 2 if b == 0 else (-FW / 2 if b == 5 else 0))
        col = mix(c8, ORANGE, hot) if t >= r0 else c8
        if b == 3:
            px, py, L3, ang = tile_pose(t, s8)
            if t >= s8 + 0.2:
                tile(ctx, px, py, L3, ang, col, prog(t, s8 + 0.2, 0.3), fillk=0.14 + 0.2 * hot)
            continue
        kt = prog(t, s8 + 2.2 + 0.35 * n, 0.35)
        if kt > 0:
            tile(ctx, cx, rest - 40 * (1 - kt), L, 0, col, kt, fillk=0.14 + 0.2 * hot)
    kg = prog(t, s8 + 2.0, 0.5) * gone(t, tl.end0 - 0.6, 0.5)
    if kg > 0:                                                    # gravity arrows on the tiles
        for b in (1, 3):
            xm = (BAYS[b][0] + BAYS[b][1]) / 2
            arrow(ctx, [(xm, TT - 62), (xm, TT - 6)], kg, ORANGE, 3, head=11)
    label(ctx, clamp((t - s8 - 0.5) / 0.7), c8, (MX[2] + 40, 1000), (560, 1100), "TILT UP", anchor="r",
          a=gone(t, s8 + 1.4, 0.3))
    label(ctx, clamp((t - s8 - 1.9) / 0.7), c8, (BAYS[3][0] + 6, TB), (520, 1000), "DROPS IN", anchor="r",
          a=gone(t, r0 + 0.1))
    label(ctx, clamp((t - s8 - 2.4) / 0.7), c8, ((BAYS[3][0] + BAYS[3][1]) / 2, TT - 50), (820, 790), "GRAVITY",
          a=gone(t, r0 + 0.1))
    label(ctx, clamp((t - s8 - 3.0) / 0.7), c8, (180, TB), (240, 1060), "CUT TILE", a=gone(t, r0 + 0.1))

    # ---- result
    if t >= r0:
        pt = prog(t, r0 + 0.6, 0.5)
        if pt > 0:
            text(ctx, "JUST SITTING THERE.", 540, 1070, 40, ORANGE, alpha=pt, bold=True, anchor="c")


# ---------------------------------------------------------------- 3D model (mm): a room corner with the ceiling going in
def model3d():
    from engine.three_d import box, member3d
    P = []
    X1, Z1 = 4800, 3600                    # ceiling area (left wall at x=0, back wall at z=0)
    CEIL, BEAM_B, BEAM_T = 2700, 3450, 3750
    FL = 1300                              # floor (room height cut short: NTS)
    MAINS = (600, 1800, 3000)              # main tees run along x
    g_ = box(-400, X1 + 300, FL - 250, FL, -400, Z1 + 300, 0, "ground"); g_.base = True; P.append(g_)
    # 1 existing: back + right walls (lined), steel beams over each main, the slab above over the back bay
    P.append(box(0, X1 + 120, FL, BEAM_T, -120, 0, 1, "board"))
    P.append(box(X1, X1 + 120, FL, BEAM_T, 0, Z1, 1, "board"))
    for z in MAINS:
        P.append(box(0, X1, BEAM_B, BEAM_B + 20, z - 70, z + 70, 1, "steel"))
        P.append(box(0, X1, BEAM_T - 20, BEAM_T, z - 70, z + 70, 1, "steel"))
        P.append(box(0, X1, BEAM_B + 20, BEAM_T - 20, z - 8, z + 8, 1, "steel"))
    P.append(box(0, X1 + 120, BEAM_T, BEAM_T + 180, -120, 1200, 1, "concrete"))
    # 2 wall angle around the walls at the ceiling line
    P.append(box(0, X1, CEIL, CEIL + 50, 0, 30, 2, "steel"))
    P.append(box(X1 - 30, X1, CEIL, CEIL + 50, 0, Z1, 2, "steel"))
    # 3 services: duct, sprinkler pipe, cable tray
    P.append(box(0, X1, 3100, 3300, 2250, 2550, 3, "steel"))
    P.append(box(0, X1, 3250, 3330, 1150, 1230, 3, "pipe"))
    P.append(box(0, X1, 3200, 3240, 250, 500, 3, "steel"))
    # 4 hangers: from the beams down to each main, every 1200
    for z in MAINS:
        for x in range(600, X1, 1200):
            P.append(box(x - 18, x + 18, CEIL + 40, BEAM_B, z - 18, z + 18, 4, "steel"))
    # 5 main tees (web + bulb, flange)
    for z in MAINS:
        P.append(box(0, X1, CEIL, CEIL + 60, z - 8, z + 8, 5, "steel"))
        P.append(box(0, X1, CEIL, CEIL + 12, z - 22, z + 22, 5, "steel"))
    # 6 cross tees every 600 between the mains (and the wall-angle bays)
    for x in range(0, X1, 600):
        for z0, z1 in ((30, MAINS[0]), (MAINS[0], MAINS[1]), (MAINS[1], MAINS[2]), (MAINS[2], Z1)):
            P.append(box(x - 8, x + 8, CEIL, CEIL + 45, z0 + 8, z1 - 8, 6, "steel"))
    # 7 brace wires (one splay set) + light fittings + air vents (with flexible ducts up to the duct)
    P.append(member3d((1800, CEIL + 60, 1800), (1100, BEAM_B, 1800), 25, 25, 7, "steel"))
    P.append(member3d((1800, CEIL + 60, 1800), (2500, BEAM_B, 1800), 25, 25, 7, "steel"))
    lights = [(600, 600), (2400, 600), (1200, 1800), (3600, 1800)]
    vents = [(3000, 600), (1800, 1800)]
    for x, z in lights:
        P.append(box(x + 15, x + 585, CEIL - 10, CEIL + 90, z + 25, z + 1175, 7, "glass"))
    for x, z in vents:
        P.append(box(x + 15, x + 585, CEIL - 10, CEIL + 60, z + 25, z + 1175, 7, "steel"))
        P.append(box(x + 150, x + 450, CEIL + 60, CEIL + 220, z + 450, z + 750, 7, "steel"))
        P.append(member3d((x + 300, CEIL + 220, z + 600), (x + 300, 3100, 2400), 140, 140, 7, "pipe"))
    # 8 tiles: every other opening (one tilted, going in; one opening still empty)
    taken = set(lights) | set(vents)
    rows = ((30, MAINS[0]), (MAINS[0], MAINS[1]), (MAINS[1], MAINS[2]), (MAINS[2], Z1))
    for x in range(0, X1, 600):
        for z0, z1 in rows:
            if (x, z0) in taken: continue
            if (x, z0) == (4200, 1800):                        # the tile going in: tilted up through its opening
                L = z1 - z0 - 40
                a = math.radians(32)
                p0 = (x + 300, CEIL + 30, z0 + 20)
                p1 = (x + 300, CEIL + 30 + L * math.sin(a), z0 + 20 + L * math.cos(a))
                P.append(member3d(p0, p1, 560, 25, 8, "board"))
                continue
            if (x, z0) == (3600, 3000): continue                 # still to go in
            x1 = x + 590 if x + 600 < X1 else X1 - 32
            P.append(box(x + 10, x1, CEIL + 8, CEIL + 30, z0 + 18, z1 - 18, 8, "board"))
    cfg = {"target": (2400, 2600, 1800), "yaw": 22, "pitch": 40, "dist": 16000, "scale": 2.1,
           "cy_hook": 1090, "cy_result": 820, "cy_cover": 985, "cover_scale": 0.85}
    return P, cfg
