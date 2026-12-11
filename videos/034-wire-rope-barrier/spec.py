"""034 Wire rope barrier: tensioned steel ropes on light posts in a highway median (infrastructure)."""
import math
from engine.blueprint import *

META = {
    "category": "infrastructure",
    "title": "WIRE ROPE BARRIER",
    "subtitle": "INFRASTRUCTURE  //  TYPICAL AU METHOD",
    "dwg": "034",
    "drawing": "WIRE ROPE BARRIER",
    "section_label": "ELEVATION ALONG BARRIER  (NTS)",
    "hook": ["THESE THIN", "STEEL ROPES", "CATCH CARS."],
    "hook_sub": "HOW A WIRE ROPE BARRIER GOES IN",
    "cover": ["THESE THIN", "STEEL ROPES", "CATCH CARS."],
    "question": "Is there a wire rope barrier on your local highway? Tell us below.",
    "hook_start": 1.0,                 # frame 0: the finished barrier (the claim is about the ropes)
    "hook_hot": [5],                   # hook callout: the wire ropes
    "hook_tag": "WIRE ROPES",          # hook tag: names the callout parts on the model
    "xray": {"after_step": 4, "upto": 4, "hot": [4]},          # posts in their sockets; ropes still to come
    "focus": {1: (540, 805, 1.0), 8: (540, 805, 1.0)},         # the plan views span the top band
    "steps": [
        ("SET OUT", "The barrier line is set out, with clear room behind it for the ropes to move."),
        ("POST FOOTINGS", "Holes are drilled and filled with concrete. A socket is cast into each."),
        ("END ANCHORS", "A big concrete block is cast at each end. The ropes pull on these."),
        ("POSTS IN", "Light steel posts slot into the sockets. They aren't bolted down."),
        ("ROPES OUT", "Steel wire ropes are run out along the posts and held at set heights."),
        ("TENSION", "Turnbuckles pull the ropes tight. Tension is set for the temperature."),
        ("CHECK + REFLECTORS", "Each rope's tension is checked with a gauge. Reflectors go on."),
        ("IN A CRASH", "Posts fold over. The tight ropes stretch, catch the car and slow it."),
    ],
    "result_line": "THEY CATCH CARS.",            # carried onto the 3D shot in the result panel
    "result": "No solid wall. Tight ropes bend and catch the car. Bent posts lift out, new ones slot in.",
}

NARRATION = {
    "hook": "These thin steel ropes can catch a car.",
    "steps": [
        "First, the barrier line is set out. There has to be clear room behind it, for the ropes to move.",
        "Holes are drilled for the posts, and filled with concrete. A socket is cast into each one.",
        "At each end, a large concrete anchor block is cast into the ground. The ropes will pull on these.",
        "Light steel posts slot into the sockets. They are not bolted down.",
        "Steel wire ropes are run out along the posts, and held at set heights.",
        "Turnbuckles pull the ropes tight. The tension is set for the temperature on the day.",
        "Each rope's tension is checked with a gauge. Then reflectors go on the posts.",
        "When a car hits, the posts fold over. The tight ropes stretch, catch the car, and slow it down.",
    ],
    "result": "No solid wall. Just tight ropes that bend, and catch the car. Then the bent posts lift out, "
              "and new ones slot in.",
    "end": "Follow for more.",
}

CAPTION = """These thin steel ropes catch cars 👇 How a wire rope barrier goes in.

Typical: wire rope safety barriers are common in the medians and road edges of many Australian highways. They are a flexible barrier: several steel wire ropes (commonly three or four) are held at set heights on light steel posts and pulled tight between concrete anchors at each end. The barrier line is set out with enough clear room behind it for the ropes to deflect in a crash, which can be well over a metre depending on the system, post spacing and run length. Post footings are drilled and concreted, usually with a socket cast in, so posts can slot in and be lifted out. Large concrete anchor blocks at each end take the rope tension, and the ropes slope down to them at the ends. The ropes are tensioned with turnbuckles to the manufacturer's chart for the air temperature on the day, checked with a tension gauge, and rechecked during maintenance. In a crash the posts fold over, the ropes stretch and catch the vehicle, slowing it and keeping it out of oncoming traffic. Damaged posts are lifted out of their sockets and replaced, and the ropes are re-tensioned. Each proprietary system has its own approved layout, heights, spacing, tension and installation guide, and road authority requirements apply.
Typical only. Your engineer's design and the road authority's standards govern.

#wireropebarrier #roadsafety #roadconstruction #infrastructure #civilengineering #construction #australia #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS): elevation along the barrier
GND = 975                              # ground line (median surface)
XL, XR = 62, 1000                      # drawing extent (cut on the right: the run continues)
ANC = (96, 252, 1135)                  # end anchor block: x0, x1, bottom (top at ground)
ANCH = (238, GND - 12)                 # where the ropes are anchored (bracket on the block)
PX = [420, 580, 740, 900]              # posts
PT = 745                               # top of the posts
FW, FB = 30, 1125                      # footing half width / bottom
SK, SKB = 13, 1080                     # socket half width / bottom
RY = [772, 814, 856, 898]              # rope heights
TBX = [452, 480, 508, 536]             # turnbuckles (staggered)
GAUGE_X = 660
ANC_PTS = concrete_points(3401, ANC[0] + 6, GND + 6, ANC[1] - 6, ANC[2] - 6, 70)
FOOT_PTS = [concrete_points(3402 + i, x - FW + 5, GND + 6, x + FW - 5, FB - 5, 14,
                            inside=lambda px, py, x=x: abs(px - x) > SK + 4 or py > SKB + 4) for i, x in enumerate(PX)]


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


def rope_pts(i, sag=0.0, dip=0.0):
    """Rope i: up the ramp from the anchor to the first post, then along the posts to the cut.
    sag: px of droop between posts (slack, before tensioning). dip: px the crash pushes it down between PX[0]..PX[3]."""
    y = RY[i]
    pts = [ANCH, (PX[0], y)]
    xs = PX + [XR]
    for a, b in zip(xs[:-1], xs[1:]):
        for k in range(1, 9):
            u = k / 8
            x = a + (b - a) * u
            dy = sag * math.sin(math.pi * u)
            if dip and PX[0] < x < PX[3]:
                dy += dip * math.sin(math.pi * (x - PX[0]) / (PX[3] - PX[0]))
            pts.append((x, y + dy))
    return pts


def post(ctx, x, col, alpha=1.0, dy=0.0, tilt=0.0):
    """A light steel post: above ground solid, inside the socket dashed. tilt (rad) folds it over about its base."""
    if alpha <= 0: return
    if tilt:
        ctx.save(); ctx.translate(x, GND); ctx.rotate(tilt); ctx.translate(-x, -GND)
    top = PT + dy
    fill_poly(ctx, rect_pts(x - 9, top, x + 9, min(GND, top + 330))[:4], mix(BG, col, 0.18), alpha)
    polyline(ctx, [(x - 9, min(GND, top + 330)), (x - 9, top), (x + 9, top), (x + 9, min(GND, top + 330))], 1, col,
             2.5, alpha=alpha)
    for y in RY:                                                         # rope slots
        if y + dy < GND:
            polyline(ctx, [(x - 9, y + dy - 7), (x - 15, y + dy - 7), (x - 15, y + dy + 2)], 1, col, 2, alpha=alpha)
    if not tilt and top + 330 > GND:
        polyline(ctx, [(x - 6, GND), (x - 6, top + 330), (x + 6, top + 330), (x + 6, GND)], 1, col, 2,
                 alpha=0.7 * alpha, dash=[6, 5])
    if tilt: ctx.restore()


def car_plan(ctx, x, y, ang, col, alpha=1.0):
    """A car seen from above (plan): body, windscreen, wheels."""
    if alpha <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    L, W = 96, 46
    fill_poly(ctx, [(-L / 2, -W / 2), (L / 2 - 10, -W / 2), (L / 2, -W / 2 + 10), (L / 2, W / 2 - 10),
                    (L / 2 - 10, W / 2), (-L / 2, W / 2)], BG, alpha)
    polyline(ctx, [(-L / 2, -W / 2), (L / 2 - 10, -W / 2), (L / 2, -W / 2 + 10), (L / 2, W / 2 - 10),
                   (L / 2 - 10, W / 2), (-L / 2, W / 2), (-L / 2, -W / 2)], 1, col, 2.5, alpha=alpha)
    polyline(ctx, [(16, -W / 2 + 6), (24, 0), (16, W / 2 - 6)], 1, col, 2, alpha=alpha)
    polyline(ctx, [(-26, -W / 2 + 6), (-30, 0), (-26, W / 2 - 6)], 1, col, 2, alpha=alpha)
    ctx.restore()


# ---------------------------------------------------------------- plan view (top band): set-out, then the crash
PB = (90, 420, 1000, 700)              # the box
P_BAR = 566                            # barrier line in plan
P_ZONE = 626                           # edge of the clear room behind it
P_X0, P_X1 = 120, 990                  # barrier run in the box
P_POSTS = list(range(150, 990, 70))


def plan_road(ctx):
    """Two carriageways with the grassed median between them."""
    for y0, y1, d in ((458, 528, 1), (656, 700, -1)):
        fill_poly(ctx, rect_pts(PB[0], y0, PB[2], y1)[:4], mix(BG, WHITE, 0.07), 1)
        polyline(ctx, [(PB[0], y1 if d > 0 else y0), (PB[2], y1 if d > 0 else y0)], 1, WHITE, 2.5)
        for x in range(PB[0] + 30, PB[2], 90):
            yc = (y0 + y1) / 2 if d > 0 else y1 - 4
            if d > 0: polyline(ctx, [(x, yc), (x + 44, yc)], 1, WHITE, 2, alpha=0.6)
        ax = 150 if d > 0 else 860
        arrow(ctx, [(ax, (y0 + y1) / 2 + (0 if d > 0 else 2)), (ax + 70 * d, (y0 + y1) / 2 + (0 if d > 0 else 2))],
              1, WHITE, 2, alpha=0.6, head=10)
    for x in range(PB[0] + 14, PB[2], 26):                             # grass ticks in the median
        for y in (548, 596, 644):
            polyline(ctx, [(x + (y % 7), y), (x + (y % 7) + 6, y - 8)], 1, WHITE, 1.2, alpha=0.22)


def plan_barrier(ctx, col, p=1.0, bow=None, fallen=()):
    """Barrier in plan: the ropes (one line) on the posts. bow(x) -> px pushed out (towards the far side)."""
    pts = [(x, P_BAR + (bow(x) if bow else 0)) for x in range(P_X0, P_X1 + 1, 10)]
    polyline(ctx, pts, p, col, 4)
    for x in P_POSTS:
        if x > P_X0 + (P_X1 - P_X0) * p: break
        y = P_BAR + (bow(x) if bow else 0)
        if x in fallen:
            polyline(ctx, [(x - 4, y), (x + 14, y + 16)], 1, col, 4)
        else:
            ctx.set_source_rgba(*BG, 1); ctx.rectangle(x - 6, y - 6, 12, 12); ctx.fill()
            polyline(ctx, rect_pts(x - 6, y - 6, x + 6, y + 6), 1, col, 2.5)


def plan_setout(ctx, t, tl, k):
    a = detail_open(ctx, k, PB, src=None, title="PLAN")
    if not a: return
    s1 = tl.s(1)
    plan_road(ctx)
    kb = prog(t, s1 + 0.5, 1.0)
    for n, x in enumerate(P_POSTS):                                    # pegs along the line
        kp = prog(t, s1 + 0.5 + 0.07 * n, 0.2)
        if kp > 0:
            fill_poly(ctx, [(x, P_BAR - 4), (x - 7, P_BAR - 16), (x + 7, P_BAR - 16)], ORANGE, kp)
    polyline(ctx, [(P_X0, P_BAR), (P_X1, P_BAR)], kb, ORANGE, 3, dash=[12, 8])
    kz = prog(t, s1 + 1.6, 0.6)
    if kz > 0:
        ctx.set_source_rgba(*ORANGE, 0.12 * kz); ctx.rectangle(P_X0, P_BAR + 4, P_X1 - P_X0, P_ZONE - P_BAR - 4)
        ctx.fill()
        polyline(ctx, [(P_X0, P_ZONE), (P_X1, P_ZONE)], 1, ORANGE, 2, alpha=kz, dash=[6, 6])
        text(ctx, "CLEAR ROOM FOR THE ROPES", 545, 604, 22, ORANGE, alpha=kz, bold=True, anchor="c")
    kt = prog(t, s1 + 1.0, 0.4)
    if kt > 0:
        ctx.set_source_rgba(*BG, 0.9 * kt); ctx.rectangle(118, 532, 228, 24); ctx.fill()
        text(ctx, "BARRIER LINE", 124, 551, 22, ORANGE, alpha=kt, bold=True)
    detail_close(ctx, a)


def plan_crash(ctx, t, tl, k):
    a = detail_open(ctx, k, PB, src=None, title="PLAN: IN A CRASH")
    if not a: return
    s8 = tl.s(8)
    plan_road(ctx)
    u1 = prog(t, s8 + 0.6, 1.0)                                        # car runs in from the far lane ...
    u2 = prog(t, s8 + 1.6, 1.4)                                        # ... then pushes the ropes out and stops
    hit_x = 470
    cx = 190 + (hit_x - 190) * u1 + 150 * u2
    cy = 480 + (P_BAR - 26 - 480) * u1 + 50 * u2
    ang = 0.42 * u1 * (1 - u2) + 0.08 * u2
    dmax = 50 * u2
    c0 = cx + 10

    def bow(x):
        d = abs(x - c0)
        return dmax * max(0.0, 1 - (d / 260) ** 2)
    fallen = [x for x in P_POSTS if abs(x - c0) < 150 and u2 > 0.25 + abs(x - c0) / 400]
    col = ORANGE if u2 > 0 else WHITE
    if u2 > 0:
        ctx.set_source_rgba(*ORANGE, 0.10); ctx.rectangle(P_X0, P_BAR + 4, P_X1 - P_X0, P_ZONE - P_BAR - 4); ctx.fill()
        polyline(ctx, [(P_X0, P_ZONE), (P_X1, P_ZONE)], 1, ORANGE, 2, alpha=0.6, dash=[6, 6])
    plan_barrier(ctx, col, 1.0, bow, fallen)
    if u1 > 0:
        for m in range(1, 4):                                          # motion trail
            if u2 < 1:
                polyline(ctx, [(cx - 60 - 26 * m, cy - 14 * m * (1 - u2)), (cx - 40 - 26 * m, cy - 14 * m * (1 - u2) + 6)],
                         1, WHITE, 2, alpha=0.35 * (1 - u2))
        car_plan(ctx, cx, cy, ang, WHITE)
    kf = prog(t, s8 + 1.6, 0.15) * gone(t, s8 + 2.0, 0.4)
    if kf > 0:                                                         # impact flash
        for j in range(8):
            th = j * math.pi / 4
            polyline(ctx, [(hit_x + 40 + 18 * math.cos(th), P_BAR + 18 * math.sin(th)),
                           (hit_x + 40 + 38 * math.cos(th), P_BAR + 38 * math.sin(th))], 1, ORANGE, 3, alpha=kf)
    kt = prog(t, s8 + 2.6, 0.4)
    if kt > 0:
        ctx.set_source_rgba(*BG, 0.9 * kt); ctx.rectangle(756, 462, 230, 62); ctx.fill()
        text(ctx, "ROPES STRETCH", 871, 486, 22, ORANGE, alpha=kt, bold=True, anchor="c")
        text(ctx, "CAR HELD", 871, 514, 22, ORANGE, alpha=kt, bold=True, anchor="c")
    detail_close(ctx, a)


# ---------------------------------------------------------------- drawing
def draw_section(ctx, t, tl):
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0
    hot = prog(t, r0 + 0.3, 0.5) * gone(t, tl.end0 - 0.6, 0.5) if t >= r0 else 0.0

    # ---- existing ground: the median, earth below
    k0 = prog(t, s1 - 0.4, 0.6)
    if k0 > 0:
        earth_hatch(ctx, XL, GND + 2, XR, 1205, WHITE, alpha=0.16 * k0)
        polyline(ctx, [(XL, GND), (XR, GND)], 1, WHITE, 3, alpha=k0)
        for x in range(XL + 10, XR, 34):                               # grass
            polyline(ctx, [(x, GND), (x + 5, GND - 9)], 1, WHITE, 1.5, alpha=0.4 * k0)
        polyline(ctx, zigzag_v(XR, PT - 20, 1190), 1, WHITE, 2, alpha=0.5 * k0)

    # ---- 1 set out: pegs and a string line along the barrier
    c1 = tl.col(1, t)
    for n, x in enumerate([ANCH[0]] + PX):
        kp = prog(t, s1 + 0.4 + 0.15 * n, 0.3) * gone(t, s2 + 0.6, 0.4)
        if kp > 0:
            polyline(ctx, [(x, GND + 6), (x, GND - 40)], 1, c1, 3, alpha=kp)
            fill_poly(ctx, [(x, GND - 40), (x + 22, GND - 34), (x, GND - 28)], ORANGE, kp)
    ks = prog(t, s1 + 1.2, 1.0) * gone(t, s2 + 0.6, 0.4)
    if ks > 0:
        polyline(ctx, [(ANCH[0], GND - 30), (XR - 10, GND - 30)], ks, c1, 2, dash=[10, 6])
    label(ctx, clamp((t - s1 - 1.0) / 0.7), c1, (PX[1], GND - 36), (640, 860), "SET-OUT PEGS", a=gone(t, s2 + 0.2))
    label(ctx, clamp((t - s1 - 1.6) / 0.7), c1, (300, GND + 4), (330, 1150), "MEDIAN", a=gone(t, s2 + 0.2))
    plan_setout(ctx, t, tl, prog(t, s1 + 0.2, 0.6) * gone(t, s2 - 0.45, 0.45))

    # ---- 2 post footings: augered, concreted, socket cast in
    c2 = tl.col(2, t)
    for i, x in enumerate(PX):
        ta = s2 + 0.2 + 0.3 * i
        kh = prog(t, ta, 0.5)
        if kh <= 0: continue
        yb = GND + (FB - GND) * kh
        fill_poly(ctx, rect_pts(x - FW, GND, x + FW, yb)[:4], BG, 1)
        kc = prog(t, s2 + 1.6 + 0.15 * i, 0.5)
        cf = c2 if t < r0 else WHITE
        polyline(ctx, [(x - FW, GND), (x - FW, yb), (x + FW, yb), (x + FW, GND)], 1, cf if kc > 0 else c2, 2.5)
        if kc > 0:
            draw_concrete(ctx, FOOT_PTS[i], cf, 0.7 * kc)
        ksk = prog(t, s2 + 2.2 + 0.15 * i, 0.4)
        if ksk > 0:
            fill_poly(ctx, rect_pts(x - SK, GND - 6, x + SK, SKB)[:4], BG, ksk)
            polyline(ctx, rect_pts(x - SK, GND - 6, x + SK, SKB), 1, cf, 2.5, alpha=ksk)
        if kh < 1 or t < ta + 0.9:                                     # auger drilling down, then lifting out
            lift = prog(t, ta + 0.55, 0.35)
            ya = yb - 220 * lift
            ka = gone(t, ta + 0.8, 0.2)
            if ka > 0:
                polyline(ctx, [(x, ya - 260), (x, ya)], 1, ORANGE, 4, alpha=ka)
                flights = [(x + (FW - 6) * (1 if j % 2 else -1), ya - 12 - 22 * j) for j in range(10)]
                polyline(ctx, flights, 1, ORANGE, 2.5, alpha=ka)
    label(ctx, clamp((t - s2 - 1.9) / 0.7), c2, (PX[0] + FW, 1090), (480, 1175), "CONCRETE FOOTING",
          a=gone(t, s3 + 0.2))
    label(ctx, clamp((t - s2 - 2.5) / 0.7), c2, (PX[2] + SK, 1040), (800, 1175), "SOCKET", a=gone(t, s3 + 0.2))

    # ---- 3 end anchor block
    c3 = tl.col(3, t)
    cc3 = c3 if t < r0 else WHITE
    x0, x1, yb = ANC
    kx = prog(t, s3 + 0.2, 0.5)
    if kx > 0:
        y = GND + (yb - GND) * kx
        fill_poly(ctx, rect_pts(x0, GND, x1, y)[:4], BG, 1)
        polyline(ctx, [(x0, GND), (x0, y), (x1, y), (x1, GND)], 1, cc3, 2.5)
    kr = prog(t, s3 + 0.7, 0.6)
    if kr > 0:                                                         # reinforcement cage
        for y in (GND + 20, yb - 20):
            polyline(ctx, [(x0 + 16, y), (x1 - 16, y)], kr, cc3, 2, alpha=0.8)
        for x in range(x0 + 30, x1 - 10, 40):
            polyline(ctx, [(x, GND + 20), (x, yb - 20)], kr, cc3, 2, alpha=0.8)
    kc = prog(t, s3 + 1.2, 0.6)
    if kc > 0:
        draw_concrete(ctx, ANC_PTS, cc3, 0.7 * kc)
    kbk = prog(t, s3 + 1.6, 0.4)
    if kbk > 0:                                                        # anchor bracket on top
        fill_poly(ctx, [(ANCH[0] - 26, GND), (ANCH[0] - 6, ANCH[1] - 4), (ANCH[0] + 6, ANCH[1] - 4),
                        (ANCH[0] + 14, GND)], mix(BG, cc3, 0.3), kbk)
        polyline(ctx, [(ANCH[0] - 26, GND), (ANCH[0] - 6, ANCH[1] - 4), (ANCH[0] + 6, ANCH[1] - 4),
                       (ANCH[0] + 14, GND)], 1, cc3, 2.5, alpha=kbk)
    kp = prog(t, s3 + 2.0, 0.6) * gone(t, s4 + 0.1, 0.4)
    if kp > 0:
        arrow(ctx, [(ANCH[0] + 20, ANCH[1] - 22), (ANCH[0] + 110, ANCH[1] - 110)], kp, ORANGE, 4, head=14)
    label(ctx, clamp((t - s3 - 1.2) / 0.7), c3, (x0 + 60, 1110), (300, 1175), "ANCHOR BLOCK", a=gone(t, s4 + 0.2))
    label(ctx, clamp((t - s3 - 2.2) / 0.7), c3, (ANCH[0] + 110, ANCH[1] - 110), (380, 820), "TAKES THE PULL",
          a=gone(t, s4 + 0.2))

    # ---- 8 (crash) state, used by the posts and ropes below
    fold = prog(t, s8 + 1.4, 0.6)                                        # posts fold, then are lifted out ...
    old = gone(t, r0 - 0.95, 0.25)
    renew = prog(t, r0 - 0.7, 0.5)                                       # ... and new ones slot in
    dip = 46 * prog(t, s8 + 1.4, 0.8) * (1 - prog(t, r0 - 0.7, 0.5))

    # ---- 4 posts slot into the sockets
    c4 = tl.col(4, t)
    for i, x in enumerate(PX):
        kp = prog(t, s4 + 0.2 + 0.35 * i, 0.45)
        if kp <= 0: continue
        col = c4 if t < r0 else WHITE
        if i in (1, 2) and t >= s8:
            if renew > 0:
                post(ctx, x, ORANGE, renew, dy=-160 * (1 - renew))
            elif old > 0:
                post(ctx, x, mix(WHITE, ORANGE, prog(t, s8 + 1.2, 0.3)), old, tilt=(1.15 if i == 1 else 1.3) * fold)
            continue
        post(ctx, x, col, kp, dy=-160 * (1 - kp))
    label(ctx, clamp((t - s4 - 0.6) / 0.7), c4, (PX[1] + 9, 790), (640, 690), "STEEL POST", a=gone(t, s5 + 0.2))
    label(ctx, clamp((t - s4 - 1.5) / 0.7), c4, (PX[2] + SK, 1030), (760, 1175), "NOT BOLTED", a=gone(t, s5 + 0.2))

    # ---- 5 ropes run out (slack), 6 tensioned with turnbuckles
    c5 = tl.col(5, t)
    tight = prog(t, s6 + 0.8, 1.2)
    sag = 12 * (1 - tight)
    for i in range(4):
        kr = prog(t, s5 + 0.2 + 0.25 * i, 1.4)
        if kr <= 0: continue
        if t >= r0:
            col = mix(WHITE, ORANGE, hot)
        elif t >= s8:
            col = mix(WHITE, ORANGE, prog(t, s8 + 1.2, 0.3) * (1 - renew))
        elif t >= s6:
            col = WHITE
        else:
            col = c5
        polyline(ctx, rope_pts(i, sag, dip), kr, col, 3.5 if hot <= 0 else 3.5 + 1.5 * hot)
    label(ctx, clamp((t - s5 - 1.0) / 0.7), c5, (820, RY[0]), (760, 690), "WIRE ROPES", a=gone(t, s6 + 0.2))
    label(ctx, clamp((t - s5 - 1.8) / 0.7), c5, (PX[3] - 15, RY[3] + 2), (660, 1175), "SET HEIGHTS",
          a=gone(t, s6 + 0.2))

    c6 = tl.col(6, t)
    for i, x in enumerate(TBX):
        kt = prog(t, s6 + 0.2 + 0.12 * i, 0.3)
        if kt <= 0: continue
        y = RY[i]
        cb = c6 if t < r0 else WHITE
        fill_poly(ctx, rect_pts(x - 15, y - 7, x + 15, y + 7)[:4], BG, kt)
        polyline(ctx, rect_pts(x - 15, y - 7, x + 15, y + 7), 1, cb, 2.5, alpha=kt)
        spin = (t - s6) * 9 * (1 - tight)                              # the body turns while tensioning
        for j in range(2):
            xx = x + 9 * math.sin(spin + j * math.pi)
            polyline(ctx, [(xx, y - 6), (xx, y + 6)], 1, cb, 2, alpha=kt)
    kar = prog(t, s6 + 0.6, 0.4) * gone(t, s6 + 2.2, 0.4)
    if kar > 0:                                                        # pulled tight: arrows outwards along the ropes
        arrow(ctx, [(600, 735), (520, 735)], kar, ORANGE, 3, head=12)
        arrow(ctx, [(840, 735), (950, 735)], kar, ORANGE, 3, head=12)
    kth = prog(t, s6 + 1.4, 0.4) * gone(t, s7 + 0.1, 0.4)
    if kth > 0:                                                        # thermometer
        tx = 900
        polyline(ctx, [(tx - 8, 540), (tx - 8, 640), (tx + 8, 640), (tx + 8, 540)], 1, c6, 2.5, alpha=kth)
        ctx.new_path(); ctx.arc(tx, 540, 8, math.pi, 2 * math.pi)
        ctx.set_source_rgba(*c6, kth); ctx.set_line_width(2.5); ctx.stroke()
        dot(ctx, tx, 652, 15, ORANGE, kth)
        lv = 620 - 50 * prog(t, s6 + 1.6, 0.8)
        ctx.set_source_rgba(*ORANGE, kth); ctx.rectangle(tx - 4, lv, 8, 652 - lv); ctx.fill()
    label(ctx, clamp((t - s6 - 0.4) / 0.7), c6, (TBX[0], RY[0] - 8), (560, 690), "TURNBUCKLE", a=gone(t, s7 + 0.2))
    label(ctx, clamp((t - s6 - 1.8) / 0.7), c6, (888, 600), (850, 560), "SET FOR TEMP.", anchor="r",
          a=gone(t, s7 + 0.2))

    # ---- 7 tension gauge on a rope, reflectors on the posts
    c7 = tl.col(7, t)
    kg = prog(t, s7 + 0.2, 0.4) * gone(t, s8 + 0.1, 0.4)
    if kg > 0:
        y = RY[1]
        fill_poly(ctx, rect_pts(GAUGE_X - 34, y - 12, GAUGE_X + 34, y + 12)[:4], BG, kg)
        polyline(ctx, rect_pts(GAUGE_X - 34, y - 12, GAUGE_X + 34, y + 12), 1, c7, 2.5, alpha=kg)
        polyline(ctx, [(GAUGE_X, y - 12), (GAUGE_X, y - 26)], 1, c7, 2.5, alpha=kg)
        ctx.new_path(); ctx.arc(GAUGE_X, y - 44, 18, 0, 2 * math.pi)
        ctx.set_source_rgba(*BG, kg); ctx.fill_preserve(); ctx.set_source_rgba(*c7, kg); ctx.set_line_width(2.5)
        ctx.stroke()
        ang = -2.4 + 2.0 * prog(t, s7 + 0.6, 0.8)
        polyline(ctx, [(GAUGE_X, y - 44), (GAUGE_X + 14 * math.cos(ang), y - 44 + 14 * math.sin(ang))], 1, ORANGE, 3,
                 alpha=kg)
        kok = prog(t, s7 + 1.4, 0.3)
        if kok > 0:
            polyline(ctx, [(GAUGE_X + 26, y - 50), (GAUGE_X + 33, y - 42), (GAUGE_X + 46, y - 60)], 1, ORANGE, 3,
                     alpha=kok * kg)
    for i, x in enumerate(PX):
        kf = prog(t, s7 + 1.6 + 0.2 * i, 0.3)
        if kf <= 0: continue
        if i in (1, 2) and s8 + 1.2 < t < r0 - 0.3: continue           # they go down with the folded posts
        cr = ORANGE if t < s8 else WHITE
        fill_poly(ctx, rect_pts(x - 7, PT + 4, x + 7, PT + 22)[:4], mix(BG, ORANGE, 0.6), kf)
        polyline(ctx, rect_pts(x - 7, PT + 4, x + 7, PT + 22), 1, cr, 2, alpha=kf)
    label(ctx, clamp((t - s7 - 0.5) / 0.7), c7, (GAUGE_X - 18, RY[1] - 44), (560, 640), "TENSION GAUGE", anchor="r",
          a=gone(t, s8 + 0.1))
    label(ctx, clamp((t - s7 - 1.9) / 0.7), c7, (PX[3], PT + 10), (880, 640), "REFLECTOR", anchor="r",
          a=gone(t, s8 + 0.1))

    # ---- 8 in a crash: posts fold, ropes dip and glow; the plan view shows the car caught
    kim = prog(t, s8 + 1.3, 0.15) * gone(t, s8 + 1.9, 0.4)
    if kim > 0:
        for j in range(8):
            th = j * math.pi / 4
            polyline(ctx, [(660 + 22 * math.cos(th), 840 + 22 * math.sin(th)),
                           (660 + 48 * math.cos(th), 840 + 48 * math.sin(th))], 1, ORANGE, 3, alpha=kim)
    label(ctx, clamp((t - s8 - 2.0) / 0.7), tl.col(8, t), (PX[1] + 60, GND - 30), (300, 1150), "POSTS FOLD",
          a=gone(t, r0 - 0.9, 0.3))
    plan_crash(ctx, t, tl, prog(t, s8 + 0.2, 0.6) * gone(t, r0 - 0.45, 0.45))

    # ---- result
    if t >= r0:
        pt = prog(t, r0 + 0.6, 0.5)
        if pt > 0:
            ctx.set_source_rgba(*BG, 0.9 * pt); ctx.rectangle(300, 640, 480, 56); ctx.fill()
            text(ctx, "THEY CATCH CARS.", 540, 680, 40, ORANGE, alpha=pt, bold=True, anchor="c")


# ---------------------------------------------------------------- 3D model (mm): a run of barrier in a median
def model3d():
    from engine.three_d import box, member3d
    P = []
    L = 12400                                         # run length shown (x); anchor at x = 0
    ZM = 1900                                         # median half width
    RW = 1300                                         # carriageway strip shown either side
    g_ = box(-1000, L + 200, -200, 0, -ZM - RW, ZM + RW, 0, "ground"); g_.base = True; P.append(g_)
    # 1 the carriageways either side of the median, and a car on the near one
    P.append(box(-1000, L + 200, 0, 40, ZM, ZM + RW, 1, "concrete"))
    P.append(box(-1000, L + 200, 0, 40, -ZM - RW, -ZM, 1, "concrete"))
    cx, cz = 9300, ZM + 650
    P.append(box(cx - 2200, cx + 2200, 300, 950, cz - 780, cz + 780, 1, "glass"))
    P.append(box(cx - 1100, cx + 1000, 950, 1420, cz - 700, cz + 700, 1, "glass"))
    for dx in (-1400, 1400):
        for dz in (-700, 700):
            P.append(box(cx + dx - 330, cx + dx + 330, 40, 640, cz + dz - 110, cz + dz + 110, 1, "pipe"))
    POSTS = list(range(3500, L, 2500))
    # 2 post footings (tops just showing) with sockets
    for x in POSTS:
        P.append(box(x - 200, x + 200, -700, 30, -200, 200, 2, "concrete"))
    # 3 end anchor block (top just showing) + bracket
    P.append(box(-700, 700, -900, 50, -550, 550, 3, "concrete"))
    P.append(box(250, 600, 50, 280, -90, 90, 3, "steel"))
    # 4 posts
    PH = 1100
    for x in POSTS:
        P.append(box(x - 50, x + 50, 30, PH, -35, 35, 4, "steel"))
    # 5 the ropes (drawn 60 mm thick so they read; real ropes are much thinner): up the ramp, then along the posts
    RYS = (560, 720, 880, 1040)
    for k, y in enumerate(RYS):
        z = 60 if k % 2 else -60                      # alternate sides of the posts
        P.append(member3d((520, 220, 0), (POSTS[0], y, z), 60, 60, 5, "steel"))
        P.append(member3d((POSTS[0], y, z), (L, y, z), 60, 60, 5, "steel"))
    # 6 turnbuckles + reflectors
    for k, y in enumerate(RYS):
        z = 60 if k % 2 else -60
        x = POSTS[0] + 700 + 300 * k
        P.append(member3d((x - 230, y, z), (x + 230, y, z), 120, 120, 6, "steel"))
    for x in POSTS:
        P.append(box(x - 60, x + 60, PH - 200, PH - 60, -45, 45, 6, "membrane"))
    cfg = {"target": (5600, 500, 0), "yaw": 65, "pitch": 26, "dist": 17000, "scale": 1.15,
           "cy_hook": 1110, "cy_result": 830, "cy_cover": 985, "cover_scale": 0.85}
    return P, cfg
