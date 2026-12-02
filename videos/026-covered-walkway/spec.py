"""026 Covered walkway: a steel-framed school covered walkway with a light metal roof (commercial)."""
import math
from engine.blueprint import *

META = {
    "category": "commercial",
    "title": "COVERED WALKWAY",
    "subtitle": "COMMERCIAL  //  TYPICAL AU METHOD",
    "dwg": "026",
    "drawing": "COVERED WALKWAY",
    "section_label": "SECTION ACROSS WALKWAY  (NTS)",
    "hook": ["THIS ROOF", "WANTS TO", "FLY AWAY."],
    "hook_sub": "HOW A COVERED WALKWAY IS BUILT",
    "cover": ["THIS ROOF", "WANTS TO", "FLY AWAY."],
    "question": "Did your school have covered walkways like this? Tell us below.",
    "hook_start": 0.85,                # frame 0: frame and roof sheets already on (the roof is the claim)
    "hook_hot": [6],                   # hook callout: the roof sheets
    "hook_tag": "LIGHT METAL ROOF",   # hook tag: names the callout parts on the model
    "xray": {"after_step": 4, "upto": 4, "hot": [4]},   # frame up to the rafters; purlins, roof and gutter to come
    "steps": [
        ("PIER FOOTINGS", "Holes are bored and filled with concrete. Bolts are cast into the top."),
        ("STEEL POSTS", "Steel posts are stood on the bolts, plumbed and nutted down."),
        ("BEAMS", "Steel beams run along the post tops, bolted to plates on each post."),
        ("RAFTERS", "Rafters go across the beams, sloping to one side so rain runs off."),
        ("PURLINS", "Purlins run along the rafters. These carry the roof sheets."),
        ("ROOF SHEETS", "Metal roof sheets are screwed to every purlin. Wind pulls hardest at the edges."),
        ("GUTTER + DOWNPIPE", "A gutter goes on the low side. The downpipe often runs down a post."),
        ("CONCRETE PATH", "The concrete path is poured underneath, and the walkway is ready."),
    ],
    "result": "Wind pulls up on a light roof. Screws, bolts and footings hold it down.",
}

NARRATION = {
    "hook": "In a strong wind, this roof wants to fly away.",
    "steps": [
        "First, holes are bored for the footings and filled with concrete. Steel bolts are cast into the top.",
        "Steel posts are stood on the bolts. They're plumbed, levelled and nutted down.",
        "Steel beams run along the tops of the posts. They're bolted to plates on each post.",
        "Rafters go across the beams. They slope to one side, so the rain runs off.",
        "Purlins run along the rafters. These are what carry the roof sheets.",
        "Metal roof sheets are screwed down to every purlin. The wind pulls hardest at the edges.",
        "A gutter goes on the low side. The downpipe often runs down one of the posts.",
        "Finally, the concrete path is poured underneath, and the walkway is ready.",
    ],
    "result": "A light roof like this gets pulled up by the wind. The screws, the bolts and the footings are what hold it down.",
    "end": "Follow for more.",
}

CAPTION = """This roof wants to fly away 👇 How a school covered walkway is built.

Typical: covered walkways at Australian schools and other public buildings are usually light steel frames with a metal roof. Footings come first, often bored concrete piers or pad footings, with hold-down bolts cast into the top. Steel posts (commonly square hollow sections with welded base plates) are stood on the bolts, plumbed, nutted down and grouted under the base plate. Steel beams run along the post tops, rafters span across them with a fall to one side (or to the middle), and purlins run along the rafters to carry the roof sheets. The sheets are screwed to every purlin, with the fixing pattern set by the sheet maker's and engineer's details for the site's wind. A gutter goes on the low side and the downpipe is often run down a post or inside it. The concrete path is poured underneath.
On a light roof like this, wind suction pulling the roof up is often the load that governs the design, not the weight of the roof. That's why the screws, the connections, the hold-down bolts and the footing size all matter.
Sizes, spans, wind region, fixings and footing details depend on the site and the engineer's design.
Typical only. Your engineer's design governs.

#coveredwalkway #steelstructure #commercialconstruction #construction #builder #australia #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS)
GL = 980                              # ground level
PX = (330, 750)                       # post centrelines (left = high side, right = low side)
PW = 30                               # post width
PIER_W, PIER_BOT = 90, 1170           # pier footing width, underside
R0, SL = 600, 60 / 420                # rafter underside at the left post, fall per px (to the right)
RD, BD = 28, 46                       # rafter depth, beam depth
RX = (170, 932)                       # rafter ends
PURL = [192, 330, 470, 610, 750, 902]  # purlin x
PD = 22                               # purlin depth
SX = (162, 944)                       # roof sheet ends
PATH = (200, 880, GL - 16, GL + 12)   # concrete path x0, x1, top, underside


def yu(x):
    """Rafter underside (top of the beams) at x."""
    return R0 + (x - PX[0]) * SL


def ys(x):
    """Roof sheet line (top of the purlins) at x."""
    return yu(x) - RD - PD


def post_top(i): return yu(PX[i]) + BD


PIER_CONC = [concrete_points(261 + i, PX[i] - PIER_W / 2, GL, PX[i] + PIER_W / 2, PIER_BOT, 46) for i in range(2)]
PATH_CONC = concrete_points(263, PATH[0], PATH[2], PATH[1], PATH[3], 70,
                            inside=lambda x, y: all(abs(x - p) > PW / 2 + 6 for p in PX))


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


def sheet_pts(k=1.0):
    """Corrugated roof sheet profile along the purlin tops, drawn on from the high side."""
    x1 = SX[0] + (SX[1] - SX[0]) * k
    pts, x = [], SX[0]
    while x <= x1:
        pts.append((x, ys(x) - 4 - 4 * math.sin((x - SX[0]) / 10 * math.pi)))
        x += 4
    return pts


def draw_section(ctx, t, tl):
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0

    # ---- ground (always there once the drawing starts)
    kg = prog(t, s1 - 0.2, 0.6)
    if kg > 0:
        earth_hatch(ctx, 70, GL, 1010, 1190, BLUE, 0.3, reveal=kg)
        polyline(ctx, [(70, GL), (1010, GL)], kg, WHITE, 2, alpha=0.8)

    # ---- 1 pier holes are bored, concrete fills them from the bottom, bolts are cast into the top
    c1 = tl.col(1, t)
    for i, x in enumerate(PX):
        kh = prog(t, s1 + 0.1 + 0.2 * i, 0.5)
        if kh <= 0: continue
        x0, x1 = x - PIER_W / 2, x + PIER_W / 2
        fill_poly(ctx, rect_pts(x0, GL, x1, PIER_BOT)[:4], BG, kh)
        kc = prog(t, s1 + 0.6 + 0.2 * i, 1.0)
        if kc > 0:
            yt = PIER_BOT - (PIER_BOT - GL) * kc
            clip_rect(ctx, x0, yt, x1, PIER_BOT); draw_concrete(ctx, PIER_CONC[i], WHITE, 0.5); ctx.restore()
        polyline(ctx, [(x0, GL), (x0, PIER_BOT), (x1, PIER_BOT), (x1, GL)], kh, c1, 3)
        kb = prog(t, s1 + 1.7 + 0.2 * i, 0.5)
        if kb > 0:
            for dx in (-18, 18):
                polyline(ctx, [(x + dx, GL + 80), (x + dx, GL - 22 * kb)], 1, ORANGE if t < s2 + 0.5 else c1, 3)
    label(ctx, clamp((t - s1 - 1.2) / 0.7), c1, (PX[0] + PIER_W / 2, 1100), (440, 1100), "PIER FOOTING",
          a=gone(t, s2 + 0.3))
    label(ctx, clamp((t - s1 - 2.1) / 0.7), c1, (PX[1] - 18, GL - 16), (690, 880), "CAST-IN BOLTS", anchor="r",
          a=gone(t, s3 + 0.2))

    # ---- 8 (drawn under the posts) concrete path poured between and around the posts
    c8 = tl.col(8, t)
    kp = prog(t, s8 + 0.2, 1.2)
    if kp > 0:
        x0, x1, y0, y1 = PATH
        xe = x0 + (x1 - x0) * kp
        fill_poly(ctx, rect_pts(x0, y0, xe, y1)[:4], BG, 1)
        clip_rect(ctx, x0, y0, xe, y1); draw_concrete(ctx, PATH_CONC, WHITE, 0.45); ctx.restore()
        polyline(ctx, [(x0, y1), (x0, y0), (xe, y0)], 1, c8, 3)
        polyline(ctx, [(x0, y1), (xe, y1)], 1, c8, 2, alpha=0.7)
        if kp >= 1: polyline(ctx, [(x1, y0), (x1, y1)], 1, c8, 3)
    label(ctx, clamp((t - s8 - 1.3) / 0.7), c8, (560, PATH[2]), (450, 870), "CONCRETE PATH", a=gone(t, r0))

    # ---- 2 posts rise off the bolts, with base plates and nuts
    c2 = tl.col(2, t)
    for i, x in enumerate(PX):
        k = prog(t, s2 + 0.1 + 0.3 * i, 1.0)
        if k <= 0: continue
        top = GL - 8 - (GL - 8 - post_top(i)) * k
        fill_poly(ctx, rect_pts(x - PW / 2, top, x + PW / 2, GL - 8)[:4], BG, 1)
        polyline(ctx, [(x - PW / 2, GL - 8), (x - PW / 2, top), (x + PW / 2, top), (x + PW / 2, GL - 8)], 1, c2, 3)
        polyline(ctx, rect_pts(x - 34, GL - 8, x + 34, GL), 1, c2, 3)                  # base plate
        kn = prog(t, s2 + 1.4 + 0.2 * i, 0.4)
        if kn > 0:
            for dx in (-18, 18):
                fill_poly(ctx, rect_pts(x + dx - 7, GL - 8 - 10 * kn, x + dx + 7, GL - 8)[:4], c2, 0.95)
    label(ctx, clamp((t - s2 - 1.0) / 0.7), c2, (PX[0] + PW / 2, 800), (480, 780), "STEEL POST", a=gone(t, s3 + 0.2))
    label(ctx, clamp((t - s2 - 1.8) / 0.7), c2, (PX[1] + 34, GL - 4), (990, 900), "BASE PLATE", anchor="r",
          a=gone(t, s3 + 0.2))

    # ---- 3 beams (they run along the walkway, so they show cut in this section) on the post tops
    c3 = tl.col(3, t)
    for i, x in enumerate(PX):
        k = prog(t, s3 + 0.2 + 0.3 * i, 0.5)
        if k <= 0: continue
        y0, y1 = yu(x), yu(x) + BD
        fill_poly(ctx, rect_pts(x - 20, y0, x + 20, y1)[:4], BG, k)
        polyline(ctx, rect_pts(x - 20, y0, x + 20, y1), k, c3, 3)
        polyline(ctx, [(x - 20, y0 + 6), (x + 20, y1 - 6)], k, c3, 1.5, alpha=0.7)    # section cross
        polyline(ctx, [(x + 20, y0 + 6), (x - 20, y1 - 6)], k, c3, 1.5, alpha=0.7)
        for dy in (14, 32):                                                            # bolts through the cap plate
            dot(ctx, x, y0 + dy, 3.5, c3, prog(t, s3 + 1.0 + 0.2 * i, 0.3))
    label(ctx, clamp((t - s3 - 1.0) / 0.7), c3, (PX[0] - 20, yu(PX[0]) + 23), (90, 720), "STEEL BEAM",
          a=gone(t, s4 + 0.3))

    # ---- 4 rafter across the beams, falling to the low side
    c4 = tl.col(4, t)
    k = prog(t, s4 + 0.2, 1.0)
    if k > 0:
        xe = RX[0] + (RX[1] - RX[0]) * k
        pts = [(RX[0], yu(RX[0]) - RD), (xe, yu(xe) - RD), (xe, yu(xe)), (RX[0], yu(RX[0]))]
        fill_poly(ctx, pts, BG, 1)
        polyline(ctx, pts + [pts[0]], 1, c4, 3)
    kf = prog(t, s4 + 1.6, 0.6) * gone(t, s5 + 0.2)
    if kf > 0:                                                                         # "fall" arrow along the top
        arrow(ctx, 600, yu(600) - RD - 26, 840, yu(840) - RD - 26, ORANGE, kf, a=kf, head=12, width=3)
    label(ctx, clamp((t - s4 - 1.0) / 0.7), c4, (560, yu(560) - RD), (560, 470), "RAFTER", a=gone(t, s5 + 0.2))

    # ---- 5 purlins (cut, they run along the walkway) on top of the rafter
    c5 = tl.col(5, t)
    for j, x in enumerate(PURL):
        k = prog(t, s5 + 0.2 + 0.15 * j, 0.4)
        if k <= 0: continue
        yb = yu(x) - RD
        top = yb - PD * k
        fill_poly(ctx, rect_pts(x - 9, top, x + 9, yb)[:4], BG, 1)
        polyline(ctx, [(x + 9, top), (x - 9, top), (x - 9, yb), (x + 9, yb)], 1, c5, 3)   # C shape
    label(ctx, clamp((t - s5 - 1.3) / 0.7), c5, (PURL[2], ys(PURL[2])), (380, 470), "PURLIN", a=gone(t, s6 + 0.2))

    # ---- 6 roof sheet drawn on from the high side, then screws drop in at every purlin
    c6 = tl.col(6, t)
    if t >= r0: c6 = mix(WHITE, ORANGE, prog(t, r0 + 0.2, 0.5))                      # the roof is the claim
    ks = prog(t, s6 + 0.2, 1.1)
    if ks > 0:
        polyline(ctx, sheet_pts(ks), 1, c6, 3.5)
    for j, x in enumerate(PURL):
        k = prog(t, s6 + 1.3 + 0.12 * j, 0.25)
        if k <= 0: continue
        y = ys(x) - 8
        polyline(ctx, [(x, y - 14), (x, y - 14 + 22 * k)], 1, ORANGE if t < s7 else c6, 3)
        polyline(ctx, [(x - 6, y - 14), (x + 6, y - 14)], 1, ORANGE if t < s7 else c6, 3)
    label(ctx, clamp((t - s6 - 1.0) / 0.7), c6, (260, ys(260) - 6), (200, 460), "ROOF SHEET", a=gone(t, s7 + 0.2))
    label(ctx, clamp((t - s6 - 1.9) / 0.7), c6, (PURL[-1], ys(PURL[-1]) - 22), (990, 470), "SCREWS", anchor="r",
          a=gone(t, s7 + 0.2))

    # ---- 7 gutter on the low side, downpipe down the post into the stormwater
    c7 = tl.col(7, t)
    kg7 = prog(t, s7 + 0.2, 0.6)
    if kg7 > 0:
        g = [(926, ys(926) + 4), (926, 690), (968, 690), (976, ys(926) - 8)]
        polyline(ctx, g, kg7, c7, 3)
    kd = prog(t, s7 + 0.8, 1.0)
    if kd > 0:
        dp = [(947, 690), (947, 715), (PX[1] + PW / 2 + 9, 745), (PX[1] + PW / 2 + 9, GL - 30),
              (PX[1] + PW / 2 + 9, GL + 30), (960, GL + 30)]
        polyline(ctx, dp[:4], kd, c7, 9, alpha=0.9)
        polyline(ctx, dp[:4], kd, BG, 4)
        polyline(ctx, dp[3:], prog(t, s7 + 1.7, 0.6), c7, 2.5, alpha=0.8, dash=[8, 6])
    label(ctx, clamp((t - s7 - 0.9) / 0.7), c7, (968, 680), (990, 560), "GUTTER", anchor="r", a=gone(t, s8 + 0.2))
    label(ctx, clamp((t - s7 - 1.6) / 0.7), c7, (PX[1] + PW / 2 + 14, 850), (990, 830), "DOWNPIPE", anchor="r",
          a=gone(t, s8 + 0.2))

    # ---- result: wind pulls the roof up (pulsing arrows), the bolts and footings pull it back down
    ka = prog(t, r0 + 0.3, 0.4)
    if ka > 0:
        for j, x in enumerate((250, 440, 630, 820)):
            ph = (t * 1.1 + j * 0.27) % 1
            y = ys(x) - 14
            arrow(ctx, x, y - 10 * ph, x, y - 58 - 10 * ph, ORANGE, 1, a=ka * (0.5 + 0.5 * math.sin(math.pi * ph)))
        for j, x in enumerate(PX):
            ph = (t * 1.1 + 0.5 + j * 0.3) % 1
            arrow(ctx, x, GL + 40 + 14 * ph, x, GL + 120 + 14 * ph, BLUE, 1, a=ka * (0.5 + 0.5 * math.sin(math.pi * ph)))
    pt = prog(t, r0 + 0.8, 0.5)
    if pt > 0:
        text(ctx, "HELD DOWN, NOT JUST UP.", 540, 445, 34, ORANGE, alpha=pt, bold=True, anchor="c")


# ---------------------------------------------------------------- 3D model (mm): four bays of walkway
def model3d():
    from engine.three_d import box, member3d
    P = []
    BAY, NB = 3000, 4                      # bay length, number of bays
    L = BAY * NB
    WZ = 3000                              # post rows at z = 0 (high side) and z = WZ (low side)
    HI, LO = 3000, 2700                    # beam tops
    OH = 500                               # roof overhang past the post rows
    fall = (HI - LO) / WZ
    yr = lambda z: HI - (z * fall)         # rafter underside along z

    g_ = box(-1800, L + 1800, -300, 0, -1800, WZ + 1800, 0, "ground"); g_.base = True; P.append(g_)
    xs = [BAY * i for i in range(NB + 1)]
    for x in xs:                                                         # 1 pier footing tops
        for z in (0, WZ):
            P.append(box(x - 250, x + 250, -60, 40, z - 250, z + 250, 1, "concrete"))
    for x in xs:                                                         # 2 posts (+ base plates)
        for z, top in ((0, HI - 200), (WZ, LO - 200)):
            P.append(box(x - 175, x + 175, 40, 60, z - 175, z + 175, 2, "steel"))
            P.append(box(x - 50, x + 50, 60, top, z - 50, z + 50, 2, "steel"))
    for z, top in ((0, HI), (WZ, LO)):                                   # 3 beams along each row
        P.append(box(-150, L + 150, top - 200, top, z - 50, z + 50, 3, "steel"))
    for x in xs:                                                         # 4 rafters across, falling to z = WZ
        P.append(member3d((x, yr(-OH) + 75, -OH), (x, yr(WZ + OH) + 75, WZ + OH), 90, 150, 4, "steel"))
    for z in (-OH + 150, 600, 1500, 2400, WZ + OH - 150):                # 5 purlins along the walkway
        y = yr(z) + 150 + 50
        P.append(member3d((-300, y, z), (L + 300, y, z), 60, 100, 5, "steel"))
    for i in range(NB):                                                  # 6 roof sheets, one run per bay
        x0, x1 = BAY * i - (300 if i == 0 else 0), BAY * (i + 1) + (300 if i == NB - 1 else 0)
        xc = (x0 + x1) / 2
        P.append(member3d((xc, yr(-OH) + 270, -OH - 60), (xc, yr(WZ + OH) + 270, WZ + OH + 60), x1 - x0, 30, 6,
                          "membrane"))
    zg = WZ + OH + 140                                                   # 7 gutter + downpipes down two posts
    P.append(box(-300, L + 300, yr(WZ + OH) + 120, yr(WZ + OH) + 280, zg - 120, zg + 100, 7, "steel"))
    for x in (xs[1], xs[3]):
        P.append(box(x + 60, x + 150, 40, yr(WZ + OH) + 130, WZ + 60, WZ + 150, 7, "pipe"))
        P.append(member3d((x + 105, yr(WZ + OH) + 200, zg), (x + 105, yr(WZ + OH) + 130, WZ + 105), 90, 90, 7, "pipe"))
    P.append(box(-600, L + 600, 0, 100, -400, WZ + 400, 8, "concrete"))   # 8 concrete path
    cfg = {"target": (L / 2, 1500, WZ / 2), "yaw": 28, "pitch": 16, "dist": 40000, "scale": 2.4,
           "cy_hook": 1112, "cy_result": 830, "cy_cover": 985, "cover_scale": 0.85}
    return P, cfg
