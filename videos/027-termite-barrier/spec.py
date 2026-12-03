"""027 Termite management: how a slab-on-ground brick veneer house keeps termites out (residential)."""
import math
from engine.blueprint import *

META = {
    "category": "residential",
    "title": "TERMITE MANAGEMENT",
    "subtitle": "RESIDENTIAL  //  TYPICAL AU METHOD",
    "dwg": "027",
    "drawing": "TERMITE MANAGEMENT",
    "section_label": "SECTION AT SLAB EDGE  (NTS)",
    "hook": ["THIS SLAB EDGE", "IS LEFT BARE", "ON PURPOSE."],
    "hook_sub": "HOW HOUSES KEEP TERMITES OUT",
    "cover": ["THIS SLAB EDGE", "IS LEFT BARE", "ON PURPOSE."],
    "question": "Can you see a strip of bare slab edge around your house? Tell us below.",
    "hook_start": 0.85,                # frame 0: slab, frames, bricks and meter box already in (the edge is the claim)
    "hook_hot": ["precast"],           # hook callout: the bare slab edge band (the only "precast"-kind parts)
    "hook_tag": "BARE SLAB EDGE",     # hook tag: names the callout parts on the model
    "xray": {"after_step": 3, "upto": 3, "hot": [2]},    # slab poured, pipe collars cast in; walls still to come
    "steps": [
        ("CLEAR THE SITE", "Old stumps, roots and buried timber are removed. Termites feed on them."),
        ("PIPE COLLARS", "Pipes coming up through the slab get a termite collar before the pour."),
        ("SLAB POUR", "Termites can't chew through solid concrete. They look for gaps instead."),
        ("FRAME + BRICKS", "The frame goes up. Brick veneer sits on a step in the slab edge."),
        ("CAVITY BARRIER", "Often a barrier crosses the cavity, so termites can't climb up unseen."),
        ("BARE SLAB EDGE", "A strip of slab edge is left bare. Mud tubes on it are easy to spot."),
        ("METER BOX NOTICE", "A notice in the meter box says which termite system was used."),
        ("KEEP IT CLEAR", "Keep gardens and paving below the bare edge. Inspect it regularly."),
    ],
    "result": "Concrete stops them. The bare edge shows them. Inspections catch them.",
}

NARRATION = {
    "hook": "The edge of this slab is left bare on purpose.",
    "steps": [
        "First, old stumps, roots and buried timber are cleared from the site. Termites feed on them.",
        "Pipes that come up through the slab get a termite collar. This goes on before the concrete is poured.",
        "The slab is poured. Termites can't chew through solid concrete. They look for gaps instead.",
        "The wall frame goes up on the slab. Brick veneer sits on a step in the slab edge, with a cavity behind it.",
        "Often, a termite barrier goes across the base of the cavity. That stops termites climbing up out of sight.",
        "A strip of the slab edge is left bare. Termites have to cross it in the open, where their mud tubes can be seen.",
        "A notice in the meter box says which termite system was used, and when it should be inspected.",
        "Keep garden beds and paving below the bare edge. Then get it inspected regularly.",
    ],
    "result": "Concrete stops termites. The bare edge shows them. Inspections catch them.",
    "end": "Follow for more.",
}

CAPTION = """This slab edge is left bare on purpose 👇 How Australian houses keep termites out.

Typical: termites are a risk across much of Australia, so new houses get a termite management system. The site is cleared of old stumps, roots and buried timber first. A well-built concrete slab acts as part of the barrier, because termites can't chew through solid concrete; the weak points are pipes coming through the slab, joints, cracks and the slab edge. Pipe penetrations get termite collars or similar barriers before the pour. In brick veneer, a barrier is often laid across the base of the wall cavity. Around the outside, a strip of slab edge is commonly left exposed, so termite mud tubes crossing it can be seen at an inspection. Garden beds, paving, mulch and soil shouldn't be built up over it. A durable notice, usually in the meter box, records the system used and the recommended inspections.
Systems vary: physical barriers (mesh, sheet or graded stone), chemical barriers, termite-resistant framing, or a mix. The right system, its details and how often to inspect depend on the site, the products and the standards that apply. Regular inspections by a licensed pest manager are recommended.
Typical only. Your builder's and engineer's details govern.

#termites #termiteprotection #newhome #housebuild #construction #builder #australia #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS): inside on the left, outside right
PAD = 940                             # building pad / slab underside inside
GL = 1000                             # finished ground outside
ST = 880                              # slab top
RB = 905                              # rebate the bricks sit on
EX = 700                              # outer face of the slab edge (the bare edge)
EB = (560, 1110)                      # edge beam: inner face x, underside y
FR = (560, 606)                       # wall frame: inside face, outside face
BK = (640, EX)                        # brick veneer: inner face, outer face
BTOP = 470                            # top of the bricks / frame on the drawing
COURSE = 27                           # brick course height
PIPE = 330                            # waste pipe centreline
PW = 24                               # pipe width

SLAB = [(70, ST), (BK[0], ST), (BK[0], RB), (EX, RB), (EX, EB[1]), (EB[0], EB[1]), (EB[0], PAD), (70, PAD)]
SLAB_CONC = concrete_points(271, 70, ST, EX, EB[1], 150,
                            inside=lambda x, y: (y > ST + 4 and (x < BK[0] - 4 or y > RB + 4) and x < EX - 4
                                                 and (y < PAD - 4 or x > EB[0] + 4) and y < EB[1] - 4
                                                 and abs(x - PIPE) > PW / 2 + 5))


def fill_poly(ctx, pts, col, alpha):
    ctx.set_source_rgba(*col, alpha); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.fill()


def cross(ctx, x, y, r, col, a=1.0, width=4):
    if a <= 0: return
    polyline(ctx, [(x - r, y - r), (x + r, y + r)], 1, col, width, alpha=a)
    polyline(ctx, [(x - r, y + r), (x + r, y - r)], 1, col, width, alpha=a)


def wander(x0, y0, x1, y1, seed, n=14, amp=10):
    """A termite's wandering path from (x0, y0) to (x1, y1)."""
    pts = []
    for i in range(n + 1):
        u = i / n
        w = amp * math.sin(u * 9 + seed) * math.sin(u * math.pi)
        pts.append((x0 + (x1 - x0) * u + w, y0 + (y1 - y0) * u + 0.4 * w))
    return pts


def mud_tube(k):
    """Mud tube creeping up the bare slab edge from the ground to the bottom of the bricks."""
    pts, y = [], GL
    while y >= RB + 4:
        pts.append((EX + 7 + 3 * math.sin((GL - y) / 9), y)); y -= 4
    n = max(2, int(len(pts) * k))
    return pts[:n]


def draw_section(ctx, t, tl):
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0

    # ---- ground: building pad inside (higher), finished ground outside
    kg = prog(t, s1 - 0.2, 0.6)
    if kg > 0:
        earth_hatch(ctx, 70, PAD, EX, 1190, BLUE, 0.3, reveal=kg)
        earth_hatch(ctx, EX, GL, 1010, 1190, BLUE, 0.3, reveal=kg)
        polyline(ctx, [(70, PAD), (EX, PAD), (EX, GL), (1010, GL)], kg, WHITE, 2, alpha=0.8)

    # ---- 1 old stump with roots and a buried timber board are dug out and lifted away
    c1 = ORANGE
    up = 160 * prog(t, s1 + 1.6, 1.0)
    ka = prog(t, s1 + 0.1, 0.5) * (1 - prog(t, s1 + 2.2, 0.5))
    if ka > 0:
        sx, sy = 250, PAD - up
        polyline(ctx, rect_pts(sx - 26, sy - 40, sx + 26, sy + 70), 1, c1, 3, alpha=ka)
        for dx, ex, ey in ((-20, -70, 140), (0, -10, 160), (20, 60, 135)):
            polyline(ctx, [(sx + dx, sy + 70), (sx + ex, sy + ey)], 1, c1, 2.5, alpha=ka, dash=[6, 5])
        bx, by = 860, 1080 - up
        fill_poly(ctx, rect_pts(bx - 80, by - 12, bx + 80, by + 12)[:4], BG, ka)
        polyline(ctx, rect_pts(bx - 80, by - 12, bx + 80, by + 12), 1, c1, 3, alpha=ka)
        for k in range(4):
            polyline(ctx, [(bx - 70 + 40 * k, by - 6), (bx - 50 + 40 * k, by + 6)], 1, c1, 1.5, alpha=0.7 * ka)
    label(ctx, clamp((t - s1 - 0.7) / 0.7), c1, (276, PAD - 30 - up), (380, 760), "OLD STUMP",
          a=gone(t, s1 + 2.3))
    label(ctx, clamp((t - s1 - 1.0) / 0.7), c1, (860, 1068 - up), (800, 860), "BURIED TIMBER", anchor="r",
          a=gone(t, s1 + 2.3))
    stamp(ctx, "CLEARED", 300, 640, prog(t, s1 + 2.6, 0.35) * gone(t, s2 - 0.2, 0.4), WHITE)

    # ---- 2 waste pipe comes up through the pad, termite collar goes on where it will pass through the slab
    c2 = tl.col(2, t)
    kp = prog(t, s2 + 0.1, 0.9)
    if kp > 0:
        y_top = 1190 - (1190 - 800) * kp
        fill_poly(ctx, rect_pts(PIPE - PW / 2, y_top, PIPE + PW / 2, 1190)[:4], BG, 1)
        polyline(ctx, [(PIPE - PW / 2, 1190), (PIPE - PW / 2, y_top), (PIPE + PW / 2, y_top), (PIPE + PW / 2, 1190)],
                 1, c2, 3)
    kc = prog(t, s2 + 1.2, 0.5)
    if kc > 0:
        w = 40 * kc
        for y0, y1 in ((PAD - 14, PAD + 2), ):
            fill_poly(ctx, rect_pts(PIPE - PW / 2 - w, y0, PIPE + PW / 2 + w, y1)[:4], ORANGE if t < s3 else c2, 0.9)
        polyline(ctx, [(PIPE - PW / 2 - 3, PAD - 14), (PIPE - PW / 2 - 3, PAD - 44)], kc, ORANGE if t < s3 else c2, 3)
        polyline(ctx, [(PIPE + PW / 2 + 3, PAD - 14), (PIPE + PW / 2 + 3, PAD - 44)], kc, ORANGE if t < s3 else c2, 3)
    label(ctx, clamp((t - s2 - 0.6) / 0.7), c2, (PIPE - PW / 2, 840), (170, 760), "WASTE PIPE", anchor="r",
          a=gone(t, s3 + 0.2))
    label(ctx, clamp((t - s2 - 1.6) / 0.7), c2, (PIPE + PW / 2 + 40, PAD - 8), (440, 800), "TERMITE COLLAR",
          a=gone(t, s4 + 0.2))

    # ---- 3 slab poured (fills from the bottom up), a termite path from below stops at the concrete
    c3 = tl.col(3, t)
    ks = prog(t, s3 + 0.1, 1.2)
    if ks > 0:
        yl = EB[1] - (EB[1] - ST) * ks
        ctx.save(); ctx.rectangle(60, yl, 660, 400); ctx.clip()
        fill_poly(ctx, SLAB, BG, 1)
        draw_concrete(ctx, SLAB_CONC, WHITE, 0.5)
        ctx.restore()
        polyline(ctx, SLAB, ks, c3, 3)
        polyline(ctx, [(70, PAD), (70, ST)], ks, c3, 2, alpha=0.6, dash=[8, 6])   # cut line
        if kp > 0:                                                                  # pipe redrawn over the pour
            polyline(ctx, [(PIPE - PW / 2, 1190), (PIPE - PW / 2, 800), (PIPE + PW / 2, 800), (PIPE + PW / 2, 1190)],
                     1, c2, 3)
    kt = prog(t, s3 + 1.5, 1.0) * gone(t, s4 + 0.3)
    if kt > 0:
        path = wander(470, 1180, 470, PAD + 6, 1.3)
        polyline(ctx, path, kt, ORANGE, 3, alpha=gone(t, s4 + 0.3), dash=[3, 6])
        cross(ctx, 470, PAD + 18, 12, ORANGE, a=prog(t, s3 + 2.4, 0.3) * gone(t, s4 + 0.3))
    label(ctx, clamp((t - s3 - 1.0) / 0.7), c3, (220, ST + 20), (170, 700), "CONCRETE SLAB", a=gone(t, s4 + 0.3))
    label(ctx, clamp((t - s3 - 2.2) / 0.7), ORANGE, (482, PAD + 18), (480, 1150), "NO WAY THROUGH",
          a=gone(t, s4 + 0.3))

    # ---- 4 wall frame (bottom plate cut, stud above) and brick veneer course by course
    c4 = tl.col(4, t)
    kf = prog(t, s4 + 0.1, 0.9)
    if kf > 0:
        top = ST - (ST - BTOP) * kf
        fill_poly(ctx, rect_pts(FR[0], top, FR[1], ST)[:4], BG, 1)
        polyline(ctx, rect_pts(FR[0], ST - 30, FR[1], ST), 1, c4, 3)                       # bottom plate (cut)
        polyline(ctx, [(FR[0] + 2, ST - 30), (FR[1] - 2, ST - 2)], 1, c4, 1.5, alpha=0.6)
        polyline(ctx, [(FR[0], ST - 30), (FR[0], top), (FR[1], top), (FR[1], ST - 30)], 1, c4, 3)   # stud
        polyline(ctx, [(FR[0] - 8, ST - 32), (FR[0] - 8, top)], 1, c4, 2, alpha=0.7)          # plasterboard
    nb = (RB - BTOP) // COURSE
    for c in range(nb):
        k = prog(t, s4 + 0.6 + 0.09 * c, 0.2)
        if k <= 0: break
        y1 = RB - c * COURSE; y0 = y1 - COURSE
        fill_poly(ctx, rect_pts(BK[0], y0, BK[1], y1)[:4], BG, 1)
        polyline(ctx, rect_pts(BK[0], y0 + 3, BK[1], y1), k, c4, 2.5)
    label(ctx, clamp((t - s4 - 1.0) / 0.7), c4, (FR[0], 600), (300, 560), "WALL FRAME", anchor="r",
          a=gone(t, s5 + 0.3))
    label(ctx, clamp((t - s4 - 1.6) / 0.7), c4, (EX, 640), (760, 580), "BRICK VENEER", a=gone(t, s5 + 0.3))
    label(ctx, clamp((t - s4 - 2.2) / 0.7), c4, ((FR[1] + BK[0]) / 2, 700), (800, 720), "CAVITY",
          a=gone(t, s5 + 0.3))

    # ---- 5 cavity barrier: from the frame, across the cavity, into the first brick joint
    c5 = tl.col(5, t)
    kb = prog(t, s5 + 0.2, 0.9)
    if kb > 0:
        polyline(ctx, [(FR[1] + 4, ST - 50), (FR[1] + 4, ST - 4), (BK[0] - 2, ST - 4), (BK[0] - 2, RB - COURSE),
                       (BK[1] - 14, RB - COURSE)], kb, c5, 4.5)
    kx = prog(t, s5 + 1.4, 0.9) * gone(t, s6 + 0.2)
    if kx > 0:
        path = wander(BK[0] - 12, RB + 30, (FR[1] + BK[0]) / 2, ST - 14, 0.4, n=8, amp=4)
        polyline(ctx, path, kx, ORANGE, 3, dash=[3, 6], alpha=gone(t, s6 + 0.2))
        cross(ctx, (FR[1] + BK[0]) / 2, ST - 40, 11, ORANGE, a=prog(t, s5 + 2.2, 0.3) * gone(t, s6 + 0.2))
    label(ctx, clamp((t - s5 - 1.0) / 0.7), c5, (FR[1] + 4, ST - 46), (300, 760), "CAVITY BARRIER", anchor="r",
          a=gone(t, s6 + 0.3))

    # ---- 6 the bare slab edge: highlighted, dimensioned, and a mud tube creeps up it in plain sight
    c6 = tl.col(6, t)
    if t >= r0: c6 = mix(WHITE, ORANGE, prog(t, r0 + 0.2, 0.5))                       # the edge is the claim
    ke = prog(t, s6 + 0.2, 0.6)
    if ke > 0:
        polyline(ctx, [(EX + 2, GL), (EX + 2, RB)], ke, c6, 6)
        dim_v(ctx, EX + 70, RB, GL, "BARE", prog(t, s6 + 0.6, 0.6) * gone(t, s8, 0.4), col=c6 if t < s7 else BLUE)
    km = prog(t, s6 + 1.6, 1.4)
    if km > 0:
        polyline(ctx, mud_tube(km), 1, mix(ORANGE, WHITE, 0.25), 5, alpha=gone(t, s7 + 0.5))
    label(ctx, clamp((t - s6 - 0.8) / 0.7), c6, (EX + 2, 950), (750, 850), "BARE SLAB EDGE",
          a=gone(t, s7 + 0.3))
    label(ctx, clamp((t - s6 - 2.4) / 0.7), ORANGE, (EX + 9, RB + 40), (790, 770), "MUD TUBE",
          a=gone(t, s7 + 0.3))

    # ---- 7 meter box on the outside wall, its termite notice shown as a card above
    c7 = tl.col(7, t)
    kmb = prog(t, s7 + 0.1, 0.5)
    if kmb > 0:
        fill_poly(ctx, rect_pts(EX, 560, EX + 64, 690)[:4], BG, kmb)
        polyline(ctx, rect_pts(EX, 560, EX + 64, 690), kmb, c7, 3)
        polyline(ctx, [(EX + 64, 570), (EX + 64, 680)], kmb, c7, 5)
    kn = prog(t, s7 + 0.8, 0.6)
    if kn > 0:
        x0, y0, x1, y1 = 770, 430, 1000, 560
        ctx.save(); ctx.translate(x0 + (x1 - x0) / 2, y0 + (y1 - y0) / 2); ctx.scale(0.6 + 0.4 * kn, 0.6 + 0.4 * kn)
        ctx.translate(-(x0 + (x1 - x0) / 2), -(y0 + (y1 - y0) / 2))
        fill_poly(ctx, rect_pts(x0, y0, x1, y1)[:4], BG, kn * gone(t, s8 + 0.4))
        polyline(ctx, rect_pts(x0, y0, x1, y1), 1, c7, 2.5, alpha=kn * gone(t, s8 + 0.4))
        text(ctx, "TERMITE NOTICE", x0 + 14, y0 + 32, 22, c7, alpha=kn * gone(t, s8 + 0.4), bold=True)
        for j, w in enumerate(("SYSTEM", "INSTALLED", "INSPECT")):
            yy = y0 + 62 + 26 * j
            text(ctx, w, x0 + 14, yy, 18, WHITE, alpha=0.85 * kn * gone(t, s8 + 0.4), bold=True)
            polyline(ctx, [(x0 + 130, yy), (x1 - 14, yy)], prog(t, s7 + 1.3 + 0.25 * j, 0.4), WHITE, 1.5,
                     alpha=0.6 * gone(t, s8 + 0.4), dash=[4, 4])
        ctx.restore()
        polyline(ctx, [(EX + 64, 600), (770, 530)], kn, c7, 2, alpha=gone(t, s8 + 0.4), dash=[6, 6])
    label(ctx, clamp((t - s7 - 0.6) / 0.7), c7, (EX + 64, 660), (800, 740), "METER BOX", a=gone(t, s8 + 0.3))

    # ---- 8 a garden bed piled over the edge is wrong (crossed out), then the inspection sweep along the edge
    c8 = tl.col(8, t)
    kw = prog(t, s8 + 0.2, 0.6) * gone(t, s8 + 2.0)
    if kw > 0:
        mound = [(EX + 2, RB - 6), (780, 930), (880, 965), (1000, 985), (1000, GL), (EX + 2, GL)]
        fill_poly(ctx, mound, ORANGE, 0.18 * kw)
        polyline(ctx, mound[:4], 1, ORANGE, 3, alpha=kw, dash=[8, 6])
        cross(ctx, 850, 945, 22, ORANGE, a=prog(t, s8 + 0.8, 0.3) * gone(t, s8 + 2.0), width=6)
    label(ctx, clamp((t - s8 - 0.5) / 0.7), ORANGE, (900, 960), (995, 820), "NOT OVER THE EDGE", anchor="r",
          a=gone(t, s8 + 2.0) if t < s8 + 2.0 else 0)
    kg8 = prog(t, s8 + 2.0, 0.5)
    if kg8 > 0:                                                                       # garden kept low, set back
        polyline(ctx, [(780, GL - 4), (840, GL - 22), (920, GL - 26), (990, GL - 8)], kg8, c8, 3)
        for x in (820, 880, 950):
            polyline(ctx, [(x, GL - 22), (x - 12, GL - 52)], kg8, c8, 2, alpha=0.8)
            polyline(ctx, [(x, GL - 22), (x + 10, GL - 56)], kg8, c8, 2, alpha=0.8)
    ki = prog(t, s8 + 2.2, 1.2)
    if 0 < ki and t < r0 - 0.1:                                                       # gone before the result
        y = RB + (GL - RB) * ki
        ctx.set_source_rgba(*ORANGE, 0.9 * gone(t, r0 - 0.5, 0.4)); ctx.set_line_width(4)
        ctx.arc(EX + 34, y, 22, 0, 2 * math.pi); ctx.stroke()
        polyline(ctx, [(EX + 50, y + 16), (EX + 74, y + 40)], 1, ORANGE, 5, alpha=0.9 * gone(t, r0 - 0.5, 0.4))
    stamp(ctx, "INSPECTED", 300, 640, prog(t, s8 + 3.2, 0.35) * gone(t, r0, 0.4), WHITE)

    # ---- result: the three lines of defence light up in turn
    for j, (x, y) in enumerate(((470, PAD + 18), ((FR[1] + BK[0]) / 2, ST - 40))):
        a = prog(t, r0 + 0.3 + 0.3 * j, 0.3)
        if a > 0: cross(ctx, x, y, 12, ORANGE, a=a)
    pt = prog(t, r0 + 0.8, 0.5)
    if pt > 0:
        text(ctx, "BARE EDGE = EARLY WARNING.", 540, 445, 34, ORANGE, alpha=pt, bold=True, anchor="c")


# ---------------------------------------------------------------- 3D model (mm): one corner room of a brick veneer house
def model3d():
    from engine.three_d import box
    P = []
    L, D = 5600, 4000                      # slab plan
    ST3 = 300                              # slab top above finished ground (the bare edge)
    g_ = box(-1500, L + 1500, -300, 0, -1500, D + 1500, 0, "ground"); g_.base = True; P.append(g_)

    for x, z in ((1400, 1300), (3000, 2800)):                            # 1 waste pipes up through the slab
        P.append(box(x - 55, x + 55, -100, ST3 + 450, z - 55, z + 55, 1, "pipe"))
    for x, z in ((1400, 1300), (3000, 2800)):                            # 2 termite collars at the slab top
        P.append(box(x - 170, x + 170, ST3, ST3 + 30, z - 170, z + 170, 2, "membrane"))

    P.append(box(0, L, -100, ST3, 0, D, 3, "concrete"))                  # 3 slab + its bare edge band (near sides)
    P.append(box(0, L + 20, 0, ST3, D, D + 20, 3, "precast"))
    P.append(box(L, L + 20, 0, ST3, 0, D, 3, "precast"))

    H = 2400                                                             # 4 wall frames on all four sides
    fi = 150                                                             # frame outside face inset from the edge
    def wall_x(z0, z1, x0, x1):
        P.append(box(x0, x1, ST3, ST3 + 45, z0, z1, 4, "timber"))
        P.append(box(x0, x1, ST3 + H - 90, ST3 + H, z0, z1, 4, "timber"))
        n = int((x1 - x0) // 600)
        for i in range(n + 1):
            x = min(x0 + i * 600, x1 - 45)
            P.append(box(x, x + 45, ST3 + 45, ST3 + H - 90, z0, z1, 4, "timber"))
    def wall_z(x0, x1, z0, z1):
        P.append(box(x0, x1, ST3, ST3 + 45, z0, z1, 4, "timber"))
        P.append(box(x0, x1, ST3 + H - 90, ST3 + H, z0, z1, 4, "timber"))
        n = int((z1 - z0) // 600)
        for i in range(n + 1):
            z = min(z0 + i * 600, z1 - 45)
            P.append(box(x0, x1, ST3 + 45, ST3 + H - 90, z, z + 45, 4, "timber"))
    wall_x(fi, fi + 90, fi, L - fi)                                      # back (z = 0)
    wall_x(D - fi - 90, D - fi, fi, L - fi)                              # front (z = D)
    wall_z(fi, fi + 90, fi + 90, D - fi - 90)                            # left (x = 0)
    wall_z(L - fi - 90, L - fi, fi + 90, D - fi - 90)                    # right (x = L)

    BH = 1400                                                            # 5 brick veneer, part built (frames show above)
    P.append(box(0, L, ST3, ST3 + BH, D - 110, D, 5, "brick"))
    P.append(box(L - 110, L, ST3, ST3 + BH, 0, D - 110, 5, "brick"))
    P.append(box(0, 110, ST3, ST3 + BH * 0.6, 0, D - 110, 5, "brick"))
    P.append(box(110, L - 110, ST3, ST3 + BH * 0.6, 0, 110, 5, "brick"))

    P.append(box(L, L + 220, 800, 1500, 1200, 1800, 6, "steel"))        # 6 meter box on the right wall

    P.append(box(900, 4200, 0, 80, D + 450, D + 1250, 7, "sand"))       # 7 garden bed, kept low and set back
    cfg = {"target": (L / 2, 700, D / 2), "yaw": 30, "pitch": 14, "dist": 20000, "scale": 1.75,
           "cy_hook": 1112, "cy_result": 830, "cy_cover": 985, "cover_scale": 0.85}
    return P, cfg
