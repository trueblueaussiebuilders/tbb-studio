"""031 Steel beam joint: a floor beam bolted to a column with a fin plate, then decked, studded and poured (structural)."""
import math
from engine.blueprint import *

META = {
    "category": "structural",
    "title": "STEEL BEAM JOINT",
    "subtitle": "STRUCTURAL  //  TYPICAL AU METHOD",
    "dwg": "031",
    "drawing": "STEEL BEAM JOINT",
    "section_label": "ELEVATION AT BEAM END  (NTS)",
    "hook": ["THIS BEAM HANGS", "ON A HANDFUL", "OF BOLTS."],
    "hook_sub": "HOW A STEEL FLOOR GOES TOGETHER",
    "cover": ["THIS BEAM HANGS", "ON A HANDFUL", "OF BOLTS."],
    "question": "Bolted or welded: which would you trust more? Tell us below.",
    "hook_start": 0.5,                 # frame 0: columns, beams and the bolts at their ends (orange)
    "hook_hot": [3],                   # hook callout: the bolts at the beam ends
    "hook_tag": "BEAM-END BOLTS",     # hook tag: names the callout parts on the model
    "xray": {"after_step": 4, "upto": 3, "hot": [3]},          # beams bolted up; deck, studs and slab to come
    "focus": {2: (540, 805, 1.0), 3: (540, 805, 1.0), 4: (540, 805, 1.0), 5: (540, 805, 1.0)},  # detail A spans the top
    "steps": [
        ("COLUMN + PLATE", "The column arrives with a steel plate welded on in the workshop."),
        ("CRANE LIFT", "A crane lifts the beam in. The holes in its web line up with the plate."),
        ("PIN + FIRST BOLTS", "A tapered pin pulls the holes into line. The first bolts go in."),
        ("ALL BOLTS TIGHT", "Every hole gets a high-strength bolt, nut and washer, tightened."),
        ("LOAD PATH", "The floor's weight runs along the beam, through the bolts, down the column."),
        ("ROOM TO ROTATE", "The beam stops short of the column. The joint can rotate a little."),
        ("DECK + STUDS", "Steel decking goes on. Shear studs are welded through it, onto the beam."),
        ("SLAB POUR", "Mesh goes on and the slab is poured. Beam and slab work together."),
    ],
    "result": "A handful of bolts at each end, and a slab that works with the beam.",
}

NARRATION = {
    "hook": "This steel beam hangs on just a handful of bolts.",
    "steps": [
        "The steel column arrives on site with a plate already welded on in the workshop.",
        "A crane lifts the beam into place. The holes in its web line up with the plate.",
        "A tapered steel pin pulls the holes into line. Then the first bolts go in.",
        "Every hole gets a high-strength bolt, nut and washer. Each one is tightened.",
        "The floor's weight runs along the beam, through the bolts, and down the column.",
        "The beam stops just short of the column. The joint can rotate a little as the beam bends.",
        "Steel decking is laid across the beams. Shear studs are welded through it, onto the beam.",
        "Mesh goes on, and the slab is poured. Now the beam and the slab work together.",
    ],
    "result": "A handful of bolts at each end. And a slab that works with the beam.",
    "end": "Follow for more.",
}

CAPTION = """This beam hangs on a handful of bolts 👇 How a steel floor beam is connected.

Typical: in many steel-framed buildings, floor beams are joined to the columns with simple (shear) connections, such as a fin plate (web side plate), a flexible end plate or angle cleats. The plate is welded to the column in the fabrication shop, so the site work is mostly lifting and bolting. A crane lifts the beam in, the holes in its web are lined up with the plate using a tapered pin (a podger or drift pin), and high-strength structural bolts (commonly grade 8.8) go in with nuts and washers. The bolting category, such as snug tight or fully tensioned, is set by the engineer and checked on site. A simple connection is designed to carry the beam's end reaction (shear) into the column while letting the beam end rotate a little as it bends, so the beam usually stops a small gap short of the column face. Connections that must resist bending (moment connections) are stiffer and use more bolts, stiffeners or welds. Steel decking is then laid over the beams, shear studs are welded through the deck onto the top flange, reinforcement goes on and the slab is poured. Once the concrete hardens, the studs make the beam and slab act together (composite action), so the floor is stiffer and stronger than the steel alone. Fire protection is added where the design requires it.
Bolt numbers, plate sizes, welds, stud spacing and slab design all come from the structural engineer's drawings.
Typical only. Your engineer's design governs.

#structuralsteel #steelconstruction #structuralengineering #construction #engineering #australia #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS): column on the left, beam framing in from the right
CX0, CX1, CF = 110, 250, 18           # column outline (its flanges are the outer 16px) and flange thickness
CT, CB = 420, 1180                    # column cut at the top and bottom of the drawing
BX0, BX1 = 282, 1000                  # beam end (a gap short of the column face) and the cut at the right
BT, BB, BF = 720, 980, 22             # beam top, bottom, flange thickness
PX0, PX1, PY0, PY1 = 250, 380, 752, 948   # fin plate (welded to the column face)
BOLTS = [(318, 790), (318, 850), (318, 910)]
CEN = (318, 850)                      # bolt group centre (the joint rotates about it in step 6)
DECK_TOP, SLAB_TOP, MESH_Y = 682, 606, 640
DP = 140                              # deck rib period
PANS = [250 + DP * i + 30 for i in range(6)]                 # deck pan centres (sit on the top flange)
STUDS = PANS[1:]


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


def deck_profile():
    """Trapezoidal steel deck: pans on the top flange, ribs up to DECK_TOP."""
    pts = [(250, BT)]
    for i in range(6):
        x0 = 250 + DP * i
        pts += [(x0 + 60, BT), (x0 + 78, DECK_TOP), (x0 + 122, DECK_TOP), (min(x0 + DP, BX1), BT)]
    return [p for p in pts if p[0] <= BX1]


DECK = deck_profile()
SLAB_POLY = [(250, SLAB_TOP), (BX1, SLAB_TOP)] + list(reversed(DECK))
SLAB_PTS = concrete_points(3101, 252, SLAB_TOP + 4, BX1 - 4, BT - 4, 260)


def in_slab(x, y):
    n, c = len(SLAB_POLY), False
    for i in range(n):
        (x1, y1), (x2, y2) = SLAB_POLY[i], SLAB_POLY[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1): c = not c
    return c


SLAB_PTS = [p for p in SLAB_PTS if in_slab(p[0], p[1]) and in_slab(p[0], p[1] + 6) and in_slab(p[0] + 6, p[1])
            and in_slab(p[0] - 6, p[1])]


def zigzag_h(y, x0, x1):
    m = (x0 + x1) / 2
    return [(x0 - 14, y), (m - 12, y), (m - 4, y - 12), (m + 4, y + 12), (m + 12, y), (x1 + 14, y)]


def zigzag_v(x, y0, y1):
    m = (y0 + y1) / 2
    return [(x, y0 - 14), (x, m - 12), (x + 12, m - 4), (x - 12, m + 4), (x, m + 12), (x, y1 + 14)]


def hexagon(ctx, x, y, r, col, alpha=1.0, width=3, ang=0.0):
    pts = [(x + r * math.cos(ang + k * math.pi / 3), y + r * math.sin(ang + k * math.pi / 3)) for k in range(7)]
    fill_poly(ctx, pts[:6], BG, alpha)
    polyline(ctx, pts, 1, col, width, alpha=alpha)


def draw_beam(ctx, dy, col, alpha, holes=True):
    """The beam in elevation: flanges, web, holes at the bolt positions, break line at the cut."""
    if alpha <= 0: return
    fill_poly(ctx, rect_pts(BX0, BT + dy, BX1, BB + dy)[:4], BG, alpha)
    polyline(ctx, [(BX1, BT + dy), (BX0, BT + dy), (BX0, BB + dy), (BX1, BB + dy)], 1, col, 3, alpha=alpha)
    for y in (BT + BF, BB - BF):
        polyline(ctx, [(BX0, y + dy), (BX1, y + dy)], 1, col, 2, alpha=alpha)
    polyline(ctx, zigzag_v(BX1, BT + dy, BB + dy), 1, col, 2, alpha=0.8 * alpha)
    if holes:
        for x, y in BOLTS:
            ctx.set_source_rgba(*col, 0.8 * alpha); ctx.set_line_width(2); ctx.new_path()
            ctx.arc(x, y + dy, 12, 0, 2 * math.pi); ctx.stroke()


# ---------------------------------------------------------------- detail A (top band): plan section through one bolt
IX0, IY0, IX1, IY1 = 330, 440, 990, 640
PL0, PL1 = 600, 630                   # fin plate strip
WB0, WB1 = 630, 654                   # beam web strip (when clamped)
HY0, HY1 = 533, 557                   # hole
SY0, SY1 = 535, 555                   # bolt shank


def detail(ctx, t, tl, a):
    if a <= 0: return
    s3, s4, s5 = tl.s(3), tl.s(4), tl.s(5)
    ctx.push_group()
    fill_poly(ctx, rect_pts(IX0, IY0, IX1, IY1)[:4], BG, 0.95)
    polyline(ctx, rect_pts(IX0, IY0, IX1, IY1), 1, WHITE, 2, alpha=0.7)
    text(ctx, "DETAIL A", IX1 - 16, IY0 + 28, 22, BLUE, bold=True, anchor="r", spacing=1)
    text(ctx, "PLAN THROUGH BOLT", IX0 + 16, IY0 + 28, 18, BLUE, bold=True, spacing=1)
    ctx.save(); ctx.translate(640, 548); ctx.scale(1.3, 1.3); ctx.translate(-640, -548)   # content at 1.3x
    align = prog(t, s3 + 0.9, 0.6)                       # the pin pulls the web hole into line
    clamp_ = prog(t, s4 + 0.9, 0.8)                      # tightening closes the gap between web and plate
    dyw = 16 * (1 - align)
    dxw = 10 * (1 - clamp_)
    shear = prog(t, s5 + 0.3, 0.6)
    cpl = mix(ORANGE, WHITE, prog(t, s3 + 0.3, 0.6))
    # fin plate (fixed) and beam web (moves), each with its hole
    for y0, y1 in ((IY0 + 62, HY0), (HY1, IY1 - 32)):
        fill_poly(ctx, rect_pts(PL0, y0, PL1, y1)[:4], mix(BG, WHITE, 0.12), 1)
        polyline(ctx, rect_pts(PL0, y0, PL1, y1), 1, cpl, 2.5)
        fill_poly(ctx, rect_pts(WB0 + dxw, y0 + dyw, WB1 + dxw, y1 + dyw)[:4], mix(BG, WHITE, 0.06), 1)
        polyline(ctx, rect_pts(WB0 + dxw, y0 + dyw, WB1 + dxw, y1 + dyw), 1, WHITE, 2.5)
    text(ctx, "FIN PLATE", PL0 - 10, 600, 18, WHITE, bold=True, anchor="r")
    text(ctx, "BEAM WEB", WB1 + 12, 600, 18, WHITE, bold=True)
    # step 3: tapered pin slides through, then comes out
    kp = prog(t, s3 + 0.3, 1.0) * gone(t, s3 + 1.8, 0.4)
    if kp > 0:
        tip = 500 + 200 * prog(t, s3 + 0.3, 1.0)
        pin = [(tip, 545), (tip - 50, 532), (tip - 150, 532), (tip - 150, 558), (tip - 50, 558)]
        fill_poly(ctx, pin, BG, kp)
        polyline(ctx, pin + [pin[0]], 1, ORANGE, 3, alpha=kp)
        text(ctx, "TAPERED PIN", 520, 512, 18, ORANGE, alpha=kp, bold=True, anchor="c")
    # bolt: head + shank slide in, then washer + nut
    kb = prog(t, s3 + 2.1, 0.6)
    if kb > 0:
        dx = -100 * (1 - kb)
        cb = ORANGE if t < s4 + 2.4 else WHITE
        if shear > 0: cb = mix(WHITE, ORANGE, shear)
        fill_poly(ctx, rect_pts(576 + dx, SY0, 692 + dx, SY1)[:4], BG, 1)
        polyline(ctx, rect_pts(576 + dx, SY0, 692 + dx, SY1), 1, cb, 3)
        fill_poly(ctx, rect_pts(552 + dx, 523, 576 + dx, 567)[:4], BG, 1)
        polyline(ctx, rect_pts(552 + dx, 523, 576 + dx, 567), 1, cb, 3)
        text(ctx, "BOLT", 562, 512, 18, cb, alpha=kb * gone(t, s5, 0.3), bold=True, anchor="c")
    kn = prog(t, s4 + 0.2, 0.6)
    if kn > 0:
        dx = 60 * (1 - kn) + dxw
        cn = ORANGE if t < s4 + 2.4 else WHITE
        polyline(ctx, rect_pts(WB1 + dx, 525, WB1 + 6 + dx, 565), 1, cn, 3)                   # washer
        fill_poly(ctx, rect_pts(WB1 + 6 + dx, 521, WB1 + 30 + dx, 569)[:4], BG, 1)
        polyline(ctx, rect_pts(WB1 + 6 + dx, 521, WB1 + 30 + dx, 569), 1, cn, 3)               # nut
        ks = prog(t, s4 + 0.8, 0.4) * gone(t, s4 + 2.2, 0.4)
        if ks > 0:                                                                            # spinning
            ang = (t - s4) * 7
            ctx.set_source_rgba(*ORANGE, ks); ctx.set_line_width(3); ctx.new_path()
            ctx.arc(WB1 + 18 + dx, 545, 40, ang, ang + 4.2); ctx.stroke()
        kt = prog(t, s4 + 1.6, 0.4) * gone(t, s5, 0.3)
        if kt > 0:
            text(ctx, "CLAMPED TIGHT", 790, 552, 18, ORANGE, alpha=kt, bold=True, anchor="c")
    # step 5: the plate and web try to slide past each other; the bolt shank takes it (shear)
    if shear > 0:
        ksa = shear * gone(t, s5 + 3.4, 0.4)
        arrow(ctx, [(PL0 + 15, 522), (PL0 + 15, 486)], ksa, ORANGE, 3, head=12)
        arrow(ctx, [(WB0 + 12, 568), (WB0 + 12, 604)], ksa, ORANGE, 3, head=12)
        text(ctx, "BOLT IN SHEAR", 790, 552, 18, ORANGE, alpha=ksa, bold=True, anchor="c")
    ctx.restore()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)


def draw_section(ctx, t, tl):
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0

    # ---- 1 the column with its shop-welded fin plate
    c1 = tl.col(1, t)
    kc = prog(t, s1 - 0.3, 0.9)
    if kc > 0:
        ctx.save(); ctx.rectangle(0, CB - (CB - CT + 30) * kc, 1080, 2000); ctx.clip()
        fill_poly(ctx, rect_pts(CX0, CT, CX1, CB)[:4], BG, 1)
        for x in (CX0, CX1):
            polyline(ctx, [(x, CT), (x, CB)], 1, c1, 3)
        for x in (CX0 + CF, CX1 - CF):
            polyline(ctx, [(x, CT), (x, CB)], 1, c1, 2, alpha=0.8)
        ctx.restore()
        for y in (CT, CB):
            polyline(ctx, zigzag_h(y, CX0, CX1), kc, c1, 2, alpha=0.8)
    kpl = prog(t, s1 + 0.6, 0.6)
    if kpl > 0:
        fill_poly(ctx, rect_pts(PX0, PY0, PX1, PY1)[:4], mix(BG, WHITE, 0.08), kpl)
        polyline(ctx, rect_pts(PX0, PY0, PX1, PY1), kpl, c1, 3)
        for x, y in BOLTS:
            ctx.set_source_rgba(*c1, kpl); ctx.set_line_width(2); ctx.new_path()
            ctx.arc(x, y, 12, 0, 2 * math.pi); ctx.stroke()
    kw = prog(t, s1 + 1.2, 0.6)
    if kw > 0:                                                     # fillet weld down the plate's edge
        for y in range(PY0, PY1, 10):
            fill_poly(ctx, [(PX0, y), (PX0 + 9, y + 5), (PX0, y + 10)], c1, kw)
    label(ctx, clamp((t - s1 - 0.6) / 0.7), c1, (PX1 - 6, PY1 - 14), (470, 1040), "FIN PLATE", a=gone(t, s2 + 0.3))
    label(ctx, clamp((t - s1 - 1.4) / 0.7), c1, (PX0 + 6, 930), (470, 1105), "SHOP WELD", a=gone(t, s2 + 0.3))
    label(ctx, clamp((t - s1 - 0.2) / 0.7), c1, (CX1 - 10, 1150), (400, 1170), "COLUMN", a=gone(t, s2 + 0.3))

    # ---- 2 the beam comes down on the crane, holes in its web line up with the plate's
    c2 = tl.col(2, t)
    kb = prog(t, s2 + 0.2, 2.0)
    dy = -200 * (1 - kb)
    rot = 0.0
    if s6 <= t < s7 + 0.3:                                        # step 6: the joint rotates a little (exaggerated)
        env = prog(t, s6 + 0.4, 0.4) * gone(t, s6 + 3.6, 0.6)
        rot = 0.045 * math.sin((t - s6 - 0.4) * 2 * math.pi / 1.6) * env
    if kb > 0:
        ctx.save()
        if rot:
            ctx.translate(*CEN); ctx.rotate(rot); ctx.translate(-CEN[0], -CEN[1])
        bcol = c2
        if r0 <= t: bcol = WHITE
        draw_beam(ctx, dy, bcol, prog(t, s2, 0.4))
        if kb >= 1:                                                # the fin plate is in front of the beam's web
            ctx.save()                                             # (fixed to the column: it doesn't rotate)
            if rot:
                ctx.translate(*CEN); ctx.rotate(-rot); ctx.translate(-CEN[0], -CEN[1])
            fill_poly(ctx, rect_pts(PX0, PY0, PX1, PY1)[:4], WHITE, 0.07)
            polyline(ctx, rect_pts(PX0, PY0, PX1, PY1), 1, WHITE, 2.5, alpha=0.9)
            ctx.restore()
        # bolts in the web: top + bottom in step 3, the middle one in step 4; all tightened in step 4
        for j, (x, y) in enumerate(BOLTS):
            kj = prog(t, s3 + 2.3, 0.4) if j != 1 else prog(t, s4 + 0.3, 0.4)
            if kj > 0:
                ct = ORANGE if t < s4 + 2.6 else WHITE
                if t < s4: ct = ORANGE
                if r0 <= t:
                    ct = mix(WHITE, ORANGE, prog(t, r0 + 0.2, 0.4) * gone(t, tl.end0 - 0.6, 0.5))
                spin = 0.0
                ktj = prog(t, s4 + 0.8 + 0.4 * j, 0.5)
                if 0 < ktj < 1: spin = ktj * 2.5
                hexagon(ctx, x, y, 20, ct, kj, ang=spin)
                dot(ctx, x, y, 5, ct, kj)
        ctx.restore()
    kcr = prog(t, s2 + 0.1, 0.3) * gone(t, s2 + 2.6, 0.5)
    if kcr > 0:                                                    # crane hook and slings
        hx, hy = 660, BT + dy - 100
        polyline(ctx, [(hx, 400), (hx, hy - 20)], 1, ORANGE, 3, alpha=kcr)
        ctx.set_source_rgba(*ORANGE, kcr); ctx.set_line_width(4); ctx.new_path()
        ctx.arc(hx, hy - 6, 14, -0.3 * math.pi, 1.1 * math.pi); ctx.stroke()
        for sx in (500, 820):
            polyline(ctx, [(hx, hy + 6), (sx, BT + dy)], 1, ORANGE, 2.5, alpha=kcr)
    label(ctx, clamp((t - s2 - 0.4) / 0.7), ORANGE, (672, BT + dy - 106), (800, 470), "CRANE LIFT",
          a=gone(t, s2 + 2.6))
    label(ctx, clamp((t - s2 - 2.3) / 0.7), c2, (BOLTS[2][0] + 10, BOLTS[2][1] + 10), (470, 1040), "HOLES LINE UP",
          a=gone(t, s3 + 0.3))

    # ---- 3 detail A marker on the middle bolt; first bolts in
    ka = prog(t, s3 + 0.2, 0.4) * gone(t, s6, 0.4)
    if ka > 0:
        ctx.set_source_rgba(*BLUE, ka); ctx.set_line_width(2.5); ctx.set_dash([6, 5]); ctx.new_path()
        ctx.arc(*CEN, 32, 0, 2 * math.pi); ctx.stroke(); ctx.set_dash([])
        text(ctx, "A", CEN[0] + 40, CEN[1] - 14, 26, BLUE, alpha=ka, bold=True)
    label(ctx, clamp((t - s3 - 2.5) / 0.7), tl.col(3, t), (BOLTS[0][0] + 14, BOLTS[0][1] + 14), (470, 1040),
          "FIRST BOLTS", a=gone(t, s4 + 0.3))
    label(ctx, clamp((t - s4 - 1.2) / 0.7), tl.col(4, t), (BOLTS[2][0] + 14, BOLTS[2][1] + 14), (470, 1040),
          "ALL BOLTS TIGHT", a=gone(t, s5 + 0.3))

    # ---- 5 load path: floor load down onto the beam, along it, through the bolts, down the column
    k5 = gone(t, s6 + 0.2, 0.4)
    kl = prog(t, s5 + 0.2, 0.6) * k5
    if kl > 0:
        for x in range(560, 990, 100):
            arrow(ctx, [(x, BT - 60), (x, BT - 8)], kl, BLUE, 3, head=11)
    kf = prog(t, s5 + 0.8, 0.4) * k5
    if kf > 0:
        for n in range(4):
            u = ((t - s5) * 0.6 + n / 4) % 1.0
            x = 940 - u * 540
            arrow(ctx, [(x + 50, 850), (x, 850)], 1, BLUE, 3, alpha=kf * min(1, 4 * (1 - u)), head=11)
    kcd = prog(t, s5 + 1.6, 1.0) * k5
    if kcd > 0:
        arrow(ctx, [(CX0 + 70, 900), (CX0 + 70, 1160)], kcd, BLUE, 4, head=14)
        arrow(ctx, [(PX0 + 30, 850), (CX0 + 84, 850)], kcd, BLUE, 3, head=11)
    label(ctx, clamp((t - s5 - 0.4) / 0.7), BLUE, (560, BT - 30), (500, 662), "FLOOR LOAD", anchor="r", a=gone(t, s6 + 0.3))
    label(ctx, clamp((t - s5 - 1.8) / 0.7), BLUE, (CX0 + 70, 1110), (400, 1170), "INTO THE COLUMN",
          a=gone(t, s6 + 0.3))
    label(ctx, clamp((t - s5 - 1.2) / 0.7), BLUE, (BOLTS[2][0] + 14, BOLTS[2][1] + 14), (470, 1070),
          "THROUGH THE BOLTS", a=gone(t, s6 + 0.3))

    # ---- 6 the gap at the beam end, the joint rotates a little
    c6 = tl.col(6, t)
    kg = prog(t, s6 + 0.2, 0.5) * gone(t, s7 + 0.3, 0.4)
    if kg > 0:
        for y in (BT + 30, BB - 30):
            arrow(ctx, [(BX0 + 40, y), (BX0 + 2, y)], kg, ORANGE, 2.5, head=9)
            arrow(ctx, [(CX1 - 40, y), (CX1 - 2, y)], kg, ORANGE, 2.5, head=9)
    kra = prog(t, s6 + 0.6, 0.5) * gone(t, s7 + 0.3, 0.4)
    if kra > 0:
        for a0, a1 in ((-0.55, -0.15), (0.15, 0.55)):
            ctx.set_source_rgba(*ORANGE, kra); ctx.set_line_width(3); ctx.new_path()
            ctx.arc(*CEN, 96, a0, a1); ctx.stroke()
        for ang, d in ((-0.55, -1), (0.55, 1)):
            x, y = CEN[0] + 96 * math.cos(ang), CEN[1] + 96 * math.sin(ang)
            ta = ang + d * math.pi / 2
            fill_poly(ctx, [(x + 12 * math.cos(ta), y + 12 * math.sin(ta)),
                            (x - 7 * math.cos(ta) + 7 * math.cos(ang), y - 7 * math.sin(ta) + 7 * math.sin(ang)),
                            (x - 7 * math.cos(ta) - 7 * math.cos(ang), y - 7 * math.sin(ta) - 7 * math.sin(ang))],
                      ORANGE, kra)
    label(ctx, clamp((t - s6 - 0.8) / 0.7), c6, ((CX1 + BX0) / 2, BB + 6), (470, 1070), "GAP AT THE END",
          a=gone(t, s7 + 0.3))
    label(ctx, clamp((t - s6 - 1.6) / 0.7), c6, (CEN[0] + 84, CEN[1] - 50), (500, 640), "ROTATES A LITTLE",
          a=gone(t, s7 + 0.3))

    # ---- 7 steel deck laid over the beam, shear studs welded through it
    c7 = tl.col(7, t)
    kd = prog(t, s7 + 0.1, 1.2)
    if kd > 0:
        polyline(ctx, DECK, kd, c7, 3)
    for j, x in enumerate(STUDS):
        ks = prog(t, s7 + 1.5 + 0.35 * j, 0.25)
        if ks > 0:
            polyline(ctx, [(x, BT), (x, BT - 62 * ks)], 1, c7, 7)
            if ks >= 1:
                polyline(ctx, [(x - 13, BT - 66), (x + 13, BT - 66)], 1, c7, 7)
        ksp = prog(t, s7 + 1.5 + 0.35 * j, 0.1) * gone(t, s7 + 1.8 + 0.35 * j, 0.2)
        if ksp > 0:                                                # weld flash
            for n in range(8):
                a = n * math.pi / 4 + 0.3
                polyline(ctx, [(x + 10 * math.cos(a), BT - 8 + 10 * math.sin(a)),
                               (x + 24 * math.cos(a), BT - 8 + 24 * math.sin(a))], 1, ORANGE, 2.5, alpha=ksp)
    label(ctx, clamp((t - s7 - 0.8) / 0.7), c7, (PANS[1] + 70, DECK_TOP), (480, 540), "STEEL DECK",
          a=gone(t, s8 + 0.3))
    label(ctx, clamp((t - s7 - 2.6) / 0.7), c7, (STUDS[2], BT - 66), (720, 480), "SHEAR STUDS",
          a=gone(t, s8 + 0.3))

    # ---- 8 mesh, then concrete fills to the slab top
    c8 = tl.col(8, t)
    km = prog(t, s8 + 0.2, 0.8)
    if km > 0:
        polyline(ctx, [(256, MESH_Y), (BX1, MESH_Y)], km, c8, 2.5, dash=[12, 6])
        for x in range(280, BX1, 60):
            if x < 256 + (BX1 - 256) * km:
                dot(ctx, x, MESH_Y, 4, c8)
    kp = prog(t, s8 + 1.2, 1.6)
    if kp > 0:
        lvl = BT - (BT - SLAB_TOP) * kp
        ctx.save(); ctx.new_path(); ctx.move_to(*SLAB_POLY[0])
        for p in SLAB_POLY[1:]: ctx.line_to(*p)
        ctx.close_path(); ctx.clip()
        ctx.rectangle(0, lvl, 1080, 1920); ctx.clip()
        fill_poly(ctx, SLAB_POLY, BG, 0.9)
        draw_concrete(ctx, SLAB_PTS, WHITE, 0.6)
        ctx.restore()
        # redraw mesh + studs over the concrete
        polyline(ctx, [(256, MESH_Y), (BX1, MESH_Y)], 1, c8, 2.5, dash=[12, 6])
        for x in STUDS:
            polyline(ctx, [(x, BT), (x, BT - 62)], 1, WHITE, 7)
            polyline(ctx, [(x - 13, BT - 66), (x + 13, BT - 66)], 1, WHITE, 7)
        if kp >= 1:
            polyline(ctx, [(250, SLAB_TOP), (BX1, SLAB_TOP)], 1, c8, 3)
            polyline(ctx, zigzag_v(BX1, SLAB_TOP, BT), 1, c8, 2, alpha=0.8)
    kst = prog(t, s8 + 3.0, 0.4)
    if kst > 0 and t < r0 + 0.6:
        stamp(ctx, "COMPOSITE", 680, 1110, kst, ORANGE, fade=prog(t, r0, 0.5))
    label(ctx, clamp((t - s8 - 0.6) / 0.7), c8, (530, MESH_Y), (580, 520), "MESH", a=gone(t, r0 + 0.1))
    label(ctx, clamp((t - s8 - 2.0) / 0.7), c8, (880, SLAB_TOP + 30), (960, 460), "CONCRETE SLAB", anchor="r",
          a=gone(t, r0 + 0.1))

    # ---- detail A (steps 3-5)
    detail(ctx, t, tl, prog(t, s3 + 0.1, 0.5) * gone(t, s6 + 0.1, 0.4))

    # ---- result
    if t >= r0:
        pt = prog(t, r0 + 0.6, 0.5)
        if pt > 0:
            text(ctx, "A HANDFUL OF BOLTS.", 600, 520, 40, ORANGE, alpha=pt, bold=True, anchor="c")
        k = prog(t, r0 + 0.3, 0.6) * gone(t, tl.end0 - 0.6, 0.5)
        if k > 0:
            ctx.set_source_rgba(*ORANGE, 0.6 * k * (0.6 + 0.4 * math.sin((t - r0) * 5))); ctx.set_line_width(3)
            ctx.new_path(); ctx.arc(*CEN, 90, 0, 2 * math.pi); ctx.stroke()


# ---------------------------------------------------------------- 3D model (mm): one bay of a steel floor, half poured
def model3d():
    from engine.three_d import box
    P = []
    XS, ZS = (0, 5400), (0, 3900)          # column grid
    TOP = 3000                              # top of the floor beams
    g_ = box(-800, 6200, -300, 0, -800, 4700, 0, "ground"); g_.base = True; P.append(g_)
    for x in XS:                                                              # 1 columns + base plates + fin plates
        for z in ZS:
            P.append(box(x - 260, x + 260, 0, 30, z - 260, z + 260, 1, "steel"))
            P.append(box(x - 150, x - 130, 30, 4300, z - 150, z + 150, 1, "steel"))
            P.append(box(x + 130, x + 150, 30, 4300, z - 150, z + 150, 1, "steel"))
            P.append(box(x - 130, x + 130, 30, 4300, z - 8, z + 8, 1, "steel"))
            for side in (-1, 1):                                              # fin plate toward each beam
                if (x == XS[0] and side < 0) or (x == XS[1] and side > 0): continue
                f0 = x + side * 150; f1 = x + side * 300
                P.append(box(min(f0, f1), max(f0, f1), TOP - 300, TOP - 60, z + 8, z + 24, 1, "steel"))
    for z in ZS:                                                              # 2 beams (I section) between columns
        b0, b1 = XS[0] + 190, XS[1] - 190
        P.append(box(b0, b1, TOP - 22, TOP, z - 100, z + 100, 2, "steel"))
        P.append(box(b0, b1, TOP - 380, TOP - 358, z - 100, z + 100, 2, "steel"))
        P.append(box(b0, b1, TOP - 358, TOP - 22, z - 8, z + 8, 2, "steel"))
        for x in (XS[0] + 230, XS[1] - 230):                                  # 3 bolts (heads exaggerated)
            for y in (TOP - 250, TOP - 180, TOP - 110):
                P.append(box(x - 30, x + 30, y - 30, y + 30, z + 24, z + 80, 3, "steel"))
                P.append(box(x - 26, x + 26, y - 26, y + 26, z - 60, z - 8, 3, "steel"))
    x0d, x1d, z0d, z1d = -300, 5700, -350, 4250
    P.append(box(x0d, x1d, TOP, TOP + 12, z0d, z1d, 4, "steel"))               # 4 deck sheet + ribs
    for x in range(x0d + 80, x1d - 100, 300):
        P.append(box(x, x + 150, TOP + 12, TOP + 60, z0d, z1d, 4, "steel"))
    for z in ZS:                                                              # 5 shear studs (exaggerated)
        for x in range(500, 5000, 450):
            P.append(box(x - 30, x + 30, TOP + 12, TOP + 150, z - 30, z + 30, 5, "steel"))
    for x in range(x0d + 200, x1d, 500):                                      # 6 mesh
        P.append(box(x - 12, x + 12, TOP + 100, TOP + 124, z0d + 50, z1d - 50, 6, "steel"))
    for z in range(z0d + 200, z1d, 500):
        P.append(box(x0d + 50, x1d - 50, TOP + 124, TOP + 148, z - 12, z + 12, 6, "steel"))
    P.append(box(x0d, x1d, TOP + 12, TOP + 200, z0d, 1700, 7, "concrete"))    # 7 slab, back half poured
    cfg = {"target": (2700, 2000, 1950), "yaw": 30, "pitch": 24, "dist": 17000, "scale": 1.75,
           "cy_hook": 1080, "cy_result": 830, "cy_cover": 985, "cover_scale": 0.85}
    return P, cfg
