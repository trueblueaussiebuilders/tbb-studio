"""029 Timber deck: how a backyard timber deck is built, and why every gap in it is there on purpose (reno)."""
import math
from engine.blueprint import *

META = {
    "category": "reno",
    "title": "TIMBER DECK",
    "subtitle": "RENOVATION  //  TYPICAL AU METHOD",
    "dwg": "029",
    "drawing": "TIMBER DECK",
    "section_label": "SECTION THROUGH DECK  (NTS)",
    "hook": ["EVERY GAP", "IN THIS DECK", "IS ON PURPOSE."],
    "hook_sub": "HOW A BACKYARD DECK IS BUILT",
    "cover": ["EVERY GAP", "IN THIS DECK", "IS ON PURPOSE."],
    "question": "Timber or composite decking at your place? Tell us below.",
    "hook_start": 0.75,                # frame 0: footings, posts, bearers, joists and the first boards (orange)
    "hook_hot": [6, 7, 8],             # hook callout: the decking boards (the gaps are between them)
    "hook_tag": "DECK BOARD GAPS",    # hook tag: names the callout parts on the model
    "xray": {"after_step": 4, "upto": 5, "hot": [5]},     # joists on the bearers; boards still to come
    "focus": {7: (540, 600, 1.0)},     # step 7: the whole deck (rain through every gap) + detail A above it
    "steps": [
        ("FOOTINGS", "Footing holes are dug in a grid and filled with concrete pads."),
        ("POST STIRRUPS", "Steel stirrups hold each post up off the concrete, so it can dry out."),
        ("POSTS + BEARERS", "Posts are bolted into the stirrups. Bearers run along the house on top."),
        ("JOISTS", "Joists sit across the bearers, evenly spaced, each fixed with a bracket."),
        ("AIR UNDERNEATH", "Air flows under the deck. Timber that can dry out lasts much longer."),
        ("BOARDS + SPACERS", "Boards go on with a spacer between each one, then get screwed down."),
        ("SWELL + SHRINK", "Wet timber swells, dry timber shrinks. The gaps give it room."),
        ("GAP AT THE WALL", "The boards stop short of the wall. Water drains, weep holes stay clear."),
    ],
    "result": "Under the posts, under the deck, between the boards, at the wall: every gap has a job.",
}

NARRATION = {
    "hook": "Every gap in this deck is there on purpose.",
    "steps": [
        "First, footing holes are dug in a grid. Each one gets a concrete pad.",
        "Steel post stirrups are set into the concrete. They hold each post up off the concrete, so it can dry out.",
        "The posts are bolted into the stirrups. Bearers sit on top of the posts, running along the house.",
        "Joists sit across the bearers, evenly spaced. Each one is fixed down with a bracket.",
        "Air needs to move under the deck. Timber that can dry out lasts much longer.",
        "The decking boards go on, with a spacer between each one. Then they're screwed down.",
        "Timber swells when it's wet, and shrinks when it dries. The gaps give it room, and let the rain drain through.",
        "The last gap is at the house wall. Water drains away, and the weep holes in the wall stay clear.",
    ],
    "result": "Under the posts, under the deck, between the boards and at the wall. Every gap has a job.",
    "end": "Follow for more.",
}

CAPTION = """Every gap in this deck is on purpose 👇 How a backyard timber deck is built.

Typical: a deck is set out and footing holes are dug in a grid, then filled with concrete. Galvanised steel post stirrups (post supports) are cast into the footings, so the bottom of each post sits clear of the concrete and the ground and can dry out. Posts are bolted into the stirrups, and bearers run on top of them, often parallel to the house. Joists sit across the bearers at an even spacing (commonly around 450 mm, depending on the board size and the span tables) and are fixed down with framing brackets or straps. The deck needs air moving underneath it, so the framing can dry out after rain. Decking boards are laid across the joists with a small gap between each one, usually a few millimetres set with spacers, then screwed or nailed down. Timber swells when it gets wet and shrinks as it dries; the gaps give it room to move and let water drain through. A gap is also left where the deck meets the house, so water can drain and the wall's weep holes and subfloor vents aren't blocked.
Timber for decks is usually a durable hardwood or treated pine rated for outdoor use above ground (posts in or near the ground need a higher rating). Footing sizes, spans, fixings and board gaps depend on the timber, the deck's size and height, the site and the span tables or engineer's design. Decks more than about 1 m above the ground need a balustrade, and many decks need council approval.
Typical only. Your engineer's design governs.

#deck #deckbuild #decking #renovation #backyard #diy #australia #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS): house on the left, yard to the right
FL = 790                              # house floor (slab top)
WX = 180                              # outer face of the brick wall
WTOP = 520                            # top of the wall on the drawing (cut; drawn 90px higher, see OY)
OY = -90                              # the whole section is drawn 90px higher than these numbers
DT, DB = 812, 834                     # decking board top / underside (= joist top)
JB = 894                              # joist underside (= bearer top)
BB = 964                              # bearer underside (= post top)
J0, J1 = 196, 975                     # joist ends
PX = (370, 630, 890)                  # posts / bearers / footings
BRD0, BRDW, BRDG = 214, 34, 8         # first board x, board width, gap between boards
NB = 18                               # boards
STIR = 26                             # post bottom clear of the concrete


def gl(x):
    """Ground line: falls away from the house."""
    return 1030 + 30 * (x - WX) / 830


def pad_top(x): return gl(x) - 6
def post_bottom(x): return pad_top(x) - STIR


def board_x(i, grow=0.0):
    """Board i's left/right edges; `grow` widens each board about its centre (px each side)."""
    x0 = BRD0 + i * (BRDW + BRDG)
    return x0 - grow, x0 + BRDW + grow


GAP6 = board_x(6)[1] + BRDG / 2       # the gap between boards 6 and 7 (the one the labels point at)
SLAB_CONC = concrete_points(291, 60, FL, WX, 1190, 90,
                            inside=lambda x, y: 64 < x < WX - 4 and FL + 4 < y < 1186)


def fill_poly(ctx, pts, col, alpha):
    ctx.set_source_rgba(*col, alpha); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.fill()


def arrow(ctx, pts, p, col, width=3, alpha=1.0, head=12):
    """Polyline that draws on with an arrowhead at its tip."""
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


def drop(ctx, x, y, r, col, a):
    """A water drop."""
    if a <= 0: return
    ctx.set_source_rgba(*col, a)
    ctx.move_to(x, y - 2.2 * r); ctx.curve_to(x + r, y - r, x + r, y + r, x, y + r)
    ctx.curve_to(x - r, y + r, x - r, y - r, x, y - 2.2 * r); ctx.fill()


def air_path(y, x0, x1, phase):
    return [(x, y + 6 * math.sin((x - x0) / 38 + phase)) for x in range(int(x0), int(x1) + 1, 10)]


def draw_section(ctx, t, tl):
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0
    ctx.save(); ctx.translate(0, OY)

    # ---- the house: slab and brick veneer wall (existing), ground falling away from it
    kg = prog(t, s1 - 0.2, 0.6)
    if kg > 0:
        gpts = [(WX, gl(WX)), (1010, gl(1010))]
        ctx.save(); ctx.move_to(WX, gl(WX)); ctx.line_to(1010, gl(1010)); ctx.line_to(1010, 1300)
        ctx.line_to(WX, 1300); ctx.close_path(); ctx.clip()
        earth_hatch(ctx, WX, 1020, 1010, 1300, BLUE, 0.3, reveal=kg)
        ctx.restore()
        polyline(ctx, gpts, kg, WHITE, 2, alpha=0.8)
        fill_poly(ctx, rect_pts(60, FL, WX, 1190)[:4], BG, kg)
        draw_concrete(ctx, SLAB_CONC, WHITE, 0.45 * kg)
        polyline(ctx, [(60, FL), (WX, FL), (WX, 1190)], kg, WHITE, 2.5, alpha=0.85)
        polyline(ctx, [(60, FL), (60, 1190)], kg, WHITE, 1.5, alpha=0.5, dash=[8, 6])
        # brick veneer (outer 30px), cavity, frame
        for c in range((FL - WTOP) // 24):
            y1 = FL - c * 24; y0 = y1 - 24
            if c == 1: continue                                   # weep hole course drawn below
            polyline(ctx, rect_pts(150, y0 + 2, WX, y1), kg, WHITE, 1.5, alpha=0.7)
        y1 = FL - 24; y0 = y1 - 24                                # 2nd course: bricks with an open joint
        polyline(ctx, [(150, y0 + 2), (WX, y0 + 2)], kg, WHITE, 1.5, alpha=0.7)
        polyline(ctx, [(150, y1), (WX, y1)], kg, WHITE, 1.5, alpha=0.7)
        polyline(ctx, [(150, y0 + 2), (150, y1)], kg, WHITE, 1.5, alpha=0.7)
        polyline(ctx, rect_pts(92, WTOP, 128, FL), kg, WHITE, 2, alpha=0.6)
        polyline(ctx, [(84, WTOP), (84, FL)], kg, WHITE, 1.5, alpha=0.5)
        polyline(ctx, [(60, WTOP - 6), (100, WTOP + 6), (140, WTOP - 6), (190, WTOP + 4)], kg, WHITE, 1.5,
                 alpha=0.5)                                       # break line: the wall carries on up

    # ---- 1 footing holes dug, then concrete pads poured
    c1 = tl.col(1, t)
    for j, x in enumerate(PX):
        kh = prog(t, s1 + 0.1 + 0.25 * j, 0.5)
        if kh <= 0: continue
        top, bot = gl(x), gl(x) + 110
        polyline(ctx, [(x - 55, top), (x - 55, bot), (x + 55, bot), (x + 55, top)], kh, c1, 2.5, dash=[8, 5])
        kc = prog(t, s1 + 1.3 + 0.3 * j, 0.6)
        if kc > 0:
            yt = bot - (bot - pad_top(x)) * kc
            fill_poly(ctx, rect_pts(x - 55, yt, x + 55, bot)[:4], BG, 1)
            ctx.save(); ctx.rectangle(x - 55, yt, 110, bot - yt); ctx.clip()
            draw_concrete(ctx, concrete_points(300 + j, x - 52, pad_top(x) + 3, x + 52, bot - 3, 30), WHITE, 0.6)
            ctx.restore()
            polyline(ctx, rect_pts(x - 55, yt, x + 55, bot), 1, c1, 3)
    label(ctx, clamp((t - s1 - 0.8) / 0.7), c1, (PX[0] + 40, gl(PX[0]) + 40), (460, 1190), "FOOTING HOLE",
          a=gone(t, s1 + 2.0))
    label(ctx, clamp((t - s1 - 2.2) / 0.7), c1, (PX[1] + 30, gl(PX[1]) + 60), (720, 1190), "CONCRETE PAD",
          a=gone(t, s2 + 0.3))

    # ---- 2 steel stirrups: a pin cast into each pad, a saddle and two side straps; the post sits clear of the pad
    c2 = tl.col(2, t)
    for j, x in enumerate(PX):
        k = prog(t, s2 + 0.1 + 0.3 * j, 0.6)
        if k <= 0: continue
        pb = post_bottom(x)
        rise = (1 - k) * 40
        polyline(ctx, [(x, pad_top(x) + 55 - rise), (x, pb - rise)], 1, c2, 4, alpha=k)          # pin
        polyline(ctx, [(x - 22, pb - rise), (x + 22, pb - rise)], 1, c2, 4, alpha=k)              # saddle
        for sx in (-22, 22):
            polyline(ctx, [(x + sx, pb - rise), (x + sx, pb - 46 - rise)], 1, c2, 4, alpha=k)    # straps
    kd = prog(t, s2 + 1.6, 0.6) * gone(t, s3 + 0.4)
    if kd > 0:
        x = PX[2]
        dim_v(ctx, x + 58, post_bottom(x), pad_top(x), "", kd, col=ORANGE)
    label(ctx, clamp((t - s2 - 0.9) / 0.7), c2, (PX[1] - 22, post_bottom(PX[1]) - 30), (520, 920),
          "POST STIRRUP", anchor="r", a=gone(t, s3 + 0.3))
    label(ctx, clamp((t - s2 - 2.0) / 0.7), ORANGE, (PX[2] + 58, post_bottom(PX[2]) + STIR / 2), (960, 960),
          "CLEAR", anchor="r", a=gone(t, s3 + 0.3))

    # ---- 3 posts drop into the stirrups (bolt dots), bearers land on top (cut, with a grain cross)
    c3 = tl.col(3, t)
    for j, x in enumerate(PX):
        k = prog(t, s3 + 0.1 + 0.25 * j, 0.5)
        if k <= 0: continue
        dy = (1 - k) * -70
        pb = post_bottom(x)
        fill_poly(ctx, rect_pts(x - 18, BB + dy, x + 18, pb + dy)[:4], BG, 1)
        polyline(ctx, rect_pts(x - 18, BB + dy, x + 18, pb + dy), 1, c3, 3)
        dot(ctx, x, pb - 24 + dy, 4, c3, k)
    for j, x in enumerate(PX):
        k = prog(t, s3 + 1.2 + 0.25 * j, 0.5)
        if k <= 0: continue
        dy = (1 - k) * -60
        fill_poly(ctx, rect_pts(x - 28, JB + dy, x + 28, BB + dy)[:4], BG, 1)
        polyline(ctx, rect_pts(x - 28, JB + dy, x + 28, BB + dy), 1, c3, 3)
        polyline(ctx, [(x - 28, JB + dy), (x + 28, BB + dy)], 1, c3, 1.5, alpha=0.6)
        polyline(ctx, [(x + 28, JB + dy), (x - 28, BB + dy)], 1, c3, 1.5, alpha=0.6)
    label(ctx, clamp((t - s3 - 0.9) / 0.7), c3, (PX[0] + 18, 1000), (470, 1010), "POST", a=gone(t, s4 + 0.3))
    label(ctx, clamp((t - s3 - 1.9) / 0.7), c3, (PX[1] + 28, 930), (720, 760), "BEARER", a=gone(t, s4 + 0.3))

    # ---- 4 a joist lands across the bearers; a bracket at every bearer
    c4 = tl.col(4, t)
    kj = prog(t, s4 + 0.1, 0.7)
    if kj > 0:
        dy = (1 - kj) * -60
        fill_poly(ctx, rect_pts(J0, DB + dy, J1, JB + dy)[:4], BG, 1)
        polyline(ctx, rect_pts(J0, DB + dy, J1, JB + dy), 1, c4, 3)
        for x in range(J0 + 40, J1 - 20, 60):                                     # timber grain
            polyline(ctx, [(x, DB + 18 + dy), (x + 40, DB + 22 + dy)], 1, c4, 1.2, alpha=0.4)
    for j, x in enumerate(PX):
        k = prog(t, s4 + 1.1 + 0.25 * j, 0.4)
        if k <= 0: continue
        polyline(ctx, [(x + 28 + 4, JB - 40), (x + 28 + 4, JB + 4), (x + 28 + 4, JB + 30)], k, c4, 4)
        dot(ctx, x + 32, JB - 22, 3.5, c4, k); dot(ctx, x + 32, JB + 16, 3.5, c4, k)
    label(ctx, clamp((t - s4 - 0.6) / 0.7), c4, (500, 864), (540, 700), "JOIST", a=gone(t, s5 + 0.3))
    label(ctx, clamp((t - s4 - 1.6) / 0.7), c4, (PX[0] + 32, JB - 30), (330, 640), "BRACKET", anchor="r",
          a=gone(t, s5 + 0.3))

    # ---- 5 air moves under the deck (blue drifting arrows), the AIR GAP between joist and ground
    c5 = tl.col(5, t)
    ka = prog(t, s5 + 0.1, 0.5) * gone(t, s6 + 0.6, 0.6)
    if ka > 0:
        for j, (y, ph) in enumerate(((1004, 0.0), (1034, 1.7))):
            off = ((t - s5) * 70 + j * 90) % 180
            for x0 in range(220 - 180 + int(off), 980, 180):
                xa, xb = max(x0, 205), min(x0 + 120, 990)
                if xb - xa < 30: continue
                yy = y + 10 * (xa - WX) / 830
                arrow(ctx, air_path(yy, xa, xb, ph + j), 1, BLUE, 3, alpha=0.85 * ka, head=11)
    kv = prog(t, s5 + 1.2, 0.6) * gone(t, s6, 0.4)
    if kv > 0:
        x = 760
        dim_v(ctx, x, JB, gl(x) - 2, "AIR GAP", kv, col=c5 if t < s6 else BLUE)
    label(ctx, clamp((t - s5 - 0.6) / 0.7), BLUE, (520, 1014), (540, 1150), "AIRFLOW", a=gone(t, s6 + 0.3))

    # ---- 6 boards laid from the wall out, a spacer in each gap, screws into the joist
    c6 = tl.col(6, t)
    grow = 0.0
    if t >= s7:                                    # 7: wet -> swell (gaps nearly close), dry -> shrink (gaps open)
        grow = 3.0 * prog(t, s7 + 0.4, 0.8) - 5.0 * prog(t, s7 + 2.4, 0.8) + 2.0 * prog(t, s7 + 4.0, 0.6)
    for i in range(NB):
        k = prog(t, s6 + 0.1 + 0.11 * i, 0.25)
        if k <= 0: break
        x0, x1 = board_x(i, grow)
        dy = (1 - k) * -40
        col = c6
        if s7 <= t < s8: col = mix(WHITE, ORANGE, 0.6 * prog(t, s7 + 0.3, 0.4) * gone(t, s7 + 4.4, 0.6))
        fill_poly(ctx, rect_pts(x0, DT + dy, x1, DB + dy)[:4], BG, 1)
        polyline(ctx, rect_pts(x0, DT + dy, x1, DB + dy), 1, col, 2.5)
        ks = prog(t, s6 + 2.6 + 0.06 * i, 0.3)                                     # screw
        if ks > 0:
            xc = (x0 + x1) / 2
            polyline(ctx, [(xc, DT - 14 + 14 * ks), (xc, DT + 28 * ks)], 1, col, 2.5)
    for i in range(3):                                                              # spacers being pulled out
        gx = board_x(i + 5)[1] + BRDG / 2
        k = prog(t, s6 + 0.7 + 0.11 * (i + 5), 0.3) * gone(t, s6 + 2.4, 0.4)
        if k > 0:
            polyline(ctx, [(gx, DT - 34), (gx, DT + 6)], 1, ORANGE, 4, alpha=k)
    label(ctx, clamp((t - s6 - 1.2) / 0.7), c6, (board_x(9)[0] + 16, DT), (560, 690), "DECKING BOARD",
          a=gone(t, s7 + 0.2))
    label(ctx, clamp((t - s6 - 1.0) / 0.7), ORANGE, (GAP6, DT - 30), (400, 620), "SPACER", anchor="r",
          a=gone(t, s6 + 2.5))

    # ---- 7 rain: drops fall through the gaps while the boards swell, then they dry and shrink (detail box above)
    kr = prog(t, s7 + 0.1, 0.4) * gone(t, s7 + 2.2, 0.5)
    if kr > 0:
        for i in range(2, NB - 1, 3):
            gx = board_x(i)[1] + BRDG / 2
            for n in range(3):
                u = ((t - s7) * 0.9 + n / 3 + i * 0.13) % 1.0
                y = 560 + u * 520
                drop(ctx, gx, y, 5, BLUE, 0.9 * kr * (1 - clamp((y - 1040) / 40)))
    kb = prog(t, s7 + 0.2, 0.5) * gone(t, s8 + 0.2, 0.5)
    # detail A: two boards and the gap between them at ~4x, in the top band; it grows out of a gap on the deck
    bx0, by0, bx1, by1 = 470, 520, 1000, 720
    ka = detail_open(ctx, kb, (bx0, by0, bx1, by1), src=(board_x(12)[1] + BRDG / 2, (DT + DB) / 2, 22),
                     title="DETAIL A")
    if ka:
        kb = 1.0                                   # the box fades as a whole (detail_close)
        cx, g = 735, 4 * (BRDG - 2 * grow)
        bw = 4 * (BRDW + 2 * grow) * 0.7
        top, bot = 610, 680
        col7 = mix(WHITE, ORANGE, 0.8 * gone(t, s7 + 4.4, 0.6))
        for sgn in (-1, 1):
            xa = cx + sgn * g / 2; xb = xa + sgn * bw
            fill_poly(ctx, rect_pts(min(xa, xb), top, max(xa, xb), bot)[:4], BG, kb)
            polyline(ctx, rect_pts(min(xa, xb), top, max(xa, xb), bot), 1, col7, 3, alpha=kb)
            for gy in (628, 645, 662):
                polyline(ctx, [(min(xa, xb) + 8, gy), (max(xa, xb) - 8, gy + 3)], 1, col7, 1.2, alpha=0.4 * kb)
        polyline(ctx, [(cx - g / 2, 585), (cx + g / 2, 585)], 1, ORANGE, 2.5, alpha=kb)
        for x in (cx - g / 2, cx + g / 2):
            polyline(ctx, [(x, 573), (x, 597)], 1, ORANGE, 2.5, alpha=kb)
        wet = prog(t, s7 + 0.4, 0.6) * gone(t, s7 + 2.3, 0.4)
        dry = prog(t, s7 + 2.5, 0.5) * gone(t, s7 + 4.0, 0.4)
        text(ctx, "WET: SWELLS", bx0 + 16, by0 + 32, 24, BLUE, alpha=kb * wet, bold=True)
        text(ctx, "DRY: SHRINKS", bx0 + 16, by0 + 32, 24, ORANGE, alpha=kb * dry, bold=True)
        text(ctx, "GAP", cx, 708, 24, ORANGE, alpha=kb, bold=True, anchor="c")
        detail_close(ctx, ka)
    label(ctx, clamp((t - s7 - 0.8) / 0.7), BLUE, (board_x(8)[1] + 4, DT - 40), (420, 700), "RAIN DRAINS",
          anchor="r", a=gone(t, s7 + 2.3))

    # ---- 8 the gap at the house wall: water runs down the wall and drains; the weep hole stays clear
    c8 = tl.col(8, t)
    if t >= r0: c8 = mix(WHITE, ORANGE, prog(t, r0 + 0.2, 0.5) * gone(t, tl.end0 - 0.6, 0.5))
    kw = prog(t, s8 + 0.1, 0.6)
    if kw > 0:
        fill_poly(ctx, rect_pts(WX + 2, DT - 4, BRD0 - 2, gl(WX) - 2)[:4], ORANGE, 0.16 * kw)
        polyline(ctx, [(WX + 4, DT - 10), (BRD0 - 4, DT - 10)], kw, c8, 3)
        for x in (WX + 4, BRD0 - 4):
            polyline(ctx, [(x, DT - 20), (x, DT)], kw, c8, 3)
    kwd = prog(t, s8 + 0.9, 1.6) * gone(t, s8 + 3.6, 0.4)
    if kwd > 0:
        y = 690 + (gl(WX) - 690) * kwd
        drop(ctx, WX + 12, y, 6, BLUE, 0.95)
        polyline(ctx, [(WX + 12, 690), (WX + 12, y - 12)], 1, BLUE, 2, alpha=0.4)
    kwh = prog(t, s8 + 1.8, 0.5)
    if kwh > 0:                                                    # the weep hole (open joint) above the deck
        polyline(ctx, rect_pts(150, FL - 46, 162, FL - 26), kwh, c8, 3)
    label(ctx, clamp((t - s8 - 0.6) / 0.7), c8, ((WX + BRD0) / 2, DT - 12), (330, 690), "GAP AT WALL",
          a=gone(t, r0 + 0.1))
    label(ctx, clamp((t - s8 - 2.0) / 0.7), c8, (162, FL - 36), (330, 600), "WEEP HOLE CLEAR",
          a=gone(t, r0 + 0.1))

    # ---- result: every gap flashes in turn (stirrups, air gap, board gaps, wall gap)
    if t >= r0:
        seq = [(PX[0], post_bottom(PX[0])), (PX[1], post_bottom(PX[1])), (PX[2], post_bottom(PX[2]))]
        for j, (x, y) in enumerate(seq):
            a = prog(t, r0 + 0.3 + 0.12 * j, 0.3) * gone(t, tl.end0 - 0.6, 0.5)
            if a > 0: polyline(ctx, [(x - 26, y + STIR / 2), (x + 26, y + STIR / 2)], 1, ORANGE, 4, alpha=a)
        a = prog(t, r0 + 0.8, 0.3) * gone(t, tl.end0 - 0.6, 0.5)
        if a > 0:
            off = ((t - r0) * 70) % 180
            for x0 in range(40 + int(off), 980, 180):
                xa, xb = max(x0, 205), min(x0 + 120, 990)
                if xb - xa >= 30:
                    arrow(ctx, air_path(1012 + 10 * (xa - WX) / 830, xa, xb, 0.5), 1, BLUE, 3, alpha=0.7 * a, head=11)
        for i in range(NB - 1):
            a = prog(t, r0 + 1.1 + 0.04 * i, 0.25) * gone(t, tl.end0 - 0.6, 0.5)
            gx = board_x(i)[1] + BRDG / 2
            if a > 0: polyline(ctx, [(gx, DT - 16), (gx, DB + 4)], 1, ORANGE, 3, alpha=a)
        pt = prog(t, r0 + 1.0, 0.5)
        if pt > 0:
            text(ctx, "EVERY GAP HAS A JOB.", 600, 580, 40, ORANGE, alpha=pt, bold=True, anchor="c")
    ctx.restore()


# ---------------------------------------------------------------- 3D model (mm): a low deck against a brick house
def model3d():
    from engine.three_d import box
    P = []
    L, D = 4800, 3700                      # deck along the house (x), out from the house (z)
    g_ = box(-1200, L + 1200, -300, 0, -1600, D + 1300, 0, "ground"); g_.base = True; P.append(g_)
    P.append(box(-600, L + 600, 0, 950, -1600, -110, 0, "concrete"))             # house slab (existing)
    P.append(box(-600, L + 600, 950, 2300, -110, 0, 0, "brick"))                # brick wall (cut)

    BZ = (500, 1850, 3200)                 # bearers (parallel to the house)
    PXS = (250, 1750, 3250, 4550)          # posts along each bearer
    for z in BZ:                                                               # 1 concrete pads
        for x in PXS:
            P.append(box(x - 200, x + 200, -250, 40, z - 200, z + 200, 1, "concrete"))
    for z in BZ:                                                               # 2 steel stirrups
        for x in PXS:
            P.append(box(x - 15, x + 15, 40, 160, z - 15, z + 15, 2, "steel"))
            P.append(box(x - 55, x + 55, 160, 175, z - 55, z + 55, 2, "steel"))
            P.append(box(x - 55, x + 55, 175, 340, z - 55, z - 47, 2, "steel"))
            P.append(box(x - 55, x + 55, 175, 340, z + 47, z + 55, 2, "steel"))
    for z in BZ:                                                               # 3 posts
        for x in PXS:
            P.append(box(x - 45, x + 45, 175, 450, z - 45, z + 45, 3, "timber"))
    for z in BZ:                                                               # 4 bearers along the house
        P.append(box(0, L, 450, 640, z - 45, z + 45, 4, "timber"))
    for x in list(range(0, L - 45, 450)) + [L - 45]:                          # 5 joists out from the house
        P.append(box(x, x + 45, 640, 830, 60, D, 5, "timber"))
    BW3, GAP3 = 130, 45                    # boards and gaps (gaps exaggerated so they read)
    z, i = 120, 0
    nb = int((D - 120) // (BW3 + GAP3))
    while i < nb:                                                              # 6-8 boards, from the wall out
        P.append(box(-30, L + 30, 830, 852, z, z + BW3, 6 + (3 * i) // nb, "timber"))
        z += BW3 + GAP3; i += 1
    cfg = {"target": (L / 2, 500, D / 2), "yaw": 32, "pitch": 26, "dist": 16000, "scale": 1.7,
           "cy_hook": 1110, "cy_result": 830, "cy_cover": 985, "cover_scale": 0.85}
    return P, cfg
