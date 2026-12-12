"""036 Sleeper retaining wall: steel posts concreted in, concrete sleepers slid down between them, drainage behind (civil)."""
import math
from engine.blueprint import *

META = {
    "category": "civil",
    "title": "SLEEPER RETAINING WALL",
    "subtitle": "CIVIL  //  TYPICAL AU METHOD",
    "dwg": "036",
    "drawing": "SLEEPER RETAINING WALL",
    "section_label": "SECTION THROUGH WALL  (NTS)",
    "hook": ["THESE SLEEPERS", "AREN'T FIXED.", "THEY SLIDE IN."],
    "hook_sub": "HOW A SLEEPER WALL IS BUILT",
    "cover": ["THESE SLEEPERS", "AREN'T FIXED.", "THEY SLIDE IN."],
    "question": "Timber or concrete sleepers in your backyard? Tell us below.",
    "hook_start": 1.0,                 # frame 0: the finished wall (the claim is about the sleepers)
    "hook_hot": [3],                   # hook callout: the concrete sleepers
    "hook_tag": "CONCRETE SLEEPERS",   # hook tag: names the callout parts on the model
    "xray": {"after_step": 4, "upto": 2, "hot": [1, 2]},     # posts concreted in, no sleepers yet
    "focus": {5: (540, 805, 1.0)},                             # detail A + the stamp span the top band
    "steps": [
        ("SET OUT", "The bank is cut back. Post positions are set out on a string line."),
        ("BORE HOLES", "Holes are bored with an auger. Depth comes from the engineer."),
        ("STEEL POSTS", "Galvanised steel posts stand in the holes, plumb and in line."),
        ("CONCRETE", "The holes are filled with concrete and left to cure."),
        ("SLEEPERS IN", "Concrete sleepers slide down between the posts. No bolts."),
        ("AG DRAIN", "A slotted drain pipe goes behind the bottom sleeper, to stormwater."),
        ("GRAVEL + FABRIC", "Drainage gravel behind the wall. Fabric keeps the soil out of it."),
        ("TOPSOIL", "Soil on top. Rain soaks down to the drain, not against the wall."),
    ],
    "result_line": "THEY JUST SLIDE IN.",      # carried onto the 3D shot in the result panel
    "result": "No bolts. The posts hold the sleepers, and the drain takes the water away.",
}

NARRATION = {
    "hook": "These concrete sleepers aren't fixed in. They just slide into place.",
    "steps": [
        "First, the bank is cut back. The post positions are set out along a string line.",
        "Holes are bored with an auger. Their depth and size come from the engineer's design.",
        "Galvanised steel posts are stood in the holes. Each one is set plumb, and in line.",
        "The holes are filled with concrete. It is left to cure before the wall takes any load.",
        "Now the concrete sleepers slide down between the posts. They sit inside the post flanges. No bolts.",
        "A slotted drain pipe goes in behind the bottom sleeper. It runs to the stormwater.",
        "Drainage gravel is placed behind the wall. Filter fabric keeps the soil from clogging it.",
        "Finally, topsoil goes on top. Rain soaks down to the drain, instead of building up behind the wall.",
    ],
    "result": "No bolts. The posts hold the sleepers, and the drain takes the water away.",
    "end": "Follow for more.",
}

CAPTION = """These sleepers aren't fixed, they slide in 👇 How a sleeper retaining wall is built.

Typical: a concrete sleeper retaining wall in an Australian backyard is usually built from galvanised steel posts (H or C sections) concreted into bored holes, with reinforced concrete sleepers slid down between them. The bank is cut back and the wall line and post positions are set out on a string line, with the posts spaced to suit the sleeper length. Holes are bored with an auger, and their diameter and depth come from the engineer's design, the wall height, the soil and anything above the wall (like a driveway, a fence or a slope). The posts are stood in the holes, set plumb, in line and to height, then the holes are filled with concrete, which is left to cure before the wall is loaded. The sleepers drop down into the post flanges and are held by the posts and the soil behind them. A slotted ag drain in a filter sock or gravel goes behind the bottom sleeper and is run to a legal point of discharge, free-draining gravel is placed behind the wall with geotextile fabric between it and the soil, and topsoil goes on top. Without drainage, water builds up behind the wall and adds load to it.
Walls above a certain height, near a boundary or carrying a driveway or building usually need an engineer's design and may need a building permit. Rules vary by state and council, so check with your building surveyor.
Typical only. Your engineer's design and the manufacturer's instructions govern.

#retainingwall #concretesleepers #landscaping #civilconstruction #backyard #construction #australia #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS): low side left, retained bank right
WX = 400                               # wall centre line
FL = 22                                # post flange offset from the centre line (H post seen in section)
SLW = 15                               # sleeper half thickness (sits between the flanges)
LOW = 920                              # low-side ground / underside of the bottom sleeper
SH = 56                                # sleeper height (5 sleepers)
TOP = LOW - 5 * SH                     # 640: top of the wall
HIGH = 650                             # finished ground on the high side
TS = 690                               # underside of the topsoil = top of the drainage gravel
CUT0, CUT1 = (530, LOW), (710, HIGH)   # the cut batter: toe and crest
HOLE = (WX - 58, WX + 58, 1172)        # bored hole: x0, x1, bottom
POST_B = 1150                          # bottom of the post
PIPE = (WX + 52, LOW - 18, 17)         # ag drain: centre x, y, radius
BOT = 1200


def batter_x(y):
    return CUT0[0] + (CUT1[0] - CUT0[0]) * (CUT0[1] - y) / (CUT0[1] - CUT1[1])


GROUND_PROFILE = [(60, LOW), CUT0, CUT1, (1010, HIGH)]
WEDGE = [(60, LOW), CUT1, CUT0]        # the soil cut away in step 1 (original slope -> new profile)
GRAVEL_POLY = [(WX + SLW, LOW), CUT0, (batter_x(TS), TS), (WX + SLW, TS)]
SOIL_POLY = [(WX + SLW, TS), (batter_x(TS), TS), CUT1, (WX + SLW, HIGH)]
GRAVEL_PTS = gravel(3601, WX + SLW + 4, TS + 4, batter_x(TS), LOW - 4, 150)
HOLE_PTS = concrete_points(3602, HOLE[0] + 3, LOW + 3, HOLE[1] - 3, HOLE[2] - 3, 110,
                           inside=lambda x, y: abs(x - WX) > FL + 5)
SLEEPER_PTS = [concrete_points(3610 + i, WX - SLW + 3, TOP + i * SH + 4, WX + SLW - 3, TOP + (i + 1) * SH - 4, 7)
               for i in range(5)]


def fill_poly(ctx, pts, col, alpha):
    ctx.set_source_rgba(*col, alpha); ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.fill()


def clip_poly(ctx, pts):
    ctx.save(); ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.clip()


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


def box_(ctx, x0, y0, x1, y1, col, alpha=1.0, fill=0.12, w=2.5):
    if alpha <= 0: return
    fill_poly(ctx, rect_pts(x0, y0, x1, y1)[:4], mix(BG, col, fill), 0.95 * alpha)
    polyline(ctx, rect_pts(x0, y0, x1, y1), 1, col, w, alpha=alpha)


def drop(ctx, x, y, r, col, a):
    if a <= 0: return
    ctx.set_source_rgba(*col, a); ctx.new_path()
    ctx.move_to(x, y - 2.2 * r); ctx.curve_to(x + r, y - r, x + r, y + r, x, y + r)
    ctx.curve_to(x - r, y + r, x - r, y - r, x, y - 2.2 * r); ctx.fill()


def h_post_plan(ctx, x, y, col, alpha=1.0, s=1.0):
    """An H post in plan: two flanges parallel to the wall face, the web across between them."""
    if alpha <= 0: return
    f, d = 30 * s, 26 * s
    for yy in (y - d, y + d):
        box_(ctx, x - f, yy - 4 * s, x + f, yy + 4 * s, col, alpha, fill=0.6, w=2)
    box_(ctx, x - 4 * s, y - d, x + 4 * s, y + d, col, alpha, fill=0.6, w=2)


# ---------------------------------------------------------------- detail A: plan of two posts with a sleeper between
def detail_a(ctx, t, tl, k):
    a = detail_open(ctx, k, (520, 414, 1000, 622), src=(WX, 760, 34), title="DETAIL A")
    if not a: return
    s5 = tl.s(5)
    text(ctx, "PLAN", 538, 442, 20, BLUE, bold=True, spacing=1)
    y = 528
    p0, p1 = 620, 900
    # sleepers coming in from both sides (cut by the box) and the one between the posts
    for x0, x1, kk in ((530, p0 - 6, 1.0), (p0 + 6, p1 - 6, prog(t, s5 + 2.0, 0.6)), (p1 + 6, 990, 1.0)):
        if kk <= 0: continue
        col = ORANGE if x0 > p0 else WHITE
        box_(ctx, x0, y - 17, x1, y + 17, col, kk, fill=0.2)
    h_post_plan(ctx, p0, y, WHITE)
    h_post_plan(ctx, p1, y, WHITE)
    kr = prog(t, s5 + 2.5, 0.4)
    if kr > 0:
        for x in (p0, p1):
            ctx.set_source_rgba(*ORANGE, kr); ctx.set_line_width(3); ctx.new_path()
            ctx.arc(x, y, 44, 0, 2 * math.pi); ctx.stroke()
    text(ctx, "SITS IN THE FLANGES", 760, 600, 26, ORANGE, alpha=prog(t, s5 + 2.7, 0.4), bold=True, anchor="c")
    detail_close(ctx, a)


# ---------------------------------------------------------------- drawing
def draw_section(ctx, t, tl):
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0
    hot = prog(t, r0 + 0.3, 0.5) * gone(t, tl.end0 - 0.6, 0.5) if t >= r0 else 0.0

    # ---- ground: the new profile (low side, cut batter, high side); the cut wedge fades out in step 1
    kg = prog(t, s1 - 0.4, 0.6)
    if kg <= 0: return
    clip_poly(ctx, GROUND_PROFILE + [(1010, BOT), (60, BOT)])
    earth_hatch(ctx, 60, HIGH - 10, 1010, BOT, BLUE, 0.3, reveal=kg)
    ctx.restore()
    kw = 1 - prog(t, s1 + 0.3, 1.0)
    if kw > 0:
        clip_poly(ctx, WEDGE)
        earth_hatch(ctx, 60, HIGH - 10, 720, LOW, ORANGE if t > s1 else BLUE, 0.35 * kw)
        ctx.restore()
    if t >= s1:
        polyline(ctx, [(60, LOW), CUT1], 1, WHITE, 1.5, alpha=0.55 * kg * gone(t, s3, 0.5), dash=[8, 7])
    polyline(ctx, GROUND_PROFILE, kg, WHITE, 2.5, alpha=0.9)

    # ---- 1 set out: a peg on the post line, the string line seen end-on
    c1 = tl.col(1, t)
    kp = prog(t, s1 + 1.2, 0.5) * gone(t, s2 + 0.6, 0.4)
    if kp > 0:
        polyline(ctx, [(WX, LOW + 20), (WX, LOW - 70)], 1, c1, 5, alpha=kp)
        polyline(ctx, [(WX, LOW - 52), (WX + 34, LOW - 52)], 1, c1, 2.5, alpha=kp)
        ctx.set_source_rgba(*ORANGE, kp); ctx.set_line_width(3); ctx.new_path()
        ctx.arc(WX + 40, LOW - 52, 7, 0, 2 * math.pi); ctx.stroke()
        polyline(ctx, [(WX, LOW - 70), (WX, TOP - 30)], 1, c1, 1.5, alpha=0.6 * kp, dash=[8, 6])
    label(ctx, clamp((t - s1 - 0.5) / 0.7), c1, ((CUT0[0] + CUT1[0]) / 2, (CUT0[1] + CUT1[1]) / 2), (760, 560),
          "CUT BACK", a=gone(t, s2 + 0.2))
    label(ctx, clamp((t - s1 - 1.6) / 0.7), c1, (WX - 4, LOW - 60), (310, 800), "POST LINE", anchor="r",
          a=gone(t, s2 + 0.2))

    # ---- 2 an auger bores the hole
    c2 = tl.col(2, t)
    kd = prog(t, s2 + 0.2, 1.6)
    hx0, hx1, hb = HOLE
    if kd > 0:
        yb = LOW + (hb - LOW) * kd
        fill_poly(ctx, rect_pts(hx0, LOW, hx1, yb)[:4], BG, 1)
        cc = c2 if t < r0 else WHITE
        polyline(ctx, [(hx0, LOW), (hx0, yb), (hx1, yb), (hx1, LOW)], 1, cc, 2.5)
    ka = prog(t, s2 + 0.1, 0.3) * gone(t, s2 + 2.0, 0.4)
    if ka > 0:                                                         # the auger: stem + flights, spinning
        yb = LOW + (hb - LOW) * kd
        polyline(ctx, [(WX, TOP - 120), (WX, yb - 6)], 1, ORANGE, 6, alpha=ka)
        ph = (t * 9) % 1.0
        y = yb - 10
        pts = []
        while y > TOP - 60:
            u = (LOW + 500 - y) / 34 + ph
            pts.append((WX + 44 * math.sin(u * 2 * math.pi), y))
            y -= 4
        polyline(ctx, pts, 1, ORANGE, 2.5, alpha=0.85 * ka)
        box_(ctx, WX - 40, TOP - 170, WX + 40, TOP - 120, ORANGE, ka, fill=0.3)
    kdim = prog(t, s2 + 1.9, 0.6) * gone(t, s3 + 0.3, 0.4)
    if kdim > 0:
        dim_v(ctx, hx1 + 40, LOW, hb, "TO DESIGN", kdim, col=ORANGE)
    label(ctx, clamp((t - s2 - 0.5) / 0.7), c2, (WX + 40, 720), (560, 600), "AUGER", a=gone(t, s2 + 2.1))
    label(ctx, clamp((t - s2 - 1.6) / 0.7), c2, (hx0, 1080), (290, 1110), "BORED HOLE", anchor="r",
          a=gone(t, s3 + 0.2))

    # ---- 3 the steel post drops into the hole, set plumb
    c3 = tl.col(3, t)
    kpo = prog(t, s3 + 0.2, 0.8)
    if kpo > 0:
        dy = -260 * (1 - kpo)
        col = c3 if t < r0 else WHITE
        fill_poly(ctx, rect_pts(WX - FL, TOP + dy, WX + FL, POST_B + dy)[:4], mix(BG, col, 0.14), kpo)
        for x in (WX - FL, WX + FL):
            polyline(ctx, [(x, TOP + dy), (x, POST_B + dy)], 1, col, 4, alpha=kpo)
        polyline(ctx, [(WX - FL, TOP + dy), (WX + FL, TOP + dy)], 1, col, 2.5, alpha=kpo)
        polyline(ctx, [(WX - FL, POST_B + dy), (WX + FL, POST_B + dy)], 1, col, 2.5, alpha=kpo)
    kpl = prog(t, s3 + 1.3, 0.5) * gone(t, s4 + 0.1, 0.4)
    if kpl > 0:                                                        # plumb: a level held against the flange
        box_(ctx, WX - FL - 22, TOP + 30, WX - FL - 6, TOP + 250, ORANGE, kpl, fill=0.3)
        box_(ctx, WX - FL - 20, TOP + 132, WX - FL - 8, TOP + 148, ORANGE, kpl, fill=0.9)
    label(ctx, clamp((t - s3 - 0.9) / 0.7), c3, (WX + FL, 700), (560, 600), "STEEL POST", a=gone(t, s4 + 0.2))
    label(ctx, clamp((t - s3 - 1.6) / 0.7), c3, (WX - FL - 22, TOP + 200), (300, 760), "SET PLUMB", anchor="r",
          a=gone(t, s4 + 0.2))

    # ---- 4 the hole is filled with concrete
    c4 = tl.col(4, t)
    kc = prog(t, s4 + 0.3, 1.4)
    if kc > 0:
        lvl = hb - (hb - LOW) * kc
        ctx.save(); ctx.new_path(); ctx.rectangle(hx0, lvl, hx1 - hx0, hb - lvl); ctx.clip()
        fill_poly(ctx, rect_pts(hx0, LOW, WX - FL, hb)[:4], BG, 1)
        fill_poly(ctx, rect_pts(WX + FL, LOW, hx1, hb)[:4], BG, 1)
        draw_concrete(ctx, HOLE_PTS, WHITE, 0.6)
        ctx.restore()
        col = c4 if t < r0 else WHITE
        if kc >= 1:
            polyline(ctx, [(hx0, LOW), (hx0, hb), (hx1, hb), (hx1, LOW)], 1, col, 2.5)
            for x in (WX - FL, WX + FL):
                polyline(ctx, [(x, LOW), (x, POST_B)], 1, tl.col(3, t) if t < s4 else WHITE, 4)
    kch = prog(t, s4 + 0.2, 0.3) * gone(t, s4 + 1.8, 0.4)
    if kch > 0:                                                        # concrete falling in from a chute
        polyline(ctx, [(WX + 160, TOP + 40), (WX + 62, LOW - 30)], 1, ORANGE, 6, alpha=kch)
        for n in range(6):
            u = ((t - s4) * 1.5 + n / 6) % 1.0
            dot(ctx, WX + 50 - 4 * (n % 2), LOW - 30 + u * 40, 4, WHITE, kch)
    label(ctx, clamp((t - s4 - 0.8) / 0.7), c4, (hx1 - 14, 1110), (620, 1120), "CONCRETE", a=gone(t, s5 + 0.2))
    label(ctx, clamp((t - s4 - 1.8) / 0.7), c4, (hx0 + 10, LOW + 40), (290, 1010), "LEFT TO CURE", anchor="r",
          a=gone(t, s5 + 0.2))

    # ---- 5 the sleepers slide down between the posts, one on top of the other
    c5 = tl.col(5, t)
    for i in range(5):                                                 # i = 0 bottom
        ks = prog(t, s5 + 0.2 + 0.35 * i, 0.55)
        if ks <= 0: continue
        y1 = LOW - i * SH
        y0 = y1 - SH
        dy = -(y0 - 430) * (1 - ks)                                    # slides down from the top of the drawing
        col = c5 if t < r0 else mix(WHITE, ORANGE, hot)
        box_(ctx, WX - SLW, y0 + 2 + dy, WX + SLW, y1 - 2 + dy, col, ks, fill=0.18 + 0.25 * hot, w=2.5)
        ctx.save(); ctx.translate(0, dy)
        draw_concrete(ctx, SLEEPER_PTS[4 - i], col, 0.7 * ks)
        ctx.restore()
    if s5 <= t:                                                        # post flanges stay visible over the sleepers
        for x in (WX - FL, WX + FL):
            polyline(ctx, [(x, TOP), (x, LOW)], 1, WHITE, 3, alpha=0.85)
    kar = prog(t, s5 + 0.2, 0.3) * gone(t, s5 + 2.0, 0.4)
    if kar > 0:
        arrow(ctx, [(WX - 70, 450), (WX - 70, 560)], kar, ORANGE, 4, head=14)
    kst = prog(t, s5 + 2.4, 0.4)
    if kst > 0 and t < s6 + 0.6:
        stamp(ctx, "NO BOLTS", 225, 540, kst, ORANGE, fade=prog(t, s6, 0.5))
    label(ctx, clamp((t - s5 - 1.6) / 0.7), c5, (WX - SLW, 790), (300, 840), "SLEEPERS", anchor="r",
          a=gone(t, s6 + 0.2))
    detail_a(ctx, t, tl, prog(t, s5 + 1.4, 0.6) * gone(t, s6 - 0.45, 0.45))

    # ---- 6 ag drain behind the bottom sleeper
    c6 = tl.col(6, t)
    kpi = prog(t, s6 + 0.2, 0.6)
    px, py, pr = PIPE
    if kpi > 0:
        dy = -120 * (1 - kpi)
        col = c6 if t < r0 else WHITE
        wet = prog(t, s8 + 1.6, 0.6) * (1 - prog(t, r0 + 0.4, 0.6))
        ctx.set_source_rgba(*mix(BG, mix(col, BLUE, wet), 0.25 + 0.5 * wet), kpi); ctx.new_path()
        ctx.arc(px, py + dy, pr, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(*col, kpi); ctx.set_line_width(3); ctx.set_dash([7, 4]); ctx.new_path()
        ctx.arc(px, py + dy, pr, 0, 2 * math.pi); ctx.stroke(); ctx.set_dash([])
        ctx.set_source_rgba(*col, 0.6 * kpi); ctx.set_line_width(1.5); ctx.new_path()
        ctx.arc(px, py + dy, pr + 6, 0, 2 * math.pi); ctx.stroke()
        dot(ctx, px, py + dy, 4, col, kpi)                             # runs along the wall (out of the page)
    kfl = prog(t, s6 + 1.4, 0.5) * gone(t, s7 + 0.2, 0.4)
    if kfl > 0:
        for n in range(3):
            u = ((t - s6) * 0.9 + n / 3) % 1.0
            drop(ctx, px + 30 + 90 * u, py + 4, 5, BLUE, kfl * (1 - u))
    label(ctx, clamp((t - s6 - 0.6) / 0.7), c6, (px + 10, py + 10), (600, 1010), "AG DRAIN", a=gone(t, s7 + 0.2))
    label(ctx, clamp((t - s6 - 1.6) / 0.7), c6, (px + 14, py + 14), (600, 1070), "RUNS TO STORMWATER",
          a=gone(t, s7 + 0.2))

    # ---- 7 filter fabric along the cut, then drainage gravel up behind the wall
    c7 = tl.col(7, t)
    kf = prog(t, s7 + 0.1, 0.8)
    fab = [(WX + SLW + 6, LOW + 3), (CUT0[0] + 3, LOW + 3), (batter_x(TS) + 3, TS), (WX + SLW + 6, TS)]
    if kf > 0:
        polyline(ctx, fab[:3], kf, BLUE if t >= s8 else c7, 3, dash=[12, 6])
    kgr = prog(t, s7 + 0.8, 1.6)
    if kgr > 0:
        lvl = LOW - (LOW - TS) * kgr
        clip_poly(ctx, GRAVEL_POLY)
        ctx.rectangle(0, lvl, 1080, BOT); ctx.clip()
        fill_poly(ctx, GRAVEL_POLY, BG, 1)
        draw_gravel(ctx, GRAVEL_PTS, WHITE, 0.6)
        ctx.restore()
        if kgr >= 1:
            polyline(ctx, [(WX + SLW, TS), (batter_x(TS), TS)], 1, c7, 2, alpha=0.8)
        # the pipe stays on top of the gravel symbol
        if kpi > 0:
            col = c6 if t < r0 else WHITE
            ctx.set_source_rgba(*col, 1); ctx.set_line_width(3); ctx.set_dash([7, 4]); ctx.new_path()
            ctx.arc(px, py, pr, 0, 2 * math.pi); ctx.stroke(); ctx.set_dash([])
    label(ctx, clamp((t - s7 - 1.4) / 0.7), c7, (500, 780), (620, 520), "DRAINAGE GRAVEL", a=gone(t, s8 + 0.2))
    label(ctx, clamp((t - s7 - 0.6) / 0.7), BLUE if t >= s8 else c7, (batter_x(820) + 3, 820), (640, 1060),
          "FILTER FABRIC", a=gone(t, s8 + 0.2))

    # ---- 8 topsoil on top; rain soaks down through the gravel to the drain
    c8 = tl.col(8, t)
    kts = prog(t, s8 + 0.2, 0.9)
    if kts > 0:
        lvl = TS - (TS - HIGH) * kts
        clip_poly(ctx, SOIL_POLY)
        ctx.rectangle(0, lvl, 1080, BOT); ctx.clip()
        fill_poly(ctx, SOIL_POLY, BG, 1)
        earth_hatch(ctx, WX, HIGH - 10, 720, TS, WHITE, 0.25)
        ctx.restore()
        if kts >= 1:
            col = c8 if t < r0 else WHITE
            polyline(ctx, [(WX + SLW, HIGH), CUT1], 1, col, 2.5)
            for x in range(WX + 40, 1000, 36):                            # grass on the high side
                y = HIGH
                for dx in (-5, 0, 5):
                    polyline(ctx, [(x, y), (x + dx * 1.6, y - 14)], 1, col, 1.5, alpha=0.7)
    krn = prog(t, s8 + 1.0, 0.5) * gone(t, r0 + 0.3, 0.5)
    if krn > 0:
        for n in range(7):                                              # rain falls, then soaks down to the pipe
            u = ((t - s8) * 0.55 + n / 7) % 1.0
            x0 = 450 + 38 * n
            if u < 0.35:
                x, y = x0, 450 + (HIGH - 10 - 450) * u / 0.35
            else:
                v = (u - 0.35) / 0.65
                x = x0 + (px + 8 - x0) * v ** 1.5
                y = HIGH + (py - 6 - HIGH) * v
            drop(ctx, x, y, 5, BLUE, 0.9 * krn)
    label(ctx, clamp((t - s8 - 0.6) / 0.7), c8, (640, HIGH + 18), (760, 560), "TOPSOIL", a=gone(t, r0 + 0.1))
    label(ctx, clamp((t - s8 - 1.8) / 0.7), BLUE, (px - 10, py - 10), (330, 1050), "TO THE DRAIN", anchor="r",
          a=gone(t, r0 + 0.1))

    # ---- result
    if t >= r0:
        pt = prog(t, r0 + 0.6, 0.5)
        if pt > 0:
            ctx.set_source_rgba(*BG, 0.9 * pt); ctx.rectangle(300, 500, 480, 56); ctx.fill()
            text(ctx, "THEY JUST SLIDE IN.", 540, 540, 40, ORANGE, alpha=pt, bold=True, anchor="c")


# ---------------------------------------------------------------- 3D model (mm): a run of wall, 3 bays, bank behind
def model3d():
    from engine.three_d import box
    P = []
    B, NB = 2000, 3                         # bay (post centres) and number of bays
    L = B * NB
    HW, NS, SHm = 1000, 5, 200              # wall height, sleepers per bay, sleeper height
    GX, ZB, ZF = 700, 1900, 1600            # ground beyond the ends, behind the wall, in front of it
    g_ = box(-GX, L + GX, -400, 0, -ZB, ZF, 0, "ground"); g_.base = True; P.append(g_)
    # 0 the cut bank behind (there before the wall), crest at the high side level
    P.append(box(-GX, L + GX, 0, HW - 50, -ZB, -620, 0, "ground"))
    P.append(box(-GX, -150, 0, HW - 50, -620, -60, 0, "ground"))
    P.append(box(L + 150, L + GX, 0, HW - 50, -620, -60, 0, "ground"))
    # 1 concrete in the bored holes (tops just proud of the ground), 2 galvanised H posts (flanges + web, NTS thick)
    xs = [B * i for i in range(NB + 1)]
    for x in xs:
        P.append(box(x - 220, x + 220, -300, 30, -220, 220, 1, "concrete"))
    for x in xs:
        P.append(box(x - 80, x + 80, 30, HW, 55, 85, 2, "steel"))
        P.append(box(x - 80, x + 80, 30, HW, -85, -55, 2, "steel"))
        P.append(box(x - 12, x + 12, 30, HW, -55, 55, 2, "steel"))
    # 3 concrete sleepers sitting in the flanges (each its own block so the courses read)
    for x0, x1 in zip(xs, xs[1:]):
        for j in range(NS):
            P.append(box(x0 + 16, x1 - 16, 30 + j * SHm + 6, 30 + (j + 1) * SHm - 6, -50, 50, 3, "precast"))
    # 4 ag drain behind the bottom sleeper, 5 drainage gravel, 6 topsoil
    P.append(box(-100, L + 100, 30, 190, -260, -100, 4, "pipe"))
    P.append(box(-60, L + 60, 0, HW - 200, -620, -55, 5, "sand"))
    P.append(box(-60, L + 60, HW - 200, HW - 50, -620, -55, 6, "ground"))
    cfg = {"target": (L / 2, 350, -300), "yaw": 38, "pitch": 24, "dist": 15000, "scale": 1.9,
           "cy_hook": 1110, "cy_result": 830, "cy_cover": 985, "cover_scale": 0.85}
    return P, cfg
