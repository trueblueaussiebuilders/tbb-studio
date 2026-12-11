"""033 Plasterboard walls: lining a timber-framed wall with plasterboard, glued and screwed (residential)."""
import math
from engine.blueprint import *

META = {
    "category": "residential",
    "title": "PLASTERBOARD WALLS",
    "subtitle": "RESIDENTIAL  //  TYPICAL AU METHOD",
    "dwg": "033",
    "drawing": "PLASTERBOARD WALLS",
    "section_label": "ELEVATION OF WALL  (NTS)",
    "hook": ["THESE WALLS", "ARE MOSTLY", "GLUED ON."],
    "hook_sub": "HOW PLASTERBOARD GOES UP",
    "cover": ["THESE WALLS", "ARE MOSTLY", "GLUED ON."],
    "question": "Ever found the glue blobs behind a wall during a reno? Tell us below.",
    "hook_hot": [3],                   # hook callout: the adhesive daubs on the studs
    "hook_tag": "GLUE DAUBS",          # hook tag: names the callout parts on the model
    "xray": {"after_step": 4, "upto": 3, "hot": [3]},          # daubs on the studs; the sheets still to come
    "focus": {1: (540, 805, 1.0), 5: (540, 805, 1.0)},         # details A and B span half the wall
    "steps": [
        ("FRAME CHECK", "A straightedge checks the studs. Bowed studs are planed or packed."),
        ("BACKING + CABLES", "Extra noggings go in where fittings will hang. Cables are run."),
        ("CEILING FIRST", "Ceiling sheets go up first. Wall sheets hold up their edges."),
        ("GLUE DAUBS", "Daubs of stud adhesive go on each stud behind the sheet."),
        ("TOP SHEET ON", "Lifted hard up to the ceiling and pressed on. The daubs squash flat."),
        ("SCREWS AT EDGES", "Screws around the edges and ends. The glue holds the middle."),
        ("LOWER SHEETS", "The lower sheets go on the same way, with the joints staggered."),
        ("SET + CORNICE", "Joints are taped and set in coats. Cornice is glued on top."),
    ],
    "result_line": "MOSTLY GLUE.",            # carried onto the 3D shot in the result panel
    "result": "A few screws around the edges. The glue does most of the holding.",
}

NARRATION = {
    "hook": "These walls are mostly held on with glue.",
    "steps": [
        "First, a straight edge is run across the studs. Any bowed stud is planed or packed out.",
        "Extra noggings go in where fittings will hang. Cables are run through the frame.",
        "Ceiling sheets go up first. The wall sheets will hold up their edges.",
        "Daubs of stud adhesive go onto each stud behind the sheet.",
        "The top sheet is lifted hard up to the ceiling, and pressed on. The daubs squash flat.",
        "Screws go in around the edges and ends. Across the middle, the glue does the holding.",
        "The lower sheets go on the same way. Their joints are staggered.",
        "The joints are taped and set in coats. Then the cornice is glued on.",
    ],
    "result": "A few screws around the edges. The glue does most of the holding.",
    "end": "Follow for more.",
}

CAPTION = """These walls are mostly glued on 👇 How plasterboard goes up.

Typical: most Australian houses are lined inside with plasterboard, commonly 10 mm on walls, with moisture-resistant board in wet areas. Before lining, the frame is checked with a straightedge and bowed studs are planed or packed so the wall finishes flat. Extra noggings go in behind anything that will hang on the wall later (towel rails, TV brackets, cabinets), and the electrician and plumber rough in. Ceilings are usually sheeted first, so the wall sheets support the ceiling edges. On walls the sheets usually run horizontally, top sheet first, pushed hard up to the ceiling. Daubs of stud adhesive go on the studs across the middle of each sheet, with screws or nails at the sheet ends and edges; the board maker's installation guide sets the daub and fastener spacing. End joints are staggered and kept off the corners of doors and windows where possible. The joints are then taped and set in several coats, screw heads are set, everything is sanded, and cove cornice is stuck on with cornice cement. Wet areas, fire-rated walls and bracing walls have their own fixing rules. In Australia, AS/NZS 2589 covers applying and finishing plasterboard linings.
Typical only. Your engineer's design governs.

#plasterboard #plastering #housebuild #newhome #construction #australia #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS): elevation of the wall face
XL, XR = 92, 1010                      # wall: left (internal corner) and right (cut by the drawing edge)
STUDS = [104, 230, 356, 482, 608, 734, 860, 986]
SW = 9                                 # stud half width (face)
TP0, TP1 = 472, 498                    # top plate
BP0, BP1 = 1122, 1148                  # bottom plate
FLOOR = 1148
CL = 486                               # ceiling line (underside of the ceiling sheet)
J = 815                                # horizontal sheet joint
SB = 1140                              # bottom of the lower sheets (small gap at the floor)
NOG = [(i, 650 + (8 if i % 2 else -8)) for i in range(len(STUDS) - 1)]   # noggings (staggered)
TOP_BUTT, LOW_BUTT = 860, 482          # end joints (staggered: top sheet joins at 860, lower sheet at 482)
TOP_ROWS, LOW_ROWS = (570, 650, 730), (900, 980, 1060)
BACKING = (608, 734, 960)              # extra nogging for a towel rail / TV bracket
GPO = (382, 1000)                      # power point box
SLAB_PTS = concrete_points(3301, XL, FLOOR + 4, XR - 4, 1188, 60)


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


def daub(ctx, x, y, col, alpha=1.0, r=11, squash=0.0):
    """A daub of stud adhesive seen face-on: a blob that spreads a little as the sheet squashes it."""
    if alpha <= 0: return
    r = r * (1 + 0.35 * squash)
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.set_source_rgba(*col, 0.55 * alpha); ctx.fill_preserve()
    ctx.set_source_rgba(*col, alpha); ctx.set_line_width(2); ctx.stroke()


def screw(ctx, x, y, col, alpha=1.0, r=6):
    if alpha <= 0: return
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.set_source_rgba(*BG, alpha); ctx.fill_preserve()
    ctx.set_source_rgba(*col, alpha); ctx.set_line_width(2); ctx.stroke()
    polyline(ctx, [(x - r * 0.6, y), (x + r * 0.6, y)], 1, col, 2, alpha=alpha)
    polyline(ctx, [(x, y - r * 0.6), (x, y + r * 0.6)], 1, col, 2, alpha=alpha)


def sheet(ctx, x0, y0, x1, y1, col, alpha=1.0, fill=0.13):
    if alpha <= 0: return
    fill_poly(ctx, rect_pts(x0, y0, x1, y1)[:4], mix(BG, col, fill), 0.86 * alpha)
    polyline(ctx, rect_pts(x0, y0, x1, y1), 1, col, 2.5, alpha=alpha)


def top_daubs():
    return [(x, y) for x in STUDS if x not in (STUDS[0], TOP_BUTT) for y in TOP_ROWS]


def low_daubs():
    return [(x, y) for x in STUDS if x not in (STUDS[0], LOW_BUTT) for y in LOW_ROWS]


def top_screws():
    pts = [(x, CL + 12) for x in STUDS] + [(x, J - 12) for x in STUDS]
    pts += [(STUDS[0], y) for y in (600, 700)] + [(TOP_BUTT - 9, y) for y in (580, 680)] \
        + [(TOP_BUTT + 9, y) for y in (630, 730)]
    return pts


def low_screws():
    pts = [(x, J + 12) for x in STUDS] + [(x, SB - 12) for x in STUDS]
    pts += [(STUDS[0], y) for y in (920, 1030)] + [(LOW_BUTT - 9, y) for y in (900, 1010)] \
        + [(LOW_BUTT + 9, y) for y in (950, 1060)]
    return pts


# ---------------------------------------------------------------- details
def detail_a(ctx, t, tl, k):
    """Plan through the studs: the straightedge rocks on a proud stud, the plane takes it back, now it sits flat."""
    a = detail_open(ctx, k, (300, 520, 1000, 790), src=(482, 900, 30), title="DETAIL A")
    if not a: return
    s1 = tl.s(1)
    text(ctx, "PLAN THROUGH STUDS", 316, 548, 18, BLUE, bold=True, spacing=1)
    xs = [380, 500, 620, 740, 860]
    face = 640                                        # stud faces (the lining side is up)
    shave = prog(t, s1 + 2.0, 0.9)
    proud = 12 * (1 - shave)
    for i, x in enumerate(xs):
        top = face - (proud if i == 2 else 0)
        fill_poly(ctx, rect_pts(x - 14, top, x + 14, 740)[:4], mix(BG, WHITE, 0.08), 1)
        polyline(ctx, rect_pts(x - 14, top, x + 14, 740), 1, ORANGE if i == 2 else WHITE, 2.5)
    # straightedge: rocks on the proud stud, then sits flat
    rock = 0.035 * math.sin((t - s1) * 7) * (1 - shave)
    cx, cy = 620, face - proud - 7
    L = 300
    pts = [(cx - L * math.cos(rock), cy - L * math.sin(rock)), (cx + L * math.cos(rock), cy + L * math.sin(rock))]
    polyline(ctx, pts, 1, WHITE, 8)
    if shave < 1 and t > s1 + 1.2:
        kg = prog(t, s1 + 1.2, 0.3) * (1 - shave)
        for x in (500, 740):                          # gaps under the straightedge either side
            polyline(ctx, [(x, face - 2), (x, face - 12)], 1, ORANGE, 2, alpha=kg)
    kp = prog(t, s1 + 1.8, 0.3) * gone(t, s1 + 3.0, 0.3)
    if kp > 0:                                        # plane passes over the proud stud, shavings fly
        px = 560 + 120 * prog(t, s1 + 2.0, 0.9)
        fill_poly(ctx, rect_pts(px - 40, face - 48, px + 40, face - 22)[:4], BG, kp)
        polyline(ctx, rect_pts(px - 40, face - 48, px + 40, face - 22), 1, ORANGE, 3, alpha=kp)
        for m in range(3):
            u = ((t - s1) * 3 + m / 3) % 1
            dot(ctx, px - 30 - 40 * u, face - 30 - 30 * u, 3, ORANGE, kp * (1 - u))
    kt = prog(t, s1 + 3.0, 0.4)
    if kt > 0:
        text(ctx, "FLAT", 620, 712, 26, ORANGE, alpha=kt, bold=True, anchor="c")
    detail_close(ctx, a)


def detail_b(ctx, t, tl, k):
    """Plan through one stud: the daub sits proud, the sheet presses it flat into a thin glue line."""
    a = detail_open(ctx, k, (380, 850, 1000, 1110), src=(482, 650, 28), title="DETAIL B")
    if not a: return
    s5 = tl.s(5)
    text(ctx, "PLAN THROUGH A STUD", 396, 878, 18, BLUE, bold=True, spacing=1)
    sx0, sx1, sface = 600, 710, 975                  # stud (face up), wide
    fill_poly(ctx, rect_pts(sx0, sface, sx1, 1095)[:4], mix(BG, WHITE, 0.08), 1)
    polyline(ctx, rect_pts(sx0, sface, sx1, 1095), 1, WHITE, 2.5)
    press = prog(t, s5 + 1.0, 0.9)
    gap = 34 - 26 * press                             # daub height: blob -> thin line
    w = 60 + 70 * press                               # ... spreading out
    sheet_y = sface - gap
    cx = (sx0 + sx1) / 2
    blob = [(cx - w / 2, sface)]
    for i in range(13):
        u = i / 12
        blob.append((cx - w / 2 + w * u, sface - gap * math.sin(math.pi * u) ** (0.6 + 0.6 * press)))
    blob.append((cx + w / 2, sface))
    fill_poly(ctx, blob, ORANGE, 0.55); polyline(ctx, blob, 1, ORANGE, 2)
    ks = prog(t, s5 + 0.2, 0.5)
    if ks > 0:                                        # the sheet comes in from above and presses on
        y = sheet_y - 60 * (1 - ks)
        fill_poly(ctx, rect_pts(420, y - 18, 980, y)[:4], mix(BG, WHITE, 0.16), ks)
        polyline(ctx, rect_pts(420, y - 18, 980, y), 1, WHITE, 2.5, alpha=ks)
        kp = prog(t, s5 + 0.8, 0.3) * gone(t, s5 + 2.4, 0.3)
        for x in (680, 790):
            arrow(ctx, [(x, y - 56), (x, y - 24)], kp, ORANGE, 3, head=11)
    kt = prog(t, s5 + 2.0, 0.4)
    if kt > 0:
        text(ctx, "SQUASHED FLAT", 820, 1030, 24, ORANGE, alpha=kt, bold=True, anchor="c")
    detail_close(ctx, a)


# ---------------------------------------------------------------- drawing
def draw_section(ctx, t, tl):
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0
    hot = prog(t, r0 + 0.3, 0.5) * gone(t, tl.end0 - 0.6, 0.5) if t >= r0 else 0.0

    # ---- existing: the timber frame (white from the start), floor slab, the corner wall in section
    k0 = prog(t, s1 - 0.4, 0.6)
    if k0 > 0:
        fill_poly(ctx, rect_pts(60, TP0 - 6, XL, FLOOR)[:4], mix(BG, WHITE, 0.06), k0)       # corner wall (cut)
        polyline(ctx, rect_pts(60, TP0 - 6, XL, FLOOR), 1, WHITE, 2.5, alpha=k0)
        for y in range(TP0 + 10, FLOOR, 34):
            polyline(ctx, [(62, y + 14), (XL - 2, y)], 1, WHITE, 1.2, alpha=0.35 * k0)
        polyline(ctx, rect_pts(XL, TP0, XR, TP1), 1, WHITE, 2.5, alpha=k0)                 # plates
        polyline(ctx, rect_pts(XL, BP0, XR, BP1), 1, WHITE, 2.5, alpha=k0)
        polyline(ctx, zigzag_v(XR, TP0, FLOOR), 1, WHITE, 2, alpha=0.8 * k0)
        for i, x in enumerate(STUDS):
            if i == 3 and t < s1 + 2.9: continue                                              # the bowed one
            polyline(ctx, rect_pts(x - SW, TP1, x + SW, BP0), 1, WHITE, 2.5, alpha=k0)
        for i, y in NOG:
            polyline(ctx, rect_pts(STUDS[i] + SW, y - 9, STUDS[i + 1] - SW, y + 9), 1, WHITE, 2, alpha=0.9 * k0)
        polyline(ctx, [(XL, FLOOR), (XR, FLOOR)], 1, WHITE, 3, alpha=k0)
        draw_concrete(ctx, SLAB_PTS, WHITE, 0.4 * k0)
        for x in range(STUDS[0] - 8, XR, 125):                                                 # ceiling joists (cut)
            polyline(ctx, rect_pts(x + 50, TP0 - 34, x + 66, TP0), 1, WHITE, 2, alpha=0.8 * k0)
    label(ctx, clamp((t - s1) / 0.7), WHITE, (STUDS[5], 1060), (800, 1095), "STUD", a=gone(t, s2 + 0.2))
    label(ctx, clamp((t - s1 - 0.2) / 0.7), WHITE, (STUDS[0] + 60, NOG[0][1]), (130, 580), "NOGGING",
          a=gone(t, s2 + 0.2))

    # ---- 1 frame check: straightedge across the studs; the bowed stud is planed straight
    c1 = tl.col(1, t)
    x3 = STUDS[3]
    if k0 > 0 and t < s1 + 2.9:                      # bowed stud (exaggerated), straightening as it's planed
        bow = 14 * (1 - prog(t, s1 + 2.0, 0.9))
        pts_l = [(x3 - SW + bow * math.sin(math.pi * u), TP1 + (BP0 - TP1) * u) for u in [i / 16 for i in range(17)]]
        pts_r = [(x3 + SW + bow * math.sin(math.pi * u), TP1 + (BP0 - TP1) * u) for u in [i / 16 for i in range(17)]]
        cb = mix(WHITE, ORANGE, prog(t, s1 + 0.9, 0.3)) if t < s2 else WHITE
        polyline(ctx, pts_l, 1, cb, 2.5, alpha=k0); polyline(ctx, pts_r, 1, cb, 2.5, alpha=k0)
        polyline(ctx, [(x3 - SW, TP1), (x3 + SW, TP1)], 1, cb, 2.5, alpha=k0)
    elif k0 > 0:
        polyline(ctx, rect_pts(x3 - SW, TP1, x3 + SW, BP0), 1, mix(c1, WHITE, 0) if t < s2 else WHITE, 2.5)
    ke = prog(t, s1 + 0.2, 0.6) * gone(t, s2 + 0.1, 0.4)
    if ke > 0:                                        # straightedge slides in along the studs
        x0 = 130 + 260 * (1 - ke) + 120 * prog(t, s1 + 0.8, 1.4)
        fill_poly(ctx, rect_pts(x0, 892, x0 + 560, 906)[:4], mix(BG, ORANGE, 0.3), ke)
        polyline(ctx, rect_pts(x0, 892, x0 + 560, 906), 1, ORANGE, 2.5, alpha=ke)
    label(ctx, clamp((t - s1 - 0.5) / 0.7), c1, (700, 906), (760, 980), "STRAIGHTEDGE", a=gone(t, s2 + 0.2))
    label(ctx, clamp((t - s1 - 1.0) / 0.7), c1, (x3 + 18, 760), (300, 760), "BOWED", anchor="r", a=gone(t, s2 + 0.2))
    detail_a(ctx, t, tl, prog(t, s1 + 0.6, 0.6) * gone(t, s2 - 0.45, 0.45))

    # ---- 2 backing nogging for a fitting, cable down a stud to a power point box
    c2 = tl.col(2, t)
    cc2 = c2 if t < r0 else WHITE
    kb = prog(t, s2 + 0.2, 0.5)
    if kb > 0:
        x0, x1, y = BACKING
        fill_poly(ctx, rect_pts(x0 + SW, y - 12, x1 - SW, y + 12)[:4], mix(BG, cc2, 0.2), kb)
        polyline(ctx, rect_pts(x0 + SW, y - 12, x1 - SW, y + 12), 1, cc2, 2.5, alpha=kb)
    kc = prog(t, s2 + 0.9, 0.9)
    if kc > 0:
        x, y = GPO
        polyline(ctx, [(x - 10, TP1), (x - 10, 780), (x - 4, 800), (x - 10, 820), (x - 10, y - 18)], kc, cc2, 2.5)
        kg = prog(t, s2 + 1.6, 0.4)
        if kg > 0:
            fill_poly(ctx, rect_pts(x - 22, y - 18, x + 22, y + 30)[:4], BG, kg)
            polyline(ctx, rect_pts(x - 22, y - 18, x + 22, y + 30), 1, cc2, 2.5, alpha=kg)
    label(ctx, clamp((t - s2 - 0.6) / 0.7), c2, (BACKING[0] + 63, BACKING[2] + 12), (720, 1060), "BACKING",
          a=gone(t, s3 + 0.2))
    label(ctx, clamp((t - s2 - 1.2) / 0.7), c2, (GPO[0] - 10, 700), (300, 700), "CABLE", anchor="r",
          a=gone(t, s3 + 0.2))
    label(ctx, clamp((t - s2 - 1.8) / 0.7), c2, (GPO[0] - 22, GPO[1] + 10), (260, 1060), "POWER POINT", anchor="r",
          a=gone(t, s3 + 0.2))

    # ---- 3 ceiling sheets first (seen edge-on at the top of the wall)
    c3 = tl.col(3, t)
    kcs = prog(t, s3 + 0.2, 1.0)
    if kcs > 0:
        xe = XL + (XR - XL) * kcs
        cc3 = c3 if t < r0 else WHITE
        fill_poly(ctx, rect_pts(XL, TP0 - 2, xe, CL)[:4], mix(BG, cc3, 0.18), 1)
        polyline(ctx, [(XL, TP0 - 2), (xe, TP0 - 2)], 1, cc3, 2.5)
        polyline(ctx, [(XL, CL), (xe, CL)], 1, cc3, 2.5)
        kh = prog(t, s3 + 1.4, 0.4) * gone(t, s4 + 0.2, 0.4)
        if kh > 0:                                    # the wall sheet will hold the ceiling edge up
            for x in (300, 600, 900):
                arrow(ctx, [(x, CL + 70), (x, CL + 12)], kh, ORANGE, 3, head=11)
    label(ctx, clamp((t - s3 - 0.6) / 0.7), c3, (640, TP0 + 4), (680, 560), "CEILING SHEET", a=gone(t, s4 + 0.2))
    label(ctx, clamp((t - s3 - 1.5) / 0.7), c3, (300, CL + 40), (240, 620), "WALL HOLDS EDGE", anchor="l",
          a=gone(t, s4 + 0.2))

    c4, c7 = tl.col(4, t), tl.col(7, t)
    label(ctx, clamp((t - s4 - 1.0) / 0.7), c4, (STUDS[4] + 11, TOP_ROWS[1]), (720, 780), "STUD ADHESIVE",
          a=gone(t, s5 + 0.2))
    label(ctx, clamp((t - s4 - 1.6) / 0.7), c4, (STUDS[0] + 10, 650), (170, 790), "NO GLUE ON EDGES", anchor="l",
          a=gone(t, s5 + 0.2))

    # ---- 5 top sheet: lifted hard up to the ceiling and pressed on (left piece, then the end piece)
    c5 = tl.col(5, t)
    cs5 = c5 if t < r0 else WHITE
    kt = prog(t, s5 + 0.1, 0.6)
    if kt > 0:
        dy = 40 * (1 - prog(t, s5 + 0.3, 0.5))
        sheet(ctx, XL, CL + dy, TOP_BUTT, J + dy, cs5, kt)
        kl = prog(t, s5 + 0.2, 0.3) * gone(t, s5 + 1.0, 0.3)
        if kl > 0:
            for x in (300, 650):
                arrow(ctx, [(x, J + 80), (x, J + 20)], kl, ORANGE, 3, head=12)
    kt2 = prog(t, s5 + 1.6, 0.4)
    if kt2 > 0:
        sheet(ctx, TOP_BUTT, CL, XR, J, cs5, kt2)
    label(ctx, clamp((t - s5 - 0.6) / 0.7), c5, (500, CL + 6), (560, 560), "HARD UP TO CEILING",
          a=gone(t, s6 + 0.2))
    detail_b(ctx, t, tl, prog(t, s5 + 0.3, 0.6) * gone(t, s6 - 0.45, 0.45))

    # ---- 6 screws around the edges and ends (the glue shows through, holding the middle)
    c6 = tl.col(6, t)
    for n, (x, y) in enumerate(top_screws()):
        ks = prog(t, s6 + 0.2 + 0.07 * n, 0.15)
        if ks <= 0: continue
        cs = ORANGE if t < s7 else WHITE
        if t >= s8 + 1.4: cs = mix(cs, WHITE, 1)
        screw(ctx, x, y, cs, ks)
    kg = prog(t, s6 + 1.8, 0.4) * gone(t, s7 + 0.1, 0.4)
    if kg > 0:                                        # the glued middle lights up
        ctx.set_source_rgba(*ORANGE, 0.10 * kg)
        ctx.rectangle(STUDS[1] - 30, TOP_ROWS[0] - 30, STUDS[6] - STUDS[1] - 20, TOP_ROWS[2] - TOP_ROWS[0] + 60)
        ctx.fill()
    label(ctx, clamp((t - s6 - 0.8) / 0.7), c6, (STUDS[2], J - 12), (300, 900), "SCREWS: EDGES", anchor="l",
          a=gone(t, s7 + 0.2))
    label(ctx, clamp((t - s6 - 1.4) / 0.7), c6, (TOP_BUTT - 9, 580), (930, 560), "ENDS", anchor="r",
          a=gone(t, s7 + 0.2))
    label(ctx, clamp((t - s6 - 2.0) / 0.7), c6, (STUDS[3], TOP_ROWS[1]), (560, 960), "GLUE: MIDDLE",
          a=gone(t, s7 + 0.2))

    # ---- 7 lower sheets: rise into place under the joint, end joint staggered from the top one
    cs7 = c7 if t < r0 else WHITE
    for j, (x0, x1) in enumerate(((XL, LOW_BUTT), (LOW_BUTT, XR))):
        kl = prog(t, s7 + 1.0 + 0.6 * j, 0.5)
        if kl <= 0: continue
        dy = 30 * (1 - kl)
        sheet(ctx, x0, J + dy, x1, SB + dy, cs7, kl)
    # ---- 4 / 7 glue daubs, drawn over the sheets: bright until a sheet covers them, then faint (seen through it)
    press = prog(t, s5 + 0.8, 0.6)
    for n, (x, y) in enumerate(top_daubs()):
        kd = prog(t, s4 + 0.2 + 0.07 * n, 0.25)
        if kd <= 0: continue
        cov = prog(t, s5 + 0.6, 0.4)                 # covered by the top sheet: show through faintly
        col = mix(c4, ORANGE, hot) if t >= r0 else (ORANGE if t < s6 else WHITE)
        a = kd * (1 - 0.65 * cov * (1 - hot))
        daub(ctx, x, y, col, a, squash=press)
    for n, (x, y) in enumerate(low_daubs()):
        kd = prog(t, s7 + 0.1 + 0.04 * n, 0.2)
        if kd <= 0: continue
        cov = prog(t, s7 + 1.4, 0.4)
        col = mix(WHITE, ORANGE, hot) if t >= r0 else (ORANGE if t < s8 else WHITE)
        a = kd * (1 - 0.65 * cov * (1 - hot))
        daub(ctx, x, y, col, a, squash=prog(t, s7 + 1.5, 0.5))
    for n, (x, y) in enumerate(low_screws()):
        ks = prog(t, s7 + 2.2 + 0.03 * n, 0.12)
        if ks > 0:
            screw(ctx, x, y, ORANGE if t < s8 else WHITE, ks)
    kj = prog(t, s7 + 2.4, 0.4) * gone(t, s8 + 0.1, 0.4)
    if kj > 0:
        for x, y0, y1 in ((TOP_BUTT, CL + 4, J), (LOW_BUTT, J, SB)):
            polyline(ctx, [(x, y0), (x, y1)], 1, ORANGE, 5, alpha=kj)
    label(ctx, clamp((t - s7 - 2.4) / 0.7), c7, (LOW_BUTT, 1100), (300, 1100), "JOINTS STAGGERED", anchor="l",
          a=gone(t, s8 + 0.2))

    # ---- 8 set the joints (tape, then wider coats), set the screw heads, cornice along the top
    c8 = tl.col(8, t)
    cs8 = c8 if t < r0 else WHITE
    k1 = prog(t, s8 + 0.2, 0.5)
    k2 = prog(t, s8 + 1.0, 0.5)
    if k1 > 0:
        wd = 8 + 16 * k2
        ctx.set_source_rgba(*mix(BG, cs8, 0.35), 0.9 * k1)
        ctx.rectangle(XL, J - wd, (XR - XL) * k1, 2 * wd); ctx.fill()
        for x, y0, y1 in ((TOP_BUTT, CL, J), (LOW_BUTT, J, SB)):
            ctx.rectangle(x - wd, y0, 2 * wd, (y1 - y0) * k1); ctx.fill()
        polyline(ctx, [(XL, J), (XL + (XR - XL) * k1, J)], 1, cs8, 2)
    ksh = prog(t, s8 + 1.4, 0.4)
    if ksh > 0:                                       # screw heads set over
        for x, y in top_screws() + low_screws():
            dot(ctx, x, y, 8, mix(BG, cs8, 0.35), ksh)
    kco = prog(t, s8 + 1.8, 0.8)
    if kco > 0:
        xe = XL + (XR - XL) * kco
        fill_poly(ctx, rect_pts(XL, CL, xe, CL + 30)[:4], mix(BG, cs8, 0.25), 1)
        polyline(ctx, [(XL, CL + 30), (xe, CL + 30)], 1, cs8, 2.5)
        polyline(ctx, [(XL, CL + 12), (xe, CL + 12)], 1, cs8, 1.5, alpha=0.6)
    label(ctx, clamp((t - s8 - 0.6) / 0.7), c8, (700, J), (760, 900), "TAPE + SET", a=gone(t, r0 + 0.1))
    label(ctx, clamp((t - s8 - 2.2) / 0.7), c8, (560, CL + 20), (600, 600), "CORNICE", a=gone(t, r0 + 0.1))

    # ---- result
    if t >= r0:
        pt = prog(t, r0 + 0.6, 0.5)
        if pt > 0:
            ctx.set_source_rgba(*BG, 0.9 * pt); ctx.rectangle(330, 1046, 420, 52); ctx.fill()
            text(ctx, "MOSTLY GLUE.", 540, 1084, 40, ORANGE, alpha=pt, bold=True, anchor="c")


# ---------------------------------------------------------------- 3D model (mm): a room corner being lined
def model3d():
    from engine.three_d import box
    P = []
    X1, Z1, H = 4200, 2200, 2400
    g_ = box(-300, X1 + 300, -150, 0, -400, Z1 + 300, 0, "ground"); g_.base = True; P.append(g_)
    BX = [45 + 450 * i for i in range(9)] + [X1 - 25]                 # back wall studs (along x)
    LZ = [150 + 450 * i for i in range(5)] + [Z1 - 25]               # left wall studs (along z)
    # 1 frame: plates + studs (back wall: z -90..0; left wall: x 0..90)
    P.append(box(0, X1, 0, 45, -90, 0, 1, "timber")); P.append(box(0, X1, H - 45, H, -90, 0, 1, "timber"))
    P.append(box(0, 90, 0, 45, 0, Z1, 1, "timber")); P.append(box(0, 90, H - 45, H, 0, Z1, 1, "timber"))
    for x in BX:
        P.append(box(x - 22, x + 23, 45, H - 45, -90, 0, 1, "timber"))
    for z in LZ:
        P.append(box(0, 90, 45, H - 45, z - 22, z + 23, 1, "timber"))
    # 2 noggings (staggered) + a backing nogging
    for i in range(len(BX) - 1):
        y = 1150 + (50 if i % 2 else -50)
        P.append(box(BX[i] + 23, BX[i + 1] - 22, y - 22, y + 23, -90, 0, 2, "timber"))
    for i in range(len(LZ) - 1):
        y = 1150 + (50 if i % 2 else -50)
        P.append(box(0, 90, y - 22, y + 23, LZ[i] + 23, LZ[i + 1] - 22, 2, "timber"))
    P.append(box(BX[6] + 23, BX[7] - 22, 1550, 1595, -90, 0, 2, "timber"))
    # 3 glue daubs on the back wall studs (exaggerated size), sheet edges and ends left clear. Only the bare part of
    # the wall gets them: the renderer lets edges within ~40 mm behind a face show through, so daubs under a sheet
    # would read through it.
    TOPX, LOWX = 1845, 945                                           # where the top / lower sheets stop
    for x in BX[1:-1]:
        for y in (300, 600, 900, 1500, 1800, 2100):
            if x < (TOPX if y > 1200 else LOWX) + 60: continue
            P.append(box(x - 60, x + 60, y - 60, y + 60, 0, 16, 3, "membrane"))
    # 4 left wall sheeted (two rows). Sheets are drawn 50 mm thick (NTS) so the studs don't read through them.
    T = 50
    P.append(box(90, 90 + T, 10, 1200, T, Z1, 4, "board"))
    P.append(box(90, 90 + T, 1200, H, T, Z1, 4, "board"))
    # 5 back wall top sheet (part way along), 6 lower sheet (shorter, so its end joint is staggered)
    P.append(box(90, TOPX, 1200, H, 0, T, 5, "board"))
    P.append(box(90, LOWX, 10, 1200, 0, T, 6, "board"))
    # 7 set joints + cornice (left wall and the sheeted part of the back wall)
    P.append(box(90 + T, 96 + T, 1150, 1250, T, Z1, 7, "membrane"))
    P.append(box(90, LOWX, 1150, 1250, T, T + 6, 7, "membrane"))
    P.append(box(90 + T, 160 + T, H - 75, H, T, Z1, 7, "board"))
    P.append(box(90 + T, TOPX, H - 75, H, T, T + 70, 7, "board"))
    cfg = {"target": (2100, 1150, 900), "yaw": -28, "pitch": 20, "dist": 15000, "scale": 2.6,
           "cy_hook": 1110, "cy_result": 820, "cy_cover": 985, "cover_scale": 0.85}
    return P, cfg
