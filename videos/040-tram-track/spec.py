"""040 Tram track: dug out, crushed rock base, reo, grooved rails in rubber boots, gauged, welded, slab poured, finished flush (infrastructure)."""
import math
from engine.blueprint import *

META = {
    "category": "infrastructure",
    "title": "TRAM TRACK",
    "subtitle": "INFRASTRUCTURE  //  TYPICAL AU METHOD",
    "dwg": "040",
    "drawing": "EMBEDDED TRAM TRACK",
    "section_label": "CROSS SECTION THROUGH THE TRACK  (NTS)",
    "hook": ["THIS TRAM TRACK", "SITS IN", "A RUBBER BOOT."],
    "hook_sub": "HOW A TRAM TRACK IS BUILT",
    "cover": ["THIS TRAM TRACK", "SITS IN", "A RUBBER BOOT."],
    "question": "Do you catch the tram? Tell us your route below.",
    "hook_start": 0.6,                 # frame 0: base, reo, rails in their boots; no concrete yet
    "hook_hot": ["membrane"],          # hook callout: the rubber boots
    "hook_tag": "RUBBER BOOT",
    "xray": {"after_step": 5, "upto": 5, "hot": [5], "tag": "TIE BARS"},     # rails gauged, no weld or slab yet
    "focus": {4: (540, 805, 1.0), 6: (540, 805, 1.0)},                     # detail A / B sit in the top band
    "steps": [
        ("DUG OUT", "The old track and road are dug out, down to firm ground."),
        ("CRUSHED ROCK", "A crushed rock base goes in and is compacted."),
        ("REINFORCEMENT", "Steel bars sit on chairs, ready for the track slab."),
        ("RAILS IN BOOTS", "Grooved rails go in, each one wrapped in a rubber boot."),
        ("GAUGE + LEVEL", "Tie bars hold the gauge. The rails are set to line and level."),
        ("WELDED", "The rail lengths are welded into one continuous rail."),
        ("SLAB POURED", "Concrete is poured around the boots, up to the rail head."),
        ("FLUSH FINISH", "The road is finished flush. The rubber soaks up noise and vibration."),
    ],
    "result_line": "SET IN RUBBER.",
    "result": "Rails in rubber, set in concrete. Quieter streets, and a track built to last.",
}

NARRATION = {
    "hook": "This tram track sits in a rubber boot.",
    "steps": [
        "First, the old track and road are dug out, down to firm ground.",
        "A layer of crushed rock goes in, and is compacted hard.",
        "Steel reinforcement is set on chairs, ready for the concrete.",
        "The grooved rails go in. Each one sits in a rubber boot.",
        "Tie bars hold the rails at the right gauge. Then they are set to line and level.",
        "The rail lengths are welded together, into one long rail.",
        "Concrete is poured around the boots, up to the top of the rail.",
        "Finally, the road is finished flush. The rubber soaks up noise and vibration as the trams roll past.",
    ],
    "result": "Rails in rubber, set in concrete. Quieter streets, and a track built to last.",
    "end": "Follow for more.",
}

CAPTION = """This tram track sits in a rubber boot 👇 How a tram track is built.

Typical: where trams share the road, the track is usually embedded in a concrete slab. The old track and road are dug out to a firm formation, and a compacted crushed rock base goes in. Reinforcement is set on chairs, then the grooved rails are placed. On many modern tracks each rail sits in a rubber or polymer boot, which soaks up noise and vibration and helps keep the rail's electric current from leaking into the ground. Tie bars hold the rails at gauge (standard gauge, 1435 mm, on Australian tram and light rail networks), the rails are set to line and level on temporary supports, and the rail lengths are joined with thermite welds into one continuous rail. Concrete is then poured around the boots up to the rail head and finished flush with the road, leaving the groove clear for the wheel flange.
Track form, slab thickness, reinforcement and boot type come from the network's standards and the designer's drawings.
Typical only. Your engineer's design governs.

#tramtrack #lightrail #melbournetrams #railway #infrastructure #civilengineering #construction #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS): a cross section across the track
RS = 860                               # road surface = slab top = rail head top
XL, XR = 150, 930                      # sides of the dig
SLAB_B = 1040                          # underside of the track slab = top of the crushed rock
FORM = 1110                            # formation (bottom of the dig)
BOT = 1200
RL, RR = 330, 750                      # rail centres (left rail's groove on its right, the right rail's on its left)
REO = 1012                             # reinforcement row
ROCK = gravel(4021, XL + 4, SLAB_B + 4, XR - 4, FORM - 4, 120)
SLAB_PTS = concrete_points(4022, XL + 6, RS + 8, XR - 6, SLAB_B - 6, 170,
                           inside=lambda x, y: abs(x - RL) > 50 and abs(x - RR) > 50)
OLD_PTS = concrete_points(4023, XL + 6, RS + 46, XR - 6, 1000, 70)


def fill_poly(ctx, pts, col, alpha):
    ctx.set_source_rgba(*col, alpha); ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.fill()


def box_(ctx, x0, y0, x1, y1, col, alpha=1.0, fill=0.12, w=2.5):
    if alpha <= 0: return
    fill_poly(ctx, rect_pts(x0, y0, x1, y1)[:4], mix(BG, col, fill), 0.95 * alpha)
    polyline(ctx, rect_pts(x0, y0, x1, y1), 1, col, w, alpha=alpha)


def rail_pts(cx, top, s, k=1.0):
    """A grooved rail in section. s = +1: groove on the right (gauge side of the left rail), -1 mirrored. k = scale."""
    P = [(-26, 0), (4, 0), (4, 20), (20, 20), (20, 2), (30, 2), (30, 30), (7, 34), (7, 86), (36, 90), (36, 100),
         (-36, 100), (-36, 90), (-7, 86), (-7, 34), (-26, 30)]
    return [(cx + s * x * k, top + y * k) for x, y in P]


def boot_pts(cx, top, s, k=1.0):
    """The rubber boot: hugs the rail from just under the head, round the web and under the foot."""
    P = [(-32, 12), (-32, 36), (-14, 40), (-14, 82), (-43, 86), (-43, 108), (43, 108), (43, 86), (14, 82), (14, 40),
         (36, 36), (36, 12)]
    return [(cx + s * x * k, top + y * k) for x, y in P]


def rail(ctx, cx, top, s, col, bcol, a=1.0, k=1.0, boot=True):
    if a <= 0: return
    if boot:
        fill_poly(ctx, boot_pts(cx, top, s, k) + [boot_pts(cx, top, s, k)[0]], mix(BG, bcol, 0.30), 0.95 * a)
        polyline(ctx, boot_pts(cx, top, s, k), 1, bcol, 3 * k, alpha=a)
    pts = rail_pts(cx, top, s, k)
    fill_poly(ctx, pts, mix(BG, col, 0.22), a)
    polyline(ctx, pts + [pts[0]], 1, col, 2.5 * min(k, 1.4), alpha=a)


# ---------------------------------------------------------------- detail A: the grooved rail in its boot
def detail_a(ctx, t, tl, k):
    a = detail_open(ctx, k, (76, 416, 520, 640), src=(RL, 910, 44), title="DETAIL A")
    if not a: return
    s4 = tl.s(4)
    text(ctx, "RAIL IN BOOT", 96, 446, 22, BLUE, bold=True, spacing=1)
    kb = prog(t, s4 + 1.0, 0.5)
    rail(ctx, 200, 462, 1, WHITE, ORANGE, 1, k=1.5, boot=False)
    if kb > 0:
        pts = boot_pts(200, 462, 1, 1.5)
        polyline(ctx, pts, kb, ORANGE, 6)
        rail(ctx, 200, 462, 1, WHITE, ORANGE, 1, k=1.5, boot=False)
    kl = [prog(t, s4 + 1.4 + 0.3 * i, 0.4) for i in range(3)]
    polyline(ctx, [(218, 480), (330, 480)], kl[0], WHITE, 2)
    text(ctx, "GROOVE", 340, 488, 22, WHITE, alpha=kl[0], bold=True)
    polyline(ctx, [(256, 560), (330, 560)], kl[1], ORANGE, 2)
    text(ctx, "RUBBER BOOT", 340, 568, 22, ORANGE, alpha=kl[1], bold=True)
    polyline(ctx, [(160, 470), (130, 520)], kl[2], WHITE, 2)
    text(ctx, "HEAD", 96, 540, 22, WHITE, alpha=kl[2], bold=True)
    detail_close(ctx, a)


# ---------------------------------------------------------------- detail B: a thermite weld joins two rail lengths
def detail_b(ctx, t, tl, k):
    a = detail_open(ctx, k, (76, 416, 520, 640), src=(RR, 880, 34), title="DETAIL B")
    if not a: return
    ctx.save(); ctx.translate(-484, 0)          # contents laid out for the right-hand band, drawn in the left one
    s6 = tl.s(6)
    text(ctx, "RAIL JOINT", 580, 446, 22, BLUE, bold=True, spacing=1)
    y0, y1 = 560, 612                                                 # the rail in side view, two lengths
    box_(ctx, 584, y0, 770, y1, WHITE, 1, fill=0.16, w=2)
    box_(ctx, 790, y0, 980, y1, WHITE, 1, fill=0.16, w=2)
    km = prog(t, s6 + 0.7, 0.4) * gone(t, s6 + 2.6, 0.4)
    box_(ctx, 752, 536, 808, 628, mix(WHITE, BLUE, 0.4), km, fill=0.1, w=2)   # the mould round the gap
    kp = prog(t, s6 + 1.1, 0.6)
    if kp > 0 and t < s6 + 2.6:                                       # crucible tips, molten steel runs in
        cx, cy = 780, 478
        box_(ctx, cx - 30, cy - 18, cx + 30, cy + 18, ORANGE, gone(t, s6 + 2.3, 0.3), fill=0.35)
        polyline(ctx, [(cx, cy + 18), (cx, 536)], kp, ORANGE, 6, alpha=gone(t, s6 + 2.3, 0.3))
    kw = prog(t, s6 + 1.6, 0.6)
    if kw > 0:
        glow = 1 - prog(t, s6 + 2.8, 1.0)
        box_(ctx, 768, y0 - 6, 792, y1 + 6, mix(WHITE, ORANGE, glow), kw, fill=0.25 + 0.4 * glow, w=2)
    text(ctx, "THERMITE WELD", 820, 506, 22, ORANGE, alpha=kw, bold=True)
    ctx.restore()
    detail_close(ctx, a)


# ---------------------------------------------------------------- drawing
def draw_section(ctx, t, tl):
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0
    hot = prog(t, r0 + 0.3, 0.5) * gone(t, tl.end0 - 0.6, 0.5) if t >= r0 else 0.0

    # ---- ground either side and below; the existing road beside the dig (fades up as step 1 starts)
    k0 = prog(t, s1 - 0.3, 0.5)
    if k0 <= 0: return
    earth_hatch(ctx, 64, FORM, 1016, BOT, BLUE, 0.28, reveal=k0)
    for x0, x1 in ((64, XL), (XR, 1016)):
        earth_hatch(ctx, x0, RS + 44, x1, FORM, BLUE, 0.22 * k0)
        box_(ctx, x0, RS, x1, RS + 40, WHITE, k0, fill=0.18, w=2.5)           # road asphalt

    # ---- 1 the old track and road inside the dig: there at the start, lifted out, then the dig outline
    c1 = tl.col(1, t)
    ko = k0 * (1 - prog(t, s1 + 0.4, 1.4))
    if ko > 0:
        dy = -60 * (1 - ko)
        box_(ctx, XL, RS + dy, XR, RS + 40 + dy, WHITE, ko, fill=0.18)
        box_(ctx, XL, RS + 40 + dy, XR, 1000 + dy, WHITE, 0.7 * ko, fill=0.05, w=2)
        ctx.save(); ctx.translate(0, dy); draw_concrete(ctx, OLD_PTS, BLUE, 0.45 * ko); ctx.restore()
        for cx in (RL, RR):
            box_(ctx, cx - 30, RS - 10 + dy, cx + 30, RS + 40 + dy, WHITE, ko, fill=0.25, w=2)
    kd = prog(t, s1 + 1.2, 0.8)
    if kd > 0:
        polyline(ctx, [(XL, RS), (XL, FORM), (XR, FORM), (XR, RS)], kd, c1 if t < s2 else WHITE, 3)
    # excavator bucket scooping out (two passes)
    for n in range(2):
        kb = prog(t, s1 + 0.3 + 1.0 * n, 0.9)
        if 0 < kb < 1:
            bx, by = 420 + 260 * n + 120 * kb, 1000 - 380 * kb
            ab = math.sin(math.pi * kb)
            fill_poly(ctx, [(bx - 60, by - 40), (bx + 50, by - 40), (bx + 60, by + 30), (bx - 40, by + 40)],
                      mix(BG, c1, 0.25), 0.9 * ab)
            polyline(ctx, [(bx - 60, by - 40), (bx + 50, by - 40), (bx + 60, by + 30), (bx - 40, by + 40),
                           (bx - 60, by - 40)], 1, c1, 3, alpha=ab)
            polyline(ctx, [(bx + 50, by - 40), (bx + 120, by - 200)], 1, c1, 5, alpha=ab)
    label(ctx, clamp((t - s1 - 0.5) / 0.7), c1, (540, RS + 20), (420, 600), "OLD TRACK OUT", anchor="r",
          a=gone(t, s2 + 0.1))
    label(ctx, clamp((t - s1 - 2.0) / 0.7), c1, (700, FORM), (760, 1180), "FORMATION", a=gone(t, s2 + 0.1))

    # ---- 2 crushed rock base, then a plate compactor across it
    c2 = tl.col(2, t)
    kr = prog(t, s2 + 0.1, 0.8)
    if kr > 0:
        dy = -40 * (1 - kr)
        ctx.save(); ctx.translate(0, dy)
        box_(ctx, XL, SLAB_B, XR, FORM, c2 if t < s3 else WHITE, kr, fill=0.06, w=2)
        draw_gravel(ctx, ROCK, BLUE, 0.6 * kr)
        ctx.restore()
    kc = prog(t, s2 + 0.9, 1.8)
    if 0 < kc and t < s3 + 0.2:
        px = XL + 40 + (XR - XL - 160) * kc
        ac = gone(t, s3 - 0.1, 0.3)
        jig = 3 * math.sin(t * 40)
        box_(ctx, px, SLAB_B - 44 + jig, px + 80, SLAB_B - 2 + jig, c2, ac, fill=0.3)
        polyline(ctx, [(px + 40, SLAB_B - 44), (px - 30, SLAB_B - 170)], 1, c2, 4, alpha=ac)
        for n in range(3):
            polyline(ctx, [(px - 16 - 10 * n, SLAB_B - 30), (px - 16 - 10 * n, SLAB_B - 10)], 1, c2, 2, alpha=0.6 * ac)
    label(ctx, clamp((t - s2 - 0.8) / 0.7), c2, (260, 1075), (150, 1180), "CRUSHED ROCK", a=gone(t, s3 + 0.2))
    label(ctx, clamp((t - s2 - 2.0) / 0.7), c2, (640, SLAB_B), (800, 600), "COMPACTED", a=gone(t, s3 + 0.2))

    # ---- 7 the slab (drawn under the reo, rails and boots); poured left to right
    c7 = tl.col(7, t)
    kp = prog(t, s7 + 0.2, 1.8)
    if kp > 0:
        xf = XL + (XR - XL) * kp
        ctx.save(); ctx.new_path(); ctx.rectangle(XL, RS - 2, xf - XL, SLAB_B - RS + 4); ctx.clip()
        fill_poly(ctx, rect_pts(XL, RS, XR, SLAB_B)[:4], mix(BG, WHITE, 0.07), 0.95)
        draw_concrete(ctx, SLAB_PTS, BLUE, 0.6)
        polyline(ctx, [(XL, RS), (XR, RS)], 1, c7 if t < s8 else mix(WHITE, ORANGE, hot), 3)
        ctx.restore()
        if kp < 1:                                                    # the pump hose over the pour front
            polyline(ctx, [(xf, RS - 10), (xf + 40, RS - 200), (xf + 200, RS - 260)], 1, c7, 8, alpha=0.9)
    label(ctx, clamp((t - s7 - 0.6) / 0.7), c7, (540, 960), (420, 1180), "TRACK SLAB", anchor="r",
          a=gone(t, s8 + 0.2))
    label(ctx, clamp((t - s7 - 1.0) / 0.7), c7, (XR - 40, RS), (960, 600), "TO RAIL HEAD", anchor="r", a=gone(t, s8 + 0.2))

    # ---- 3 reinforcement on chairs
    c3 = tl.col(3, t)
    kre = prog(t, s3 + 0.2, 1.0)
    if kre > 0:
        rc = c3 if t < s4 else mix(WHITE, BLUE, 0.3)
        polyline(ctx, [(XL + 30, REO), (XR - 30, REO)], kre, rc, 3)
        for i, x in enumerate(range(XL + 40, XR - 20, 55)):
            ki = prog(t, s3 + 0.4 + 0.04 * i, 0.3)
            if ki > 0:
                dot(ctx, x, REO - 10, 6, rc, ki)
        for x in (XL + 90, 540, XR - 90):
            kch = prog(t, s3 + 0.2, 0.4)
            polyline(ctx, [(x - 12, SLAB_B), (x, REO + 2), (x + 12, SLAB_B)], kch, rc, 2.5)
    label(ctx, clamp((t - s3 - 1.2) / 0.7), c3, (540, REO - 10), (420, 1180), "REINFORCEMENT", anchor="r",
          a=gone(t, s4 + 0.2))
    label(ctx, clamp((t - s3 - 2.0) / 0.7), c3, (XR - 90, REO + 10), (760, 1180), "CHAIR", a=gone(t, s4 + 0.2))

    # ---- 5 supports under the rails and the tie bar between them (drawn before the rails)
    c5 = tl.col(5, t)
    kt = prog(t, s5 + 0.2, 0.8)
    if kt > 0:
        tc = c5 if t < s6 else mix(WHITE, BLUE, 0.35)
        for cx in (RL, RR):
            box_(ctx, cx - 18, RS + 108, cx + 18, SLAB_B, tc, kt, fill=0.2, w=2)
        polyline(ctx, [(RL + 14, RS + 60), (RR - 14, RS + 60)], kt, tc, 6)

    # ---- 4 rails in their boots, lowered in
    c4 = tl.col(4, t)
    kr4 = prog(t, s4 + 0.2, 0.8)
    if kr4 > 0:
        dy = -110 * (1 - kr4)
        bcol = c4 if t < s5 else mix(mix(WHITE, BLUE, 0.45), ORANGE, hot)
        rcol = c4 if t < s5 else WHITE
        if s6 <= t < s7:                                              # the weld glows on the right rail
            rcol = mix(WHITE, ORANGE, prog(t, s6 + 1.6, 0.4) * gone(t, s6 + 3.0, 0.6))
        rail(ctx, RL, RS + dy, 1, WHITE if t >= s5 else c4, bcol, kr4)
        rail(ctx, RR, RS + dy, -1, rcol, bcol, kr4)
    detail_a(ctx, t, tl, prog(t, s4 + 0.6, 0.6) * gone(t, s5 - 0.45, 0.45))
    label(ctx, clamp((t - s4 - 1.6) / 0.7), c4, (RR + 30, RS + 14), (980, 600), "GROOVED RAIL", anchor="r",
          a=gone(t, s5 + 0.2))
    label(ctx, clamp((t - s4 - 2.3) / 0.7), c4, (RR + 40, RS + 100), (920, 1180), "RUBBER BOOT", anchor="r",
          a=gone(t, s5 + 0.2))

    # ---- 5 labels + the gauge dimension between the running faces
    dim_h(ctx, RS - 60, RL + 4, RR - 4, "1435 GAUGE", prog(t, s5 + 0.9, 0.6) * gone(t, s6 + 0.2), c5)
    label(ctx, clamp((t - s5 - 0.6) / 0.7), c5, (540, RS + 60), (420, 1180), "TIE BAR", anchor="r",
          a=gone(t, s6 + 0.2))
    label(ctx, clamp((t - s5 - 1.4) / 0.7), c5, (RR + 18, RS + 140), (800, 1180), "SUPPORT", a=gone(t, s6 + 0.2))

    # ---- 6 thermite weld (detail B)
    detail_b(ctx, t, tl, prog(t, s6 + 0.4, 0.6) * gone(t, s7 - 0.45, 0.45))

    # ---- 8 a tram's wheels land on the rails (flange in the groove)
    c8 = tl.col(8, t)
    kw = prog(t, s8 + 0.3, 0.8)
    if kw > 0:
        dy = -80 * (1 - kw)
        wc = c8 if t < r0 else WHITE
        for cx, s in ((RL, 1), (RR, -1)):
            x0, x1 = (cx - 30, cx + 6) if s > 0 else (cx - 6, cx + 30)
            box_(ctx, x0, RS - 130 + dy, x1, RS + dy, wc, kw, fill=0.2)
            fx = cx + 8 if s > 0 else cx - 18                                   # flange runs in the groove
            box_(ctx, fx, RS + dy - 4, fx + 10, RS + 16 + dy, wc, kw, fill=0.5, w=2)
        polyline(ctx, [(RL + 6, RS - 65 + dy), (RR - 6, RS - 65 + dy)], kw, wc, 6)
    label(ctx, clamp((t - s8 - 1.2) / 0.7), c8, (RL + 12, RS + 10), (180, 600), "WHEEL FLANGE",
          a=gone(t, r0 + 0.1))
    label(ctx, clamp((t - s8 - 1.9) / 0.7), c8, (XR + 30, RS), (980, 1180), "FLUSH", anchor="r",
          a=gone(t, r0 + 0.1))
    kst = prog(t, s8 + 2.4, 0.4)
    if kst > 0 and t < r0 + 0.5:
        stamp(ctx, "QUIETER", 540, 690, kst, ORANGE, fade=prog(t, r0, 0.5))

    # ---- result
    if t >= r0:
        pt = prog(t, r0 + 0.6, 0.5)
        if pt > 0:
            ctx.set_source_rgba(*BG, 0.9 * pt); ctx.rectangle(330, 420, 420, 54); ctx.fill()
            text(ctx, "SET IN RUBBER.", 540, 460, 38, ORANGE, alpha=pt, bold=True, anchor="c")


# ---------------------------------------------------------------- 3D model (mm): a length of embedded track
def model3d():
    from engine.three_d import box, member3d
    P = []
    L = 9000                               # track length along -z
    W = 1700                               # half width of the track slab
    G = 1435 / 2 + 35                      # rail centre from the track centre line
    TOP = 600                              # road surface
    g_ = box(-3000, 3000, -300, 0, -L - 600, 600, 0, "ground"); g_.base = True; P.append(g_)
    # 1 the road left either side of the dig
    for x0, x1 in ((-W - 900, -W - 60), (W + 60, W + 900)):
        P.append(box(x0, x1, 0, TOP - 120, -L, 0, 1, "ground"))
    # 2 crushed rock base
    P.append(box(-W, W, 0, 200, -L, 0, 2, "sand"))
    # 3 reinforcement: longitudinal bars and cross bars
    for x in range(-W + 150, W - 100, 300):
        P.append(member3d((x, 260, -150), (x, 260, -L + 150), 24, 24, 3, "steel"))
    for z in range(-300, -L, -600):
        P.append(member3d((-W + 120, 284, z), (W - 120, 284, z), 24, 24, 3, "steel"))
    # 4 rails in rubber boots (two lengths per rail, joined later by a weld)
    for cx in (-G, G):
        for z0, z1 in ((0, -L / 2 + 15), (-L / 2 - 15, -L)):
            P.append(box(cx - 75, cx + 75, 400, TOP - 20, z1, z0, 4, "membrane"))
            P.append(box(cx - 45, cx + 45, TOP - 20, TOP + 10, z1, z0, 4, "steel"))
            P.append(box(cx - 12, cx + 12, TOP - 60, TOP - 20, z1, z0, 4, "steel"))
    # 5 tie bars + supports
    for z in range(-1000, -L, -2500):
        P.append(member3d((-G + 60, 480, z), (G - 60, 480, z), 40, 40, 5, "steel"))
        for cx in (-G, G):
            P.append(box(cx - 50, cx + 50, 200, 400, z - 50, z + 50, 5, "steel"))
    # 6 thermite welds at the joint
    for cx in (-G, G):
        P.append(box(cx - 75, cx + 75, 380, TOP + 20, -L / 2 - 70, -L / 2 + 70, 6, "steel"))
    # 7 the track slab, poured round the boots to the rail head
    edges = [-W, -G - 75, -G + 75, G - 75, G + 75, W]
    for i in (0, 2, 4):
        P.append(box(edges[i], edges[i + 1], 200, TOP - 10, -L, 0, 7, "concrete"))
    # 8 the road made good either side, flush with the slab
    for x0, x1 in ((-W - 900, -W), (W, W + 900)):
        P.append(box(x0, x1, TOP - 120, TOP, -L, 0, 8, "concrete"))
    cfg = {"target": (0, 900, -L / 2), "yaw": 28, "pitch": 28, "dist": 22000, "scale": 2.0,
           "cy_hook": 1090, "cy_result": 830, "cy_cover": 985, "cover_scale": 0.85}
    return P, cfg
