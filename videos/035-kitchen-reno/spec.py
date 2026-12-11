"""035 Kitchen reno: the order of trades, and why the stone benchtop is measured after the cabinets go in (reno)."""
import math
from engine.blueprint import *

META = {
    "category": "reno",
    "title": "KITCHEN RENO",
    "subtitle": "RENOVATION  //  TYPICAL AU METHOD",
    "dwg": "035",
    "drawing": "KITCHEN RENO",
    "section_label": "ELEVATION OF KITCHEN WALL  (NTS)",
    "hook": ["THE STONE TOP", "IS MADE AFTER", "THE CABINETS."],
    "hook_sub": "THE ORDER OF A KITCHEN RENO",
    "cover": ["THE STONE TOP", "IS MADE AFTER", "THE CABINETS."],
    "question": "Stone, laminate or timber benchtop at your place? Tell us below.",
    "hook_start": 1.0,                 # frame 0: the finished kitchen (the claim is about the benchtop)
    "hook_hot": [6],                   # hook callout: the stone benchtop
    "hook_tag": "STONE BENCHTOP",      # hook tag: names the callout parts on the model
    "xray": {"after_step": 4, "upto": 5, "hot": [4, 5]},       # cabinets in, no benchtop yet
    "focus": {1: (540, 805, 1.0), 5: (540, 805, 1.0)},         # strip-out and detail A span the wall
    "steps": [
        ("STRIP OUT", "The old kitchen comes out. Water and power are capped off."),
        ("ROUGH-IN", "Plumber and electrician run new pipes and cables in the wall."),
        ("BACKING + LINING", "Noggings to carry the wall cabinets. New plasterboard goes on."),
        ("CABINETS IN", "Base cabinets set level on legs. Wall cabinets screwed to noggings."),
        ("TEMPLATE", "The benchtop is measured off the installed cabinets with a template."),
        ("STONE IN", "Cut to the template in a factory, then set onto the cabinets."),
        ("SPLASHBACK", "Goes on after the stone, so it sits right on top of it."),
        ("FIT-OFF", "Plumber and electrician return. Sink, tap, cooktop, rangehood."),
    ],
    "result_line": "MADE TO FIT.",            # carried onto the 3D shot in the result panel
    "result": "Cabinets first. The stone is measured off them, made to fit, and set on top.",
}

NARRATION = {
    "hook": "This stone benchtop was made after the cabinets went in.",
    "steps": [
        "First, the old kitchen is stripped out. Water and power are capped off.",
        "The plumber and electrician rough in. New pipes and cables run through the wall frame.",
        "Noggings go in to carry the wall cabinets. Then the wall is lined with new plasterboard.",
        "The base cabinets go in on adjustable legs, and are set level. Wall cabinets are screwed to the noggings.",
        "Now the benchtop is measured off the installed cabinets, with a template.",
        "The stone is cut to that template in a factory. Then it is set onto the cabinets.",
        "The splashback goes on after the stone, so it sits right on top of it.",
        "Last, the plumber and electrician come back. The sink, tap, cooktop and rangehood go in.",
    ],
    "result": "Cabinets first. The stone is measured off them, made to fit, and set on top.",
    "end": "Follow for more.",
}

CAPTION = """The stone top is made after the cabinets 👇 The order of a kitchen reno.

Typical: a kitchen renovation in an Australian house usually runs in this order. Strip out the old kitchen, with water, gas and power made safe and capped. Rough-in: a licensed plumber (and gasfitter for a gas cooktop) and a licensed electrician run new pipes, waste and cables in the open wall, to the new layout. Extra noggings or backing go in where wall cabinets, the rangehood and heavy fittings will hang, then the walls are patched or relined with plasterboard and set. Base cabinets go in on adjustable legs and are set level, and wall cabinets are fixed back to the studs and backing. Stone, porcelain and other solid benchtops are templated on site once the cabinets are installed, because walls are rarely perfectly straight or square, and are then cut in a factory with the sink and cooktop cut-outs, which commonly takes a week or two before the top is installed. The splashback usually goes on after the benchtop so it sits on it (a glass splashback is measured once the benchtop is in). Finally the trades come back to fit off the sink, tap, cooktop, rangehood and power points, and then the kickboards and finishing touches go on. Note: engineered stone benchtops have been banned in Australia since 1 July 2024.
Typical only. Your engineer's design, the manufacturers' instructions and your local regulations govern.

#kitchenrenovation #kitchenreno #renovation #benchtop #homereno #construction #australia #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS ~0.3 px/mm): elevation of the wall
XL, XR = 70, 1006                      # wall: left (internal corner) and right (cut by the drawing edge)
CEIL, FLOOR = 446, 1160                # ceiling line and floor (2400 high)
TP1, BP0 = 470, 1136                   # underside of the top plate / top of the bottom plate
STUDS = [96, 226, 356, 486, 616, 746, 876, 996]
SW = 8                                 # stud half width (face)
BX = [100, 260, 440, 600, 780, 880, 980]      # base cabinet unit edges (sink unit 260-440, cooktop unit 600-780)
B_TOP, KICK = 898, 1116                # top of the carcasses / top of the kickboard
BT0, BT1 = 878, 898                    # benchtop (stone, NTS thick)
WX = [(100, 270), (270, 440), (440, 600), (780, 880), (880, 980)]   # wall cabinets
W0, W1 = 494, 710                      # top / underside of the wall cabinets
SINK_X, COOK_X = 350, 690
RH = (610, 770, 640, 710)              # rangehood canopy x0, x1, top, bottom
PP = [(520, 820), (900, 820)]          # power points on the splashback
BACK_Y = (512, 692)                    # backing noggings (fixings for the wall cabinets)
STONE_PTS = concrete_points(3501, BX[0] + 3, BT0 + 3, BX[-1] + 12, BT1 - 3, 90)
SLAB_PTS = concrete_points(3502, XL, FLOOR + 4, XR - 4, 1196, 60)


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


def box_(ctx, x0, y0, x1, y1, col, alpha=1.0, fill=0.12, w=2.5):
    if alpha <= 0: return
    fill_poly(ctx, rect_pts(x0, y0, x1, y1)[:4], mix(BG, col, fill), 0.92 * alpha)
    polyline(ctx, rect_pts(x0, y0, x1, y1), 1, col, w, alpha=alpha)


def base_unit(ctx, x0, x1, col, alpha=1.0, dy=0.0, doors=True):
    """A base cabinet in elevation: carcass with doors (or drawers), kickboard below on legs."""
    if alpha <= 0: return
    box_(ctx, x0 + 2, B_TOP + dy, x1 - 2, KICK + dy, col, alpha)
    if doors:
        if x1 - x0 > 150:                                   # pair of doors
            m = (x0 + x1) / 2
            polyline(ctx, [(m, B_TOP + 8 + dy), (m, KICK - 8 + dy)], 1, col, 1.5, alpha=0.7 * alpha)
            for hx in (m - 14, m + 14):
                polyline(ctx, [(hx, B_TOP + 24 + dy), (hx, B_TOP + 64 + dy)], 1, col, 3, alpha=alpha)
        else:                                               # drawers
            for y in (B_TOP + 70, B_TOP + 140):
                polyline(ctx, [(x0 + 8, y + dy), (x1 - 8, y + dy)], 1, col, 1.5, alpha=0.7 * alpha)
            for y in (B_TOP + 30, B_TOP + 100, B_TOP + 170):
                polyline(ctx, [((x0 + x1) / 2 - 18, y + dy), ((x0 + x1) / 2 + 18, y + dy)], 1, col, 3, alpha=alpha)
    for lx in (x0 + 18, x1 - 18):                           # adjustable legs
        polyline(ctx, [(lx, KICK + dy), (lx, FLOOR - 4 + dy)], 1, col, 3, alpha=alpha)
        polyline(ctx, [(lx - 9, FLOOR - 3 + dy), (lx + 9, FLOOR - 3 + dy)], 1, col, 3, alpha=alpha)


def wall_unit(ctx, x0, x1, col, alpha=1.0, dy=0.0):
    if alpha <= 0: return
    box_(ctx, x0 + 2, W0 + dy, x1 - 2, W1 + dy, col, alpha)
    polyline(ctx, [((x0 + x1) / 2 - 18, W1 - 22 + dy), ((x0 + x1) / 2 + 18, W1 - 22 + dy)], 1, col, 3, alpha=alpha)


def outlet(ctx, x, y, col, alpha=1.0, plate=False):
    if alpha <= 0: return
    r = 20 if plate else 15
    box_(ctx, x - r, y - r, x + r, y + r, col, alpha, fill=0.2 if plate else 0.05)
    if plate:
        for dx in (-7, 7):
            polyline(ctx, [(x + dx, y - 6), (x + dx, y + 4)], 1, col, 2.5, alpha=alpha)


# ---------------------------------------------------------------- detail: plan of the benchtop being templated
def detail_a(ctx, t, tl, k):
    a = detail_open(ctx, k, (110, 476, 970, 850), src=(200, 908, 26), title="DETAIL A")
    if not a: return
    s5 = tl.s(5)
    text(ctx, "PLAN OF BENCHTOP", 128, 504, 18, BLUE, bold=True, spacing=1)
    x0, x1, yw, yf = 160, 920, 560, 790                # wall line at the top, bench front at the bottom
    polyline(ctx, [(x0 - 20, yw), (x1 + 20, yw)], 1, WHITE, 3)
    for x in range(x0 - 10, x1 + 20, 26):
        polyline(ctx, [(x, yw - 18), (x + 14, yw - 2)], 1, WHITE, 1.2, alpha=0.4)
    # the real wall isn't straight: a slight bow the template picks up
    wall = [(x0 + (x1 - x0) * u, yw + 4 + 9 * math.sin(math.pi * u)) for u in [i / 20 for i in range(21)]]
    polyline(ctx, wall, 1, WHITE, 1.5, alpha=0.5)
    polyline(ctx, rect_pts(x0, yw, x1, yf), 1, WHITE, 1.5, alpha=0.35, dash=[6, 6])   # cabinets below
    # template strips trace the outline (following the bowed wall), then the cut-outs
    kt = prog(t, s5 + 0.4, 1.2)
    if kt > 0:
        outline = wall + [(x1, yf), (x0, yf), wall[0]]
        polyline(ctx, outline, kt, ORANGE, 5)
    for n, (cx, w, h) in enumerate(((SINK_X, 150, 110), (COOK_X, 140, 130))):
        kc = prog(t, s5 + 1.5 + 0.3 * n, 0.5)
        if kc > 0:
            polyline(ctx, rect_pts(cx - w / 2, 675 - h / 2, cx + w / 2, 675 + h / 2), kc, ORANGE, 4)
    text(ctx, "SINK", SINK_X, 684, 22, WHITE, alpha=prog(t, s5 + 1.8, 0.3), bold=True, anchor="c")
    text(ctx, "COOKTOP", COOK_X, 684, 22, WHITE, alpha=prog(t, s5 + 2.1, 0.3), bold=True, anchor="c")
    km = prog(t, s5 + 2.3, 0.4)
    if km > 0:
        text(ctx, "MEASURED ON SITE", 540, 830, 26, ORANGE, alpha=km, bold=True, anchor="c")
    detail_close(ctx, a)


# ---------------------------------------------------------------- drawing
def draw_section(ctx, t, tl):
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0
    hot = prog(t, r0 + 0.3, 0.5) * gone(t, tl.end0 - 0.6, 0.5) if t >= r0 else 0.0

    # ---- the room: ceiling, floor slab, the corner wall in section, the wall frame
    k0 = prog(t, s1 - 0.4, 0.6)
    if k0 <= 0: return
    fill_poly(ctx, rect_pts(44, CEIL, XL, FLOOR)[:4], mix(BG, WHITE, 0.06), k0)            # corner wall (cut)
    polyline(ctx, rect_pts(44, CEIL, XL, FLOOR), 1, WHITE, 2.5, alpha=k0)
    polyline(ctx, [(XL, CEIL), (XR, CEIL)], 1, WHITE, 3, alpha=k0)
    polyline(ctx, [(XL, FLOOR), (XR, FLOOR)], 1, WHITE, 3, alpha=k0)
    draw_concrete(ctx, SLAB_PTS, WHITE, 0.4 * k0)
    polyline(ctx, zigzag_v(XR, CEIL, FLOOR), 1, WHITE, 2, alpha=0.8 * k0)
    polyline(ctx, rect_pts(XL, CEIL, XR, TP1), 1, WHITE, 2.5, alpha=k0)                    # plates
    polyline(ctx, rect_pts(XL, BP0, XR, FLOOR), 1, WHITE, 2.5, alpha=k0)
    for x in STUDS:
        polyline(ctx, rect_pts(x - SW, TP1, x + SW, BP0), 1, WHITE, 2.5, alpha=k0)
    for i in range(len(STUDS) - 1):                                                         # noggings
        y = 800 + (8 if i % 2 else -8)
        polyline(ctx, rect_pts(STUDS[i] + SW, y - 9, STUDS[i + 1] - SW, y + 9), 1, WHITE, 2, alpha=0.9 * k0)

    # ---- 1 strip out: the old lining and kitchen come off; water and power capped
    c1 = tl.col(1, t)
    k_old = 1 - prog(t, s1 + 1.0, 1.0)                                                      # old kitchen leaves
    old_c = mix(WHITE, ORANGE, prog(t, s1 + 0.1, 0.3))
    kl_old = 1 - prog(t, s1 + 2.0, 0.6)                                                     # old lining comes off
    if kl_old > 0:
        fill_poly(ctx, rect_pts(XL, CEIL, XR, FLOOR)[:4], mix(BG, WHITE, 0.08), 0.95 * kl_old)
        polyline(ctx, rect_pts(XL, CEIL, XR, FLOOR), 1, WHITE, 2, alpha=0.6 * kl_old)
    if k_old > 0:
        dx = 90 * (1 - k_old)
        for x0, x1 in ((110, 330), (330, 560), (560, 790), (790, 980)):
            box_(ctx, x0 + dx, 900, x1 + dx, 1120, old_c, k_old, fill=0.06)
        box_(ctx, 104 + dx, 878, 984 + dx, 900, old_c, k_old, fill=0.15)
        for x0, x1 in ((110, 400), (400, 690)):
            box_(ctx, x0 + dx, 540, x1 + dx, 740, old_c, k_old, fill=0.06)
        for y in range(760, 876, 38):                                                       # old tiles
            polyline(ctx, [(110 + dx, y), (980 + dx, y)], 1, old_c, 1.2, alpha=0.5 * k_old)
        ka = prog(t, s1 + 0.6, 0.4) * k_old
        for y in (640, 1010):
            arrow(ctx, [(720, y), (880, y)], ka, ORANGE, 4, head=14)
    label(ctx, clamp((t - s1 - 0.2) / 0.7), c1, (480, 1000), (430, 1060), "OLD KITCHEN OUT", anchor="l",
          a=gone(t, s1 + 1.9, 0.4))
    kcap = prog(t, s1 + 2.5, 0.4)
    if kcap > 0:                                                                            # capped services
        cc = c1 if t < r0 else WHITE
        for x in (SINK_X - 20, SINK_X + 20):
            polyline(ctx, [(x, FLOOR), (x, 1050)], 1, cc, 3, alpha=kcap * (1 - prog(t, s2 + 0.1, 0.3)))
            box_(ctx, x - 7, 1040, x + 7, 1052, cc, kcap * (1 - prog(t, s2 + 0.1, 0.3)), fill=0.6)
    label(ctx, clamp((t - s1 - 2.6) / 0.7), c1, (SINK_X + 27, 1046), (470, 1000), "CAPPED", anchor="l",
          a=gone(t, s2 + 0.1))

    # ---- 2 rough-in: water + waste to the sink, cables to the power points, rangehood and cooktop
    c2 = tl.col(2, t)
    cc2 = c2 if t < r0 else WHITE
    kw = prog(t, s2 + 0.2, 0.9)
    if kw > 0:
        polyline(ctx, [(SINK_X - 20, FLOOR), (SINK_X - 20, 1000)], kw, cc2, 4)
        polyline(ctx, [(SINK_X + 20, FLOOR), (SINK_X + 20, 1000)], kw, cc2, 4)
        kwa = prog(t, s2 + 0.8, 0.4)
        if kwa > 0:
            polyline(ctx, [(SINK_X, FLOOR), (SINK_X, 1070)], kwa, cc2, 8, alpha=0.9)
            ctx.new_path(); ctx.arc(SINK_X, 1066, 13, 0, 2 * math.pi)
            ctx.set_source_rgba(*mix(BG, cc2, 0.3), kwa); ctx.fill_preserve()
            ctx.set_source_rgba(*cc2, kwa); ctx.set_line_width(2.5); ctx.stroke()
    cables = [[(500, TP1), (500, 800 - 30), (PP[0][0], PP[0][1] - 15)],
              [(890, TP1), (PP[1][0], PP[1][1] - 15)],
              [(COOK_X, TP1), (COOK_X, 590)],
              [(760, TP1), (760, 990), (COOK_X + 15, 1040)]]
    for n, c in enumerate(cables):
        kc = prog(t, s2 + 1.0 + 0.25 * n, 0.7)
        if kc > 0:
            polyline(ctx, c, kc, cc2, 2.5)
    kb = prog(t, s2 + 1.9, 0.4)
    for x, y in PP + [(COOK_X, 600), (COOK_X, 1052)]:
        outlet(ctx, x, y, cc2, kb)
    label(ctx, clamp((t - s2 - 0.6) / 0.7), c2, (SINK_X - 20, 1100), (190, 1040), "WATER + WASTE", anchor="l",
          a=gone(t, s3 + 0.2))
    label(ctx, clamp((t - s2 - 1.5) / 0.7), c2, (890, 700), (860, 760), "CABLES", anchor="r",
          a=gone(t, s3 + 0.2))

    # ---- 3 backing noggings for the wall cabinets, then the new lining
    c3 = tl.col(3, t)
    cc3 = c3 if t < r0 else WHITE
    for n, y in enumerate(BACK_Y):
        kn = prog(t, s3 + 0.2 + 0.3 * n, 0.5)
        if kn <= 0: continue
        for i in range(len(STUDS) - 1):
            if STUDS[i] >= 600 and STUDS[i + 1] <= 760: continue                           # no cabinet here
            box_(ctx, STUDS[i] + SW, y - 10, STUDS[i + 1] - SW, y + 10, cc3, kn, fill=0.25)
    kln = prog(t, s3 + 1.4, 0.9)
    if kln > 0:                                                                             # new sheets rise
        lin = mix(cc3, WHITE, 0.5) if t < s4 else WHITE
        for j, (x0, x1) in enumerate(((XL, 538), (538, XR))):
            kj = prog(t, s3 + 1.4 + 0.4 * j, 0.6)
            if kj <= 0: continue
            dy = 40 * (1 - kj)
            fill_poly(ctx, rect_pts(x0, CEIL + dy, x1, FLOOR + dy)[:4], mix(BG, WHITE, 0.07), 0.9 * kj)
            polyline(ctx, rect_pts(x0, CEIL + dy, x1, FLOOR + dy), 1, lin, 2, alpha=0.8 * kj)
        # the services and backing read through the lining faintly; the outlets sit proud of it
        for y in BACK_Y:
            polyline(ctx, [(XL + 30, y), (XR - 30, y)], 1, WHITE, 1, alpha=0.25 * kln, dash=[8, 8])
        for x, y in PP + [(COOK_X, 600), (COOK_X, 1052)]:
            outlet(ctx, x, y, WHITE, kln)
        for x in (SINK_X - 20, SINK_X + 20):
            box_(ctx, x - 7, 994, x + 7, 1006, WHITE, kln, fill=0.5)
        ctx.new_path(); ctx.arc(SINK_X, 1066, 13, 0, 2 * math.pi)
        ctx.set_source_rgba(*WHITE, kln); ctx.set_line_width(2.5); ctx.stroke()
    label(ctx, clamp((t - s3 - 0.6) / 0.7), c3, (420, BACK_Y[1] + 10), (440, 760), "CABINET BACKING",
          a=gone(t, s4 + 0.2))
    label(ctx, clamp((t - s3 - 2.0) / 0.7), c3, (860, 980), (830, 1040), "NEW LINING", anchor="r",
          a=gone(t, s4 + 0.2))

    # ---- 4 base cabinets rise in and are set level; wall cabinets come down onto the backing
    c4 = tl.col(4, t)
    for n in range(len(BX) - 1):
        kb4 = prog(t, s4 + 0.1 + 0.18 * n, 0.45)
        if kb4 <= 0: continue
        col = c4
        base_unit(ctx, BX[n], BX[n + 1], col, kb4, dy=50 * (1 - kb4), doors=BX[n + 1] - BX[n] != 100)
    kv = prog(t, s4 + 1.3, 0.4) * gone(t, s5 - 0.2, 0.4)
    if kv > 0:                                                                              # level on top
        box_(ctx, 330, B_TOP - 18, 750, B_TOP - 2, ORANGE, kv, fill=0.3)
        box_(ctx, 528, B_TOP - 15, 552, B_TOP - 5, ORANGE, kv, fill=0.9)
    for n, (x0, x1) in enumerate(WX):
        kw4 = prog(t, s4 + 1.9 + 0.15 * n, 0.45)
        if kw4 <= 0: continue
        col = c4
        wall_unit(ctx, x0, x1, col, kw4, dy=-40 * (1 - kw4))
        ks = prog(t, s4 + 2.4 + 0.1 * n, 0.2) * gone(t, s5 + 0.3, 0.4)
        for y in BACK_Y:
            for x in (x0 + 22, x1 - 22):
                dot(ctx, x, y, 5, ORANGE, ks)
    label(ctx, clamp((t - s4 - 1.2) / 0.7), c4, (300, B_TOP - 10), (230, 800), "SET LEVEL", anchor="l",
          a=gone(t, s5 + 0.2))
    label(ctx, clamp((t - s4 - 2.4) / 0.7), c4, (920, BACK_Y[1]), (900, 770), "SCREWED TO BACKING", anchor="r",
          a=gone(t, s5 + 0.2))

    # ---- 5 template: thin strips on the cabinet tops, traced to the wall (detail A shows it in plan)
    c5 = tl.col(5, t)
    ktp = prog(t, s5 + 0.3, 1.0) * gone(t, s6 + 0.2, 0.4)
    if ktp > 0:
        polyline(ctx, [(BX[0] + 2, B_TOP - 4), (BX[-1] + 10, B_TOP - 4)], ktp, ORANGE, 6, dash=[22, 8])
    detail_a(ctx, t, tl, prog(t, s5 + 0.2, 0.6) * gone(t, s6 - 0.45, 0.45))

    # ---- 6 the stone top drops on (made in the factory to the template)
    c6 = tl.col(6, t)
    kst = prog(t, s6 + 0.3, 0.8)
    if kst > 0:
        dy = -70 * (1 - kst)
        col = mix(c6, ORANGE, hot) if t >= r0 else c6
        fill_poly(ctx, rect_pts(BX[0], BT0 + dy, BX[-1] + 14, BT1 + dy)[:4], mix(BG, col, 0.35 + 0.25 * hot), kst)
        polyline(ctx, rect_pts(BX[0], BT0 + dy, BX[-1] + 14, BT1 + dy), 1, col, 3, alpha=kst)
        ctx.save(); ctx.translate(0, dy)
        draw_concrete(ctx, STONE_PTS, col, 0.6 * kst)
        ctx.restore()
        kd = prog(t, s6 + 0.3, 0.3) * gone(t, s6 + 1.2, 0.3)
        for x in (300, 540, 780):
            arrow(ctx, [(x, BT0 - 120), (x, BT0 - 20)], kd, ORANGE, 3, head=12)
    label(ctx, clamp((t - s6 - 1.0) / 0.7), c6, (640, BT0 + 6), (600, 790), "STONE BENCHTOP", anchor="l",
          a=gone(t, s7 + 0.2))
    label(ctx, clamp((t - s6 - 1.8) / 0.7), c6, (200, BT1 - 4), (260, 1000), "CUT TO TEMPLATE", anchor="l",
          a=gone(t, s7 + 0.2))

    # ---- 7 splashback: tiles go on from the stone up to the wall cabinets
    c7 = tl.col(7, t)
    cc7 = c7 if t < r0 else WHITE
    rows = [BT0 - 42 * (i + 1) for i in range(4)]                                           # 4 rows of tiles
    for i, y in enumerate(rows):
        kr = prog(t, s7 + 0.3 + 0.35 * i, 0.4)
        if kr <= 0: continue
        y1 = BT0 if i == 0 else rows[i - 1]
        y0 = max(y, W1)
        fill_poly(ctx, rect_pts(BX[0], y0, BX[-1], y1)[:4], mix(BG, cc7, 0.12), 0.9 * kr)
        polyline(ctx, [(BX[0], y0), (BX[-1], y0)], 1, cc7, 1.5, alpha=kr)
        off = 0 if i % 2 == 0 else 45
        for x in range(BX[0] + off, BX[-1], 90):
            polyline(ctx, [(x, y0), (x, y1)], 1, cc7, 1.2, alpha=0.7 * kr)
    kpp = prog(t, s7 + 1.6, 0.3)
    for x, y in PP:
        outlet(ctx, x, y, cc7 if t < s8 else WHITE, kpp)
    kon = prog(t, s7 + 0.6, 0.4) * gone(t, s8 + 0.1, 0.4)
    if kon > 0:
        polyline(ctx, [(BX[0], BT0 - 1), (BX[-1], BT0 - 1)], 1, ORANGE, 5, alpha=kon)
    label(ctx, clamp((t - s7 - 0.8) / 0.7), c7, (560, BT0 - 2), (590, 1000), "SITS ON THE STONE", anchor="l",
          a=gone(t, s8 + 0.2))

    # ---- 8 fit-off: sink + tap, cooktop, rangehood, power points
    c8 = tl.col(8, t)
    cc8 = c8 if t < r0 else WHITE
    ksk = prog(t, s8 + 0.2, 0.5)
    if ksk > 0:
        polyline(ctx, [(SINK_X - 70, BT1), (SINK_X - 62, 970), (SINK_X + 62, 970), (SINK_X + 70, BT1)], ksk, cc8, 2.5,
                 dash=[8, 5])
        tap = [(SINK_X + 40, BT0), (SINK_X + 40, 790), (SINK_X + 30, 772), (SINK_X + 10, 768), (SINK_X - 5, 780),
               (SINK_X - 8, 805)]
        polyline(ctx, tap, prog(t, s8 + 0.4, 0.6), cc8, 6)
    kck = prog(t, s8 + 1.0, 0.4)
    if kck > 0:
        box_(ctx, COOK_X - 70, BT0 - 8, COOK_X + 70, BT0, cc8, kck, fill=0.5)
    krh = prog(t, s8 + 1.4, 0.5)
    if krh > 0:
        dy = -30 * (1 - krh)
        x0, x1, y0, y1 = RH
        fill_poly(ctx, [(x0 + 50, y0 + dy), (x1 - 50, y0 + dy), (x1, y1 + dy), (x0, y1 + dy)], mix(BG, cc8, 0.15), krh)
        polyline(ctx, [(x0 + 50, y0 + dy), (x1 - 50, y0 + dy), (x1, y1 + dy), (x0, y1 + dy), (x0 + 50, y0 + dy)], 1,
                 cc8, 2.5, alpha=krh)
        box_(ctx, COOK_X - 30, CEIL + 4, COOK_X + 30, y0 + dy, cc8, krh, fill=0.1)
    label(ctx, clamp((t - s8 - 0.6) / 0.7), c8, (SINK_X + 10, 770), (180, 740), "SINK + TAP", anchor="l",
          a=gone(t, r0 + 0.1))
    label(ctx, clamp((t - s8 - 1.1) / 0.7), c8, (COOK_X + 40, BT0 - 6), (720, 1000), "COOKTOP", anchor="l",
          a=gone(t, r0 + 0.1))
    label(ctx, clamp((t - s8 - 1.7) / 0.7), c8, (RH[0] + 15, 700), (590, 780), "RANGEHOOD", anchor="r",
          a=gone(t, r0 + 0.1))

    # ---- result
    if t >= r0:
        pt = prog(t, r0 + 0.6, 0.5)
        if pt > 0:
            ctx.set_source_rgba(*BG, 0.9 * pt); ctx.rectangle(330, 1006, 420, 52); ctx.fill()
            text(ctx, "MADE TO FIT.", 540, 1044, 40, ORANGE, alpha=pt, bold=True, anchor="c")


# ---------------------------------------------------------------- 3D model (mm): one kitchen wall in a room corner
def model3d():
    from engine.three_d import box, member3d
    P = []
    X1, Z1, H = 3600, 2200, 2400
    g_ = box(-300, X1 + 300, -150, 0, -400, Z1 + 300, 0, "ground"); g_.base = True; P.append(g_)
    # 1 wall frame (back wall along x at z -90..0, short return wall on the left at x -90..0)
    P.append(box(0, X1, 0, 45, -90, 0, 1, "timber")); P.append(box(0, X1, H - 45, H, -90, 0, 1, "timber"))
    for x in [22 + 450 * i for i in range(8)] + [X1 - 22]:
        P.append(box(x - 22, x + 23, 45, H - 45, -90, 0, 1, "timber"))
    # 2 services + backing noggings (only seen in the replay / x-ray, before the lining)
    for y in (1530, 2130):
        P.append(box(0, 2000, y - 22, y + 23, -90, 0, 2, "timber"))
        P.append(box(2600, X1, y - 22, y + 23, -90, 0, 2, "timber"))
    for x in (1000, 1100):
        P.append(box(x - 15, x + 15, 0, 600, -60, -30, 2, "pipe"))
    # 3 lining (NTS thick so the frame doesn't read through), plus the return wall
    T = 50
    P.append(box(0, X1, 0, H, 0, T, 3, "board"))
    P.append(box(-120, 0, 0, H, -90, Z1, 3, "board"))
    # 4 base cabinets on a kickboard (each unit its own box so the joints read), 5 wall cabinets
    BXm = [0, 600, 1500, 2100, 2700, 3000]           # sink unit 600-1500? -> 900 wide; cooktop unit 2100-2700
    for x0, x1 in zip(BXm, BXm[1:]):
        P.append(box(x0 + 4, x1 - 4, 150, 870, T, 600, 4, "timber"))
    P.append(box(0, 3000, 0, 150, T, 540, 4, "timber"))
    for x0, x1 in ((0, 600), (600, 1200), (1200, 1800), (2700, 3000)):
        P.append(box(x0 + 4, x1 - 4, 1500, 2220, T, 380, 5, "timber"))
    # 6 stone benchtop (40 mm, NTS 60), in pieces around the sink cut-out (sink 850-1250, z 200-500)
    y0, y1 = 870, 930
    P.append(box(0, 850, y0, y1, T, 620, 6, "precast"))
    P.append(box(1250, 3020, y0, y1, T, 620, 6, "precast"))
    P.append(box(850, 1250, y0, y1, T, 200, 6, "precast"))
    P.append(box(850, 1250, y0, y1, 500, 620, 6, "precast"))
    # 7 splashback (bench to wall cabinets; up to the rangehood in the gap)
    P.append(box(0, 3000, y1, 1500, T, T + 30, 7, "glass"))
    # 8 fit-off: sink bowl, tap, cooktop, rangehood + duct
    P.append(box(860, 1240, 700, y1 - 5, 210, 490, 8, "steel"))
    P.append(member3d((1050, y1, 150), (1050, 1250, 150), 40, 40, 8, "steel"))
    P.append(member3d((1050, 1250, 150), (1050, 1250, 360), 40, 40, 8, "steel"))
    P.append(box(2150, 2650, y1, y1 + 15, 120, 560, 8, "glass"))
    P.append(box(2100, 2700, 1600, 1750, T, 500, 8, "steel"))
    P.append(box(2300, 2500, 1750, H, T, 300, 8, "steel"))
    cfg = {"target": (1500, 1000, 400), "yaw": -28, "pitch": 20, "dist": 15000, "scale": 2.4,
           "cy_hook": 1110, "cy_result": 820, "cy_cover": 985, "cover_scale": 0.85}
    return P, cfg
