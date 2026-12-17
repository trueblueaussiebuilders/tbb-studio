"""041 Window replacement: old window out, opening made good, sill flashing, new window in, head flashing, cladding back, sealed, trimmed (reno)."""
import math
from engine.blueprint import *

META = {
    "category": "reno",
    "title": "NEW WINDOW",
    "subtitle": "RENOVATION  //  TYPICAL AU METHOD",
    "dwg": "041",
    "drawing": "WINDOW REPLACEMENT",
    "section_label": "VERTICAL SECTION THROUGH THE WINDOW  (NTS)",
    "hook": ["THE SILICONE", "ISN'T WHAT KEEPS", "THE RAIN OUT."],
    "hook_sub": "HOW A NEW WINDOW GOES IN",
    "cover": ["THE SILICONE", "ISN'T WHAT KEEPS", "THE RAIN OUT."],
    "question": "Ever had a window leak at your place? Tell us below.",
    "hook_start": 1.0,                 # frame 0: the finished window; the flashings show round it
    "hook_hot": [3, 5],                # hook callout: the sill and head flashings
    "hook_tag": "FLASHINGS",
    "xray": {"after_step": 5, "upto": 5, "hot": [5], "tag": "HEAD FLASHING"},
    "focus": {1: (540, 805, 1.0), 3: (540, 805, 1.0), 5: (540, 805, 1.0)},   # whole wall in view (detail A in step 3)
    "steps": [
        ("OLD WINDOW OUT", "Architraves off, fixings cut, and the old window comes out."),
        ("OPENING CHECKED", "The frame is checked for rot. The sill trimmer is made good."),
        ("SILL FLASHING", "A flashing lines the sill, turned up at the ends and the back."),
        ("WINDOW IN", "The new window is packed level and plumb, then fixed."),
        ("HEAD FLASHING", "A flashing goes over the head, tucked up under the wrap."),
        ("CLADDING BACK", "Weatherboards are patched in, lapping over the flashings."),
        ("SEALED", "A small gap is sealed. It is the backup, not the main defence."),
        ("TRIMMED", "Architraves go on inside. Any water that gets in is sent back out."),
    ],
    "result_line": "LAPPED, NOT GLUED.",
    "result": "Every layer laps the one below, so water runs down and out. The sealant is only the backup.",
}

NARRATION = {
    "hook": "The silicone isn't what keeps the rain out of this window.",
    "steps": [
        "First, the architraves come off, the fixings are cut, and the old window comes out.",
        "The frame around the opening is checked for rot. The sill trimmer is made good.",
        "A sill flashing lines the bottom of the opening. It turns up at the ends and at the back.",
        "The new window goes in. It is packed level and plumb, then fixed to the frame.",
        "A head flashing goes over the top of the window, tucked up under the wall wrap.",
        "The weatherboards are patched back in, lapping over the flashings.",
        "The small gap is sealed. But the sealant is only the backup, not the main defence.",
        "Finally, the architraves go back on inside. Any water that gets past the cladding is sent back out.",
    ],
    "result": "Every layer laps over the one below, so water runs down and out. The sealant is only the backup.",
    "end": "Follow for more.",
}

CAPTION = """The silicone isn't what keeps the rain out 👇 How a new window goes in.

Typical: replacing a window in a timber-framed, weatherboard Australian house. The architraves come off inside, the fixings are cut and the old window comes out. The opening is checked for rot and made good (trimmers, studs and the wall wrap). A sill flashing or flashing tape lines the bottom of the opening, turned up at the ends and at the back so water that gets in has somewhere to go except into the frame. The new window is set on packers, made level, plumb and square, and fixed through the frame as the manufacturer specifies. A head flashing goes over the window, tucked up behind the wall wrap so the wrap laps over it. The cladding is patched back in, lapping the flashings, and the small gap around the window is sealed. That sealant is a second line of defence: the laps in the wrap and flashings, each layer over the one below, do the real work. Inside, the reveals and architraves go back on.
Flashing details depend on the window system, the cladding and the wind and rain exposure; follow the window and wrap manufacturers' instructions.
Typical only. Your builder's details and the manufacturer's instructions govern.

#windowreplacement #renovation #homereno #weatherboard #flashing #building #australianhomes #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS): vertical section, outside on the left
WRAP = 430                             # wall wrap line (outside face of the frame)
FX0, FX1 = 434, 700                    # frame depth (studs / trimmers)
LIN = 726                              # inside face of the plasterboard
HT0, HT1 = 540, 620                    # head trimmer
ST0, ST1 = 1050, 1090                  # sill trimmer
WH0, WH1 = 630, 668                    # new window head member
WS0, WS1 = 1000, 1040                  # new window sill member
GX0, GX1 = 548, 580                    # double glazed unit
TOPY, BOTY = 420, 1205
BOARDS_UP = [(420, 520), (508, 608)]   # weatherboards above the head flashing (top, bottom)
BOARDS_DN = [(1068, 1150), (1138, 1205)]


def fill_poly(ctx, pts, col, alpha):
    ctx.set_source_rgba(*col, alpha); ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.fill()


def box_(ctx, x0, y0, x1, y1, col, alpha=1.0, fill=0.12, w=2.5):
    if alpha <= 0: return
    fill_poly(ctx, rect_pts(x0, y0, x1, y1)[:4], mix(BG, col, fill), 0.95 * alpha)
    polyline(ctx, rect_pts(x0, y0, x1, y1), 1, col, w, alpha=alpha)


def board(ctx, y0, y1, col, a, dx=0.0):
    """A weatherboard in section: thin at the top, thick butt at the bottom, leaning out."""
    if a <= 0: return
    pts = [(WRAP - 4 + dx, y0), (WRAP - 4 + dx, y1), (WRAP - 38 + dx, y1), (WRAP - 16 + dx, y0)]
    fill_poly(ctx, pts, mix(BG, col, 0.14), 0.95 * a)
    polyline(ctx, pts + [pts[0]], 1, col, 2.5, alpha=a)


def window(ctx, col, a, dx=0.0, dy=0.0, old=False):
    """The window in section: head member, glass, sill member (the old one is chunkier timber, single glazed)."""
    if a <= 0: return
    if old:
        box_(ctx, WRAP - 24 + dx, WH0 - 6 + dy, FX1 - 28 + dx, WH1 + 6 + dy, col, a, fill=0.14)
        box_(ctx, 556 + dx, WH1 + 6 + dy, 572 + dx, WS0 - 6 + dy, col, a, fill=0.3, w=2)
        pts = [(WRAP - 54 + dx, WS0 + 6 + dy), (FX1 - 28 + dx, WS0 - 10 + dy), (FX1 - 28 + dx, WS1 + dy),
               (WRAP - 54 + dx, WS1 + 8 + dy)]
        fill_poly(ctx, pts, mix(BG, col, 0.14), 0.95 * a)
        polyline(ctx, pts + [pts[0]], 1, col, 2.5, alpha=a)
        return
    box_(ctx, WRAP - 12 + dx, WH0 + dy, FX1 - 4 + dx, WH1 + dy, col, a, fill=0.16)
    fill_poly(ctx, rect_pts(GX0 + dx, WH1 + dy, GX1 + dx, WS0 + dy)[:4], mix(BG, BLUE, 0.3), 0.7 * a)
    for x in (GX0, GX0 + 8, GX1 - 8, GX1):
        polyline(ctx, [(x + dx, WH1 + dy), (x + dx, WS0 + dy)], 1, col, 2 if x in (GX0, GX1) else 1.2, alpha=a)
    pts = [(WRAP - 32 + dx, WS1 + dy), (WRAP - 12 + dx, WS0 + dy), (FX1 - 4 + dx, WS0 + dy), (FX1 - 4 + dx, WS1 + dy)]
    fill_poly(ctx, pts, mix(BG, col, 0.16), 0.95 * a)
    polyline(ctx, pts + [pts[0]], 1, col, 2.5, alpha=a)


def drops(ctx, t, t0, path, col, a=1.0, n=3, speed=0.9):
    """Water drops running along a path (list of points), each looping, starting at t0."""
    if t < t0 or a <= 0: return
    L = [0.0]
    for i in range(1, len(path)): L.append(L[-1] + math.dist(path[i - 1], path[i]))
    for k in range(n):
        u = ((t - t0) * speed + k / n) % 1.0
        d = u * L[-1]
        for i in range(1, len(path)):
            if d <= L[i]:
                f = (d - L[i - 1]) / max(1e-6, L[i] - L[i - 1])
                x = path[i - 1][0] + (path[i][0] - path[i - 1][0]) * f
                y = path[i - 1][1] + (path[i][1] - path[i - 1][1]) * f
                break
        fade = a * min(1.0, u * 6, (1 - u) * 6)
        ctx.save(); ctx.translate(x, y)
        ctx.set_source_rgba(*col, fade); ctx.new_path()
        ctx.move_to(0, -12); ctx.curve_to(7, -2, 7, 6, 0, 7); ctx.curve_to(-7, 6, -7, -2, 0, -12); ctx.fill()
        ctx.restore()


# ---------------------------------------------------------------- detail A: the sill flashing seen from outside
def detail_a(ctx, t, tl, k):
    a = detail_open(ctx, k, (300, 416, 744, 640), src=(567, ST0, 40), title="DETAIL A")
    if not a: return
    s3 = tl.s(3)
    text(ctx, "SILL, FROM OUTSIDE", 320, 446, 22, BLUE, bold=True, spacing=1)
    polyline(ctx, [(400, 470), (400, 600), (644, 600), (644, 470)], 1, WHITE, 3)        # the opening
    kf = prog(t, s3 + 1.0, 0.8)
    polyline(ctx, [(404, 596), (640, 596)], kf, ORANGE, 7)
    ku = prog(t, s3 + 1.7, 0.4)
    for x in (406, 638):
        polyline(ctx, [(x, 596), (x, 548)], ku, ORANGE, 7)
    text(ctx, "TURNED UP", 522, 560, 22, ORANGE, alpha=ku, bold=True, anchor="c")
    text(ctx, "AT THE ENDS", 522, 586, 22, ORANGE, alpha=ku, bold=True, anchor="c")
    detail_close(ctx, a)


# ---------------------------------------------------------------- drawing
def draw_section(ctx, t, tl):
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0
    hot = prog(t, r0 + 0.3, 0.5) * gone(t, tl.end0 - 0.6, 0.5) if t >= r0 else 0.0
    k0 = prog(t, s1 - 0.3, 0.5)
    if k0 <= 0: return

    # ---- the existing wall: frame above and below the opening, plasterboard inside, wrap outside
    fc = mix(WHITE, BLUE, 0.3)
    box_(ctx, FX0, TOPY, FX1, HT0, fc, k0, fill=0.06, w=2)
    box_(ctx, FX0, ST1, FX1, BOTY, fc, k0, fill=0.06, w=2)
    for y0, y1 in ((TOPY, HT1 + 30), (ST0 - 30, BOTY)):
        box_(ctx, FX1, y0, LIN, y1, WHITE, k0, fill=0.25, w=2)                     # plasterboard
    polyline(ctx, [(WRAP, TOPY), (WRAP, HT1 - 22)], k0, mix(WHITE, BLUE, 0.5), 2, dash=[8, 6])
    polyline(ctx, [(WRAP, ST1), (WRAP, BOTY)], k0, mix(WHITE, BLUE, 0.5), 2, dash=[8, 6])
    for y0, y1 in BOARDS_DN:
        if t < s6: board(ctx, y0, y1, WHITE, k0)
    for y0, y1 in BOARDS_UP[:1]:
        board(ctx, y0, y1, WHITE, k0)

    # ---- 2 head trimmer (existing) and the sill trimmer made good
    c2 = tl.col(2, t)
    box_(ctx, FX0, HT0, FX1, HT1, WHITE, k0, fill=0.12)
    rot = 1 - prog(t, s2 + 0.8, 0.6)                                    # the old rotten sill trimmer
    if rot > 0:
        box_(ctx, FX0, ST0, FX1, ST1, mix(WHITE, ORANGE, 0.6 * prog(t, s2 + 0.1, 0.4)), k0 * rot, fill=0.1, w=2)
        for i in range(5):
            x = FX0 + 40 + 46 * i
            polyline(ctx, [(x, ST0 + 8), (x + 14, ST0 + 20), (x + 4, ST1 - 8)], k0 * rot, ORANGE, 2,
                     alpha=prog(t, s2 + 0.1, 0.4))
    kn = prog(t, s2 + 1.2, 0.6)
    if kn > 0:
        box_(ctx, FX0, ST0 - 40 * (1 - kn), FX1, ST1 - 40 * (1 - kn), c2 if t < s3 else WHITE, kn, fill=0.16)
    label(ctx, clamp((t - s2 - 0.3) / 0.7), c2, (FX1 - 30, ST0 + 20), (750, 1180), "CHECK FOR ROT",
          a=gone(t, s2 + 1.6))
    label(ctx, clamp((t - s2 - 1.8) / 0.7), c2, (FX1 - 30, ST0 + 20), (750, 1180), "SILL TRIMMER",
          a=gone(t, s3 + 0.2))
    label(ctx, clamp((t - s2 - 2.4) / 0.7), c2, (FX1 - 40, HT0 + 40), (750, 470), "HEAD TRIMMER",
          a=gone(t, s3 + 0.2))

    # ---- 3 sill flashing: lines the trimmer, turned up at the back, laps out over the cladding below
    c3 = tl.col(3, t)
    fcol3 = c3 if t < s4 else mix(mix(WHITE, BLUE, 0.2), ORANGE, max(hot, 0.0))
    kf = prog(t, s3 + 0.3, 1.0)
    polyline(ctx, [(WRAP - 34, ST0 + 40), (WRAP - 4, ST0 - 4), (FX1 - 10, ST0 - 4), (FX1 - 10, ST0 - 44)], kf, fcol3, 5)
    label(ctx, clamp((t - s3 - 1.2) / 0.7), c3, (WRAP - 26, ST0 + 30), (320, 1180), "SILL FLASHING", anchor="r",
          a=gone(t, s4 + 0.2))
    detail_a(ctx, t, tl, prog(t, s3 + 0.5, 0.6) * gone(t, s4 - 0.45, 0.45))

    # ---- 1 the old window out (architraves off, then the window lifts out to the inside)
    c1 = tl.col(1, t)
    ko = k0 * (1 - prog(t, s1 + 1.4, 0.9))
    if ko > 0:
        mv = prog(t, s1 + 1.4, 0.9)
        window(ctx, c1 if t >= s1 + 0.2 else WHITE, ko, dx=200 * mv, dy=-30 * mv, old=True)
    ka = k0 * (1 - prog(t, s1 + 0.4, 0.6))
    if ka > 0:
        for y0, y1 in ((HT1 - 10, HT1 + 50), (ST0 - 50, ST0 + 10)):
            box_(ctx, LIN, y0 + 40 * (1 - ka), LIN + 22, y1 + 40 * (1 - ka), WHITE, ka, fill=0.2, w=2)
    label(ctx, clamp((t - s1 - 0.3) / 0.7), c1, (LIN + 12, ST0 - 20), (750, 1180), "TRIMS OFF",
          a=gone(t, s1 + 1.6))
    label(ctx, clamp((t - s1 - 1.2) / 0.7), c1, (564, 820), (750, 760), "OLD WINDOW OUT", a=gone(t, s2 + 0.1))

    # ---- 4 the new window, packed and fixed
    c4 = tl.col(4, t)
    kw = prog(t, s4 + 0.2, 0.9)
    if kw > 0:
        window(ctx, c4 if t < s5 else WHITE, kw, dx=180 * (1 - kw))
    kpk = prog(t, s4 + 1.2, 0.4)
    if kpk > 0:
        for x in (480, 620):
            fill_poly(ctx, [(x, WS1 + 1), (x + 36, WS1 + 1), (x + 36, ST0 - 6)], mix(BG, ORANGE, 0.6), kpk)
            polyline(ctx, [(x, WS1 + 1), (x + 36, WS1 + 1), (x + 36, ST0 - 6), (x, WS1 + 1)], 1,
                     c4 if t < s5 else WHITE, 2, alpha=kpk)
    kfx = prog(t, s4 + 1.8, 0.4)
    if kfx > 0:
        for y in (WH0 + 20, WS0 + 20):
            polyline(ctx, [(FX1 - 30, y), (FX1 + 6, y)], kfx, c4 if t < s5 else WHITE, 4)
    label(ctx, clamp((t - s4 - 0.9) / 0.7), c4, (564, 830), (750, 760), "NEW WINDOW", a=gone(t, s5 + 0.2))
    label(ctx, clamp((t - s4 - 1.5) / 0.7), c4, (640, WS1 + 6), (750, 1180), "PACKERS", a=gone(t, s5 + 0.2))
    label(ctx, clamp((t - s4 - 2.1) / 0.7), c4, (FX1 - 10, WH0 + 20), (750, 470), "FIXED", a=gone(t, s5 + 0.2))

    # ---- 5 head flashing: up behind the wrap, over the head, out past the face with a drip
    c5 = tl.col(5, t)
    hc = c5 if t < s6 else mix(mix(WHITE, BLUE, 0.2), ORANGE, hot)
    kh = prog(t, s5 + 0.3, 1.0)
    polyline(ctx, [(WRAP + 2, HT1 - 70), (WRAP + 2, WH0 - 4), (WRAP - 46, WH0 - 4), (WRAP - 46, WH0 + 16)], kh, hc, 5)
    kwr = prog(t, s5 + 1.2, 0.5)                                        # the wrap laps down over it
    polyline(ctx, [(WRAP - 3, HT1 - 22), (WRAP - 3, HT1 - 4)], kwr, mix(WHITE, BLUE, 0.5), 3)
    drops(ctx, t, s5 + 1.4, [(WRAP - 6, 470), (WRAP - 6, WH0 - 8), (WRAP - 48, WH0 - 8), (WRAP - 48, WH0 + 40),
                             (WRAP - 48, 760)], BLUE, a=prog(t, s5 + 1.4, 0.3) * gone(t, s6 + 0.1))
    label(ctx, clamp((t - s5 - 1.0) / 0.7), c5, (WRAP - 30, WH0 - 4), (320, 760), "HEAD FLASHING", anchor="r",
          a=gone(t, s6 + 0.2))
    label(ctx, clamp((t - s5 - 1.8) / 0.7), c5, (WRAP, HT1 - 40), (320, 470), "UNDER WRAP", anchor="r",
          a=gone(t, s6 + 0.2))

    # ---- 6 weatherboards back: one over the head flashing, new boards under the sill flashing's lap
    c6 = tl.col(6, t)
    bc = c6 if t < s7 else WHITE
    kb1 = prog(t, s6 + 0.2, 0.6)
    board(ctx, *BOARDS_UP[1], bc, kb1, dx=-60 * (1 - kb1))
    for i, (y0, y1) in enumerate(BOARDS_DN):
        kb = prog(t, s6 + 0.6 + 0.3 * i, 0.6)
        board(ctx, y0, y1, bc if t >= s6 else WHITE, kb, dx=-60 * (1 - kb))
    label(ctx, clamp((t - s6 - 1.2) / 0.7), c6, (WRAP - 26, 580), (320, 470), "WEATHERBOARD", anchor="r",
          a=gone(t, s7 + 0.2))
    label(ctx, clamp((t - s6 - 1.9) / 0.7), c6, (WRAP - 30, 1110), (320, 1180), "LAPS FLASHING", anchor="r",
          a=gone(t, s7 + 0.2))

    # ---- 7 sealant bead at the sill and head joints (the backup)
    c7 = tl.col(7, t)
    for i, (x, y) in enumerate(((WRAP - 40, WS1 + 6), (WRAP - 40, WH1 - 6))):
        ks = prog(t, s7 + 0.3 + 0.4 * i, 0.4)
        if ks > 0:
            dot(ctx, x, y, 7 * ks, c7 if t < s8 else mix(WHITE, BLUE, 0.4), 1)
    label(ctx, clamp((t - s7 - 0.8) / 0.7), c7, (WRAP - 44, WS1 + 6), (320, 940), "SEALANT", anchor="r",
          a=gone(t, s8 + 0.2))
    kst = prog(t, s7 + 1.6, 0.4)
    if kst > 0 and t < s8 + 0.4:
        stamp(ctx, "BACKUP ONLY", 790, 840, kst, ORANGE, fade=prog(t, s8, 0.4))

    # ---- 8 architraves inside, water sent out over the sill flashing
    c8 = tl.col(8, t)
    for i, (y0, y1) in enumerate(((HT1 - 10, HT1 + 50), (ST0 - 50, ST0 + 10))):
        ka8 = prog(t, s8 + 0.2 + 0.3 * i, 0.5)
        if ka8 > 0:
            box_(ctx, LIN, y0, LIN + 22, y1, c8 if t < r0 else WHITE, ka8, fill=0.2, w=2)
    path = [(FX1 - 40, WS1 + 2), (WRAP - 2, ST0 - 8), (WRAP - 34, ST0 + 40), (WRAP - 40, 1200)]
    drops(ctx, t, s8 + 0.9, path, BLUE, a=prog(t, s8 + 0.9, 0.3), speed=0.7)
    label(ctx, clamp((t - s8 - 0.5) / 0.7), c8, (LIN + 22, HT1 + 30), (760, 760), "ARCHITRAVE", a=gone(t, r0 + 0.1))
    label(ctx, clamp((t - s8 - 1.6) / 0.7), c8, (WRAP - 30, ST0 + 30), (320, 1180), "OUT, NOT IN", anchor="r",
          a=gone(t, r0 + 0.1))

    # ---- result
    if t >= r0:
        pt = prog(t, r0 + 0.6, 0.5)
        if pt > 0:
            ctx.set_source_rgba(*BG, 0.9 * pt); ctx.rectangle(330, 420, 420, 54); ctx.fill()
            text(ctx, "LAPPED, NOT GLUED.", 540, 460, 38, ORANGE, alpha=pt, bold=True, anchor="c")


# ---------------------------------------------------------------- 3D model (mm): a wall with the new window, from outside
def model3d():
    from engine.three_d import box
    P = []
    X1, H = 3000, 2700
    O0, O1 = 900, 2100                       # opening sides
    SY0, HY0 = 900, 2100                     # sill trimmer top, head trimmer underside
    g_ = box(-500, X1 + 500, -200, 0, -1400, 1200, 0, "ground"); g_.base = True; P.append(g_)
    # 1 existing wall frame: plates, studs (window studs either side), lining inside
    P.append(box(0, X1, 0, 45, -90, 0, 1, "timber"))
    P.append(box(0, X1, H - 45, H, -90, 0, 1, "timber"))
    for x in (0, 450, O0 - 90, O1, O1 + 450, X1 - 45):
        x = min(x, X1 - 45)
        P.append(box(x, x + 45 if x not in (O0 - 90, O1) else x + 90, 45, H - 45, -90, 0, 1, "timber"))
    P.append(box(O0, O1, HY0, HY0 + 240, -90, 0, 1, "timber"))         # head trimmer (lintel)
    for x in (O0 + 300, O0 + 600, O0 + 900):
        P.append(box(x, x + 45, 45, SY0 - 45, -90, 0, 1, "timber"))      # jack studs under the sill
    P.append(box(0, X1, 0, H, -103, -90, 1, "board"))                   # plasterboard inside
    # 2 sill trimmer made good
    P.append(box(O0, O1, SY0 - 45, SY0, -90, 0, 2, "timber"))
    # 2 wall wrap made good round the opening; 3 sill flashing with upturned ends
    for (x0, x1, y0, y1) in ((0, O0, 0, H), (O1, X1, 0, H), (O0, O1, HY0 + 240, H), (O0, O1, 0, SY0 - 45)):
        P.append(box(x0, x1, y0, y1, 0, 4, 2, "membrane"))
    P.append(box(O0 - 40, O1 + 40, SY0, SY0 + 6, -90, 30, 3, "membrane"))
    P.append(box(O0 - 40, O1 + 40, SY0 - 140, SY0 + 6, 30, 36, 3, "membrane"))     # laps down over the board below
    for x in (O0 - 40, O1 + 34):
        P.append(box(x, x + 6, SY0, SY0 + 120, -90, 30, 3, "membrane"))
    # 4 the new window: frame members + glass
    P.append(box(O0 + 10, O1 - 10, SY0 + 20, SY0 + 70, -60, 40, 4, "steel"))
    P.append(box(O0 + 10, O1 - 10, HY0 - 50, HY0 - 10, -60, 40, 4, "steel"))
    for x in (O0 + 10, (O0 + O1) / 2 - 20, O1 - 50):
        P.append(box(x, x + 40, SY0 + 70, HY0 - 50, -60, 40, 4, "steel"))
    P.append(box(O0 + 50, (O0 + O1) / 2 - 20, SY0 + 70, HY0 - 50, -20, -10, 4, "glass"))
    P.append(box((O0 + O1) / 2 + 20, O1 - 50, SY0 + 70, HY0 - 50, -20, -10, 4, "glass"))
    # 5 head flashing over the window, out past the cladding face with a drip
    P.append(box(O0 - 60, O1 + 60, HY0 - 4, HY0 + 2, -10, 70, 5, "steel"))
    P.append(box(O0 - 60, O1 + 60, HY0 - 40, HY0 + 2, 64, 70, 5, "steel"))
    # 6 weatherboards (each lapping the one below), skipping the window
    y = 0
    while y < H:
        for (x0, x1) in ((0, O0 - 40), (O1 + 40, X1)) if y + 180 > SY0 - 140 and y < HY0 + 20 else ((0, X1),):
            P.append(box(x0, x1, y, y + 180, 8, 32, 6, "timber"))
        y += 160
    # 7 sealant beads + 8 architraves inside (shown on the inside face, beyond the lining)
    P.append(box(O0 - 40, O1 + 40, SY0 + 40, SY0 + 60, 32, 44, 7, "membrane"))
    for (x0, x1, y0, y1) in ((O0 - 70, O0, SY0 - 70, HY0 + 70), (O1, O1 + 70, SY0 - 70, HY0 + 70),
                             (O0 - 70, O1 + 70, HY0, HY0 + 70), (O0 - 70, O1 + 70, SY0 - 70, SY0)):
        P.append(box(x0, x1, y0, y1, -122, -103, 8, "timber"))
    cfg = {"target": (1500, 1350, 0), "yaw": 20, "pitch": 12, "dist": 12000, "scale": 2.6,
           "cy_hook": 1090, "cy_result": 830, "cy_cover": 985, "cover_scale": 0.85}
    return P, cfg
