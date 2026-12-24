"""046 CFA piles: working platform, auger drilled, concrete pumped down the stem, auger drawn up, spoil cleared, cage plunged, trimmed, pile cap (infrastructure)."""
import math
from engine.blueprint import *

META = {
    "category": "infrastructure",
    "title": "CFA PILES",
    "subtitle": "INFRASTRUCTURE  //  TYPICAL AU METHOD",
    "dwg": "046",
    "drawing": "CFA BORED PILE",
    "section_label": "SECTION THROUGH THE PILE  (NTS)",
    "hook": ["THIS PILE'S CAGE", "WENT IN AFTER", "THE CONCRETE."],
    "hook_sub": "HOW A CFA PILE IS BUILT",
    "cover": ["THIS PILE'S CAGE", "WENT IN AFTER", "THE CONCRETE."],
    "question": "Ever watched a piling rig at work? Tell us below.",
    "hook_start": 1.0,                 # frame 0: the trimmed pile group, cages standing up out of the piles
    "hook_hot": [6],                   # hook callout: the steel cages
    "hook_tag": "STEEL CAGE",
    "xray": {"after_step": 4, "upto": 4, "hot": [4], "tag": "CONCRETE FIRST"},
    "focus": {3: (540, 805, 1.0)},     # detail A sits in the top band
    "steps": [
        ("WORKING PLATFORM", "A firm, level crushed rock platform is built for the heavy rig."),
        ("DRILLED", "A hollow auger is screwed into the ground to full depth."),
        ("PUMPED", "Concrete is pumped down the hollow stem and out at the tip."),
        ("AUGER UP", "The auger comes up as concrete fills the hole under it."),
        ("SPOIL CLEARED", "Soil from the flights is cleared. The rig moves on."),
        ("CAGE PLUNGED", "The steel cage is pushed down into the wet concrete."),
        ("TRIMMED", "Once cured, the pile is cut down. The bars are left exposed."),
        ("PILE CAP", "A pile cap is poured over the pile. The bars lap into it."),
    ],
    "result_line": "POUR FIRST, STEEL SECOND.",
    "result": "The hole is never left open. The pile carries the load deep into the ground.",
}

NARRATION = {
    "hook": "The steel cage in this pile went in after the concrete.",
    "steps": [
        "First, a firm, level platform of crushed rock is built. A piling rig is heavy, and soft ground can tip it over.",
        "The rig screws a hollow auger into the ground, all the way to full depth.",
        "Concrete is pumped down the auger's hollow stem. It comes out at the tip.",
        "The auger is drawn up slowly, as concrete fills the hole under it.",
        "The soil that came up on the flights is cleared away. The rig moves to the next pile.",
        "Now the steel cage is lowered, and pushed down into the wet concrete.",
        "Once it has cured, the top of the pile is cut down. The bars are left sticking up.",
        "Finally, a pile cap is poured over the pile. The bars lap up into it.",
    ],
    "result": "Concrete first, steel second. The hole is never left open, and the pile carries the load deep into the ground.",
    "end": "Follow for more.",
}

CAPTION = """This pile's steel cage went in after the concrete 👇 How a CFA pile is built.

Typical: continuous flight auger (CFA) piles are common under Australian bridges, freeways, rail projects and buildings, especially in soft or wet ground. A firm working platform, usually compacted crushed rock, is built first and designed for the rig's track loads, because a heavy piling rig on soft ground can overturn. The rig screws a hollow-stem auger into the ground to the design depth. The soil stays on the flights, so the hole is never left open. Concrete is then pumped down the hollow stem and out at the tip while the auger is drawn up at a controlled rate, and the rig's instruments record depth, concrete pressure and volume. The spoil that comes up on the flights is cleared away. While the concrete is still wet, the reinforcement cage is lowered and pushed down into it, sometimes with a vibrator. Once cured, the pile head is trimmed down to the cut-off level, leaving the bars exposed to lap into the pile cap or headstock poured over it. CFA piling is quieter and causes less vibration than driven piling.
Piling in Australia is covered by AS 2159. Pile sizes, depths, reinforcement and concrete come from the geotechnical report and the engineer's design.
Typical only. Your engineer's design governs.

#piling #cfapiles #foundations #civilconstruction #infrastructure #geotechnical #australia #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS): section through ground + pile
GL = 700                               # top of the working platform
PL1 = 742                              # bottom of the platform (natural ground below)
X0, X1 = 508, 572                      # pile faces
XC = 540
TOE = 1150                             # pile toe
BOT = 1200                             # bottom of the drawing
CLIP = 410                             # top of everything drawn above ground (section label sits above it)
CO = 760                               # cut-off level (below the platform)
PIT = (420, 662, 802)                  # step 7 pit around the pile head: x0, x1, bottom
CAP = (404, 676, 650, 792)             # pile cap: x0, x1, top, bottom
CAGE = (640, 1110)                     # cage top / bottom once plunged
CAGE_X = (515, 540, 565)               # cage bars seen in elevation
PLAT_PTS = gravel(4601, 66, GL + 4, 1014, PL1 - 4, 170)
PILE_PTS = concrete_points(4602, X0 + 4, GL + 4, X1 - 4, TOE - 4, 90)
CAP_PTS = concrete_points(4603, CAP[0] + 4, CAP[2] + 4, CAP[1] - 4, CAP[3] - 4, 70)
RIG_COL = mix(WHITE, BLUE, 0.35)


def fill_poly(ctx, pts, col, alpha):
    ctx.set_source_rgba(*col, alpha); ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.fill()


def box_(ctx, x0, y0, x1, y1, col, alpha=1.0, fill=0.12, w=2.5):
    if alpha <= 0: return
    fill_poly(ctx, rect_pts(x0, y0, x1, y1)[:4], mix(BG, col, fill), 0.95 * alpha)
    polyline(ctx, rect_pts(x0, y0, x1, y1), 1, col, w, alpha=alpha)


def auger(ctx, tip, col, a, phase, soil=False):
    """The hollow-stem auger seen in elevation, from CLIP down to `tip`: a stem with slanted flights (the helix's
    front half), a cutting head at the bottom. soil=True: soil carried on the flights (dots between them)."""
    if a <= 0: return
    ctx.save(); ctx.new_path(); ctx.rectangle(0, CLIP, 2000, 2000); ctx.clip()
    top = CLIP
    fill_poly(ctx, rect_pts(X0, top, X1, tip)[:4], BG, 0.95 * a)
    box_(ctx, XC - 9, top, XC + 9, tip - 6, col, a, fill=0.2, w=2)
    pitch = 30
    y = tip - 12 - (phase % 1.0) * pitch
    while y > top:
        polyline(ctx, [(X0, y + 8), (X1, y - 8)], 1, col, 2.5, alpha=a)
        if soil and y < tip - 20:
            for dx, dy in ((-20, 6), (17, -2), (-12, -6), (22, 10)):
                dot(ctx, XC + dx, y + dy - 10, 3, mix(WHITE, BLUE, 0.45), 0.8 * a)
        y -= pitch
    for x in (X0, X0 + 16, X0 + 32, X0 + 48):                                # cutting teeth
        fill_poly(ctx, [(x, tip - 8), (x + 16, tip - 8), (x + 8, tip + 4)], col, a)
    polyline(ctx, [(X0, tip - 8), (X1, tip - 8)], 1, col, 3, alpha=a)
    ctx.restore()


def rig(ctx, dx, col, a):
    """A tracked piling rig, side on: tracks, upper body, cab, mast with the auger guide, back stay."""
    if a <= 0: return
    ctx.save(); ctx.translate(dx, 0)
    ctx.new_path(); ctx.rectangle(-dx, CLIP, 2000, 2000); ctx.clip()
    box_(ctx, 650, GL - 44, 930, GL, col, a, fill=0.18)                      # tracks
    for x in range(672, 920, 40):
        ctx.set_source_rgba(*col, 0.7 * a); ctx.new_path(); ctx.arc(x, GL - 22, 13, 0, 2 * math.pi)
        ctx.set_line_width(2); ctx.stroke()
    box_(ctx, 668, GL - 118, 906, GL - 44, col, a, fill=0.14)                # upper body
    box_(ctx, 840, GL - 168, 904, GL - 118, col, a, fill=0.1, w=2)            # cab
    polyline(ctx, [(852, GL - 160), (892, GL - 160), (892, GL - 128), (852, GL - 128), (852, GL - 160)], 1, col, 1.5,
             alpha=0.7 * a)
    box_(ctx, 590, CLIP, 614, GL - 10, col, a, fill=0.22, w=2.2)          # mast
    for y in range(CLIP + 10, GL - 20, 46):                                   # mast lacing
        polyline(ctx, [(590, y), (614, y + 23)], 1, col, 1.4, alpha=0.6 * a)
    polyline(ctx, [(700, GL - 118), (614, CLIP + 60)], 1, col, 5, alpha=a)    # back stay
    box_(ctx, 572, GL - 40, 590, GL - 20, col, a, fill=0.3, w=2)              # auger guide
    polyline(ctx, [(614, GL - 60), (668, GL - 80)], 1, col, 4, alpha=a)        # mast foot ram
    ctx.restore()


def cage(ctx, dy, col, a):
    if a <= 0: return
    ctx.save(); ctx.new_path(); ctx.rectangle(0, CLIP, 2000, 2000); ctx.clip()
    y0, y1 = CAGE[0] + dy, CAGE[1] + dy
    for x in CAGE_X:
        polyline(ctx, [(x, y0), (x, y1)], 1, col, 3, alpha=a)
    pts, y, left = [], y1 - 10, True
    while y > y0 + 70:
        pts.append((CAGE_X[0] if left else CAGE_X[-1], y)); y -= 17; left = not left
    polyline(ctx, pts, 1, col, 1.8, alpha=0.9 * a)
    ctx.restore()


# ---------------------------------------------------------------- detail A: the auger tip, concrete out the bottom
def detail_a(ctx, t, tl, k):
    a = detail_open(ctx, k, (70, 420, 440, 690), src=(XC, TOE - 30, 38), title="DETAIL A")
    if not a: return
    s3 = tl.s(3)
    text(ctx, "HOLLOW STEM", 90, 452, 22, BLUE, bold=True, spacing=1)
    col = WHITE
    # stem walls (hollow), flights either side, cutting head
    for x0, x1 in ((206, 226), (274, 294)):
        fill_poly(ctx, rect_pts(x0, 470, x1, 610)[:4], mix(BG, col, 0.2), 0.95)
        polyline(ctx, rect_pts(x0, 470, x1, 610), 1, col, 2)
    for y in (500, 548, 596):
        polyline(ctx, [(120, y + 18), (206, y - 4)], 1, col, 2.5)
        polyline(ctx, [(294, y + 4), (380, y - 18)], 1, col, 2.5)
    polyline(ctx, [(120, 620), (380, 620)], 1, col, 3)
    kc = prog(t, s3 + 0.8, 1.4)
    if kc > 0:                                                                # concrete runs down the stem...
        yb = 470 + (612 - 470) * min(1, kc * 1.4)
        fill_poly(ctx, rect_pts(228, 470, 272, yb)[:4], mix(BG, ORANGE, 0.35), 0.95)
        for j in range(4):
            yy = 470 + ((t * 120 + j * 36) % 140)
            if yy < yb - 10:
                fill_poly(ctx, [(242, yy), (258, yy), (250, yy + 12)], ORANGE, 0.9)
        kb = clamp(kc * 1.4 - 1)                                              # ...and out under the tip
        if kb > 0:
            fill_poly(ctx, [(206, 622), (294, 622), (320, 622 + 30 * kb), (180, 622 + 30 * kb)],
                      mix(BG, ORANGE, 0.35), 0.95)
            polyline(ctx, [(180, 622 + 30 * kb), (320, 622 + 30 * kb)], 1, ORANGE, 2.5)
    text(ctx, "CONCRETE OUT AT THE TIP", 90, 676, 22, ORANGE, alpha=prog(t, s3 + 2.0, 0.5), bold=True)
    detail_close(ctx, a)


# ---------------------------------------------------------------- drawing
def draw_section(ctx, t, tl):
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0
    hot = prog(t, r0 + 0.3, 0.5) * gone(t, tl.end0 - 0.6, 0.5) if t >= r0 else 0.0
    k0 = prog(t, s1 - 0.3, 0.5)
    if k0 <= 0: return

    # ---- natural ground + a firmer layer near the toe
    earth_hatch(ctx, 64, PL1, 1016, BOT, BLUE, 0.24 * k0)
    polyline(ctx, [(64, 1060), (1016, 1060)], k0, mix(WHITE, BLUE, 0.3), 1.5, alpha=0.5, dash=[12, 8])
    polyline(ctx, [(64, PL1), (1016, PL1)], k0, mix(WHITE, BLUE, 0.4), 2)

    # ---- 1 the working platform spreads across, the pile is set out
    c1 = tl.col(1, t)
    kp = prog(t, s1 + 0.2, 1.2)
    if kp > 0:
        xr = 64 + (1016 - 64) * kp
        fill_poly(ctx, rect_pts(64, GL, xr, PL1)[:4], mix(BG, WHITE, 0.1), 0.95)
        ctx.save(); ctx.new_path(); ctx.rectangle(64, GL, xr - 64, PL1 - GL); ctx.clip()
        draw_gravel(ctx, PLAT_PTS, BLUE, 0.6); ctx.restore()
        polyline(ctx, [(64, GL), (xr, GL)], 1, c1 if t < s2 else WHITE, 3)
    kpeg = prog(t, s1 + 1.5, 0.5) * gone(t, s2 + 0.6, 0.4)
    if kpeg > 0:
        polyline(ctx, [(XC, GL - 40 * kpeg), (XC, GL)], 1, c1, 4, alpha=kpeg)
        polyline(ctx, [(XC - 16, GL - 2), (XC + 16, GL - 2)], 1, c1, 3, alpha=kpeg)
    label(ctx, clamp((t - s1 - 1.0) / 0.7), c1, (300, GL + 20), (150, 620), "WORKING PLATFORM", a=gone(t, s2 + 0.2))
    label(ctx, clamp((t - s1 - 1.9) / 0.7), c1, (XC + 4, GL - 30), (930, 560), "PILE SET-OUT", anchor="r",
          a=gone(t, s2 + 0.2))

    # ---- rig: rolls in for step 2, rolls off in step 5
    c2 = tl.col(2, t)
    kin = prog(t, s2 - 0.1, 0.8)
    kout = prog(t, s5 + 1.4, 1.2)
    rig_dx = 520 * (1 - kin) + 560 * kout
    rig(ctx, rig_dx, RIG_COL, min(1, kin * 2) * (1 - kout))

    # ---- the auger: 2 down to full depth, 3 lifts a touch as the concrete starts, 4 drawn up, 5 gone
    kd = prog(t, s2 + 0.7, 2.0)
    k3 = prog(t, s3 + 2.4, 0.6)
    ku = prog(t, s4 + 0.3, 2.6)
    tip = GL + (TOE - GL) * kd - 24 * k3
    tip = tip - (tip - (CLIP - 60)) * ku if ku > 0 else tip
    a_aug = min(1, kin * 2) * gone(t, s5 + 0.2, 0.3)
    conc_top = TOE - 24 * k3                                                   # concrete fills up behind the tip
    if ku > 0: conc_top = max(GL, min(conc_top, tip + 6))
    if t >= s5 or ku >= 1: conc_top = GL
    has_conc = k3 > 0 or t >= s4

    # the pile concrete (under the auger)
    if has_conc:
        top = CO if t >= s7 + 1.6 else conc_top
        pc = tl.col(4, t) if t < s5 else WHITE
        fill_poly(ctx, rect_pts(X0, top, X1, TOE)[:4], mix(BG, WHITE, 0.14), 0.95)
        ctx.save(); ctx.new_path(); ctx.rectangle(X0, top, X1 - X0, TOE - top); ctx.clip()
        draw_concrete(ctx, PILE_PTS, BLUE, 0.6); ctx.restore()
        polyline(ctx, [(X0, top), (X0, TOE), (X1, TOE), (X1, top)], 1, pc, 2.5)
        if t >= s5: polyline(ctx, [(X0, top), (X1, top)], 1, pc, 2.5)

    if kd > 0 and a_aug > 0:
        ac = c2 if t < s3 else WHITE
        auger(ctx, tip, ac, a_aug, phase=(t - s2) * 2.2 if t < s3 + 0.4 or (s4 <= t) else 0.0,
              soil=kd > 0.2)
        # 3: concrete runs down the hollow stem (a moving dash inside the stem)
        kf = prog(t, s3 + 0.4, 1.6)
        if kf > 0 and t < s5:
            yb = CLIP + (tip - CLIP) * min(1, kf)
            fill_poly(ctx, rect_pts(XC - 5, CLIP, XC + 5, yb)[:4], ORANGE, 0.85 * a_aug)
        # the hose up the mast (concrete in, at the top)
        kh = prog(t, s3 + 0.2, 0.5) * gone(t, s5 + 0.2, 0.4)
        if kh > 0:
            polyline(ctx, [(1016, 470), (640 + rig_dx, 470), (622 + rig_dx, 452), (622 + rig_dx, CLIP)],
                      1, tl.col(3, t) if t < s4 else RIG_COL, 7, alpha=kh)
    label(ctx, clamp((t - s2 - 1.3) / 0.7), c2, (X1, 820), (930, 800), "HOLLOW AUGER", anchor="r",
          a=gone(t, s3 + 0.2))
    label(ctx, clamp((t - s2 - 2.0) / 0.7), c2, (X0 + 6, 990), (150, 960), "SOIL ON THE FLIGHTS",
          a=gone(t, s3 + 0.2))

    # ---- 3 labels + detail A (the tip)
    c3 = tl.col(3, t)
    detail_a(ctx, t, tl, prog(t, s3 + 0.3, 0.6) * gone(t, s4 - 0.45, 0.45))
    label(ctx, clamp((t - s3 - 1.0) / 0.7), c3, (XC + 5, 880), (930, 880), "DOWN THE STEM", anchor="r",
          a=gone(t, s4 + 0.2))
    label(ctx, clamp((t - s3 - 2.4) / 0.7), c3, (X1 - 6, TOE - 8), (930, 1110), "OUT AT THE TIP", anchor="r",
          a=gone(t, s4 + 0.2))

    # ---- 4 labels
    c4 = tl.col(4, t)
    label(ctx, clamp((t - s4 - 1.2) / 0.7), c4, (X1 - 4, 1090), (930, 1040), "FILLS AS IT RISES", anchor="r",
          a=gone(t, s5 + 0.2))
    label(ctx, clamp((t - s4 - 2.0) / 0.7), c4, (X0, 1000), (150, 880), "NEVER LEFT OPEN", a=gone(t, s5 + 0.2))

    # ---- 5 spoil heap beside the pile, then cleared
    c5 = tl.col(5, t)
    ksp = prog(t, s5 - 0.3, 0.6) * gone(t, s5 + 1.8, 0.6)
    if ksp > 0 and t < s6:
        hp = [(360, GL), (390, GL - 34 * ksp), (430, GL - 46 * ksp), (470, GL - 28 * ksp), (492, GL)]
        fill_poly(ctx, hp, mix(BG, WHITE, 0.12), 0.95 * min(1, ksp * 2))
        polyline(ctx, hp, 1, c5, 2.5, alpha=min(1, ksp * 2))
        draw_gravel(ctx, [(395, GL - 12, 3), (420, GL - 26, 4), (446, GL - 16, 3), (468, GL - 9, 3)], BLUE,
                    0.7 * ksp)
    label(ctx, clamp((t - s5 - 0.6) / 0.7), c5, (430, GL - 30), (150, 560), "SPOIL CLEARED", a=gone(t, s6 + 0.2))
    label(ctx, clamp((t - s5 - 2.2) / 0.7), c5, (X1 - 4, 800), (930, 800), "WET CONCRETE", anchor="r",
          a=gone(t, s6 + 0.2))

    # ---- 6 the cage comes down from above and is pushed into the wet concrete
    c6 = tl.col(6, t)
    kcg = prog(t, s6 + 0.2, 2.0)
    if kcg > 0:
        dy = -(CAGE[1] - CLIP + 20) * (1 - kcg)
        cgc = c6 if t < s7 else mix(WHITE, BLUE, 0.3)
        cgc = mix(cgc, ORANGE, hot)
        cage(ctx, dy, cgc, min(1, kcg * 3))
        if kcg < 1:                                                           # crane line from above
            polyline(ctx, [(XC, CLIP), (XC, CAGE[0] + dy)], 1, RIG_COL, 2, alpha=0.8)
    label(ctx, clamp((t - s6 - 1.6) / 0.7), c6, (CAGE_X[-1], 660), (930, 600), "STEEL CAGE", anchor="r",
          a=gone(t, s7 + 0.2))
    label(ctx, clamp((t - s6 - 2.3) / 0.7), c6, (X0 + 4, 980), (150, 940), "INTO WET CONCRETE", a=gone(t, s7 + 0.2))

    # ---- 7 a pit is dug round the head, the pile is cut down to the cut-off level
    c7 = tl.col(7, t)
    kpit = prog(t, s7 + 0.3, 0.6)
    if kpit > 0:
        x0, x1, yb = PIT
        yb_ = GL + (yb - GL) * kpit
        pit = [(x0, GL), (x0 + 24, yb_), (x1 - 24, yb_), (x1, GL)]
        fill_poly(ctx, pit, BG, 0.97)
        polyline(ctx, pit, 1, c7 if t < s8 else WHITE, 2.5)
        # the pile and cage inside the pit, drawn again over the cleared ground
        top = CO if t >= s7 + 1.6 else GL
        fill_poly(ctx, rect_pts(X0, top, X1, yb_)[:4], mix(BG, WHITE, 0.14), 0.95)
        ctx.save(); ctx.new_path(); ctx.rectangle(X0, top, X1 - X0, yb_ - top); ctx.clip()
        draw_concrete(ctx, PILE_PTS, BLUE, 0.6); ctx.restore()
        polyline(ctx, [(X0, top), (X0, yb_)], 1, WHITE, 2.5)
        polyline(ctx, [(X1, top), (X1, yb_)], 1, WHITE, 2.5)
        polyline(ctx, [(X0, top), (X1, top)], 1, c7 if t < s8 else WHITE, 2.5)
        kpiece = prog(t, s7 + 1.6, 0.6)                                       # the trimmed head drops away
        if t >= s7 + 1.6 and kpiece < 1:
            box_(ctx, X0 + 30 * kpiece, GL + 50 * kpiece, X1 + 30 * kpiece, CO + 50 * kpiece, c7, 1 - kpiece)
        cage(ctx, 0, mix(c7 if s7 + 1.6 <= t < s8 else mix(WHITE, BLUE, 0.3), ORANGE, hot), 1)
    kcut = prog(t, s7 + 1.0, 0.5) * gone(t, s8 + 0.2, 0.4)
    if kcut > 0:
        polyline(ctx, [(X0 - 40, CO), (X1 + 40, CO)], kcut, c7, 3, dash=[10, 6])
    label(ctx, clamp((t - s7 - 1.2) / 0.7), c7, (X1 + 40, CO), (930, 760), "CUT-OFF LEVEL", anchor="r",
          a=gone(t, s8 + 0.2))
    label(ctx, clamp((t - s7 - 2.2) / 0.7), c7, (CAGE_X[0], 690), (150, 620), "BARS LEFT EXPOSED",
          a=gone(t, s8 + 0.2))

    # ---- 8 the pile cap is poured over the head, bars lapped into it
    c8 = tl.col(8, t)
    kcap = prog(t, s8 + 0.3, 1.0)
    if kcap > 0:
        x0, x1, y0, y1 = CAP
        yt = y1 - (y1 - y0) * kcap
        fill_poly(ctx, rect_pts(x0, yt, x1, y1)[:4], mix(BG, WHITE, 0.12), 0.95)
        ctx.save(); ctx.new_path(); ctx.rectangle(x0, yt, x1 - x0, y1 - yt); ctx.clip()
        draw_concrete(ctx, CAP_PTS, BLUE, 0.6); ctx.restore()
        cc = c8 if t < r0 else WHITE
        polyline(ctx, rect_pts(x0, yt, x1, y1), 1, cc, 2.5)
        for x in CAGE_X:                                                      # bars inside the cap, hidden
            polyline(ctx, [(x, max(yt, CAGE[0])), (x, y1)], 1, mix(mix(WHITE, BLUE, 0.4), ORANGE, hot), 1.8,
                     alpha=0.7, dash=[6, 6])
    label(ctx, clamp((t - s8 - 1.2) / 0.7), c8, (CAP[0] + 30, 700), (150, 560), "PILE CAP", a=gone(t, r0 + 0.1))
    label(ctx, clamp((t - s8 - 2.0) / 0.7), c8, (CAGE_X[-1], 700), (930, 560), "BARS LAP IN", anchor="r",
          a=gone(t, r0 + 0.1))

    # ---- result
    if t >= r0:
        pt = prog(t, r0 + 0.6, 0.5)
        if pt > 0:
            ctx.set_source_rgba(*BG, 0.9 * pt); ctx.rectangle(220, 540, 640, 54); ctx.fill()
            text(ctx, "POUR FIRST, STEEL SECOND.", 540, 580, 38, ORANGE, alpha=pt, bold=True, anchor="c")


# ---------------------------------------------------------------- 3D model (mm)
def _round(cx, cz, r, y0, y1, order, kind, sides=12, a0=0.0, a1=2 * math.pi):
    """A round prism about a vertical axis (or the part of one between angles a0..a1), as wedges."""
    from engine.three_d import Part
    out = []
    for k in range(sides):
        b0, b1 = a0 + (a1 - a0) * k / sides, a0 + (a1 - a0) * (k + 1) / sides
        p = lambda a, rr, y: (cx + rr * math.cos(a), y, cz + rr * math.sin(a))
        v = [p(b0, 0, y0), p(b0, r, y0), p(b1, r, y0), p(b1, 0, y0),
             p(b0, 0, y1), p(b0, r, y1), p(b1, r, y1), p(b1, 0, y1)]
        out.append(Part(v, order, kind))
    return out


def model3d():
    """A block of ground cut through the front row of a group of four CFA piles: the front piles show half their
    length in the cut face, the back ones are buried. Every pile is trimmed, with its steel cage standing up out of
    the head above the working platform."""
    from engine.three_d import box, member3d
    P = []
    D = 6600                               # pile length
    R = 300                                # pile radius
    ZF = 900                               # the cut face: through the front row's centres
    g_ = box(-3400, 3400, -D - 250, -D, -2800, 2800, 0, "ground"); g_.base = True; P.append(g_)
    # the ground, cut at the front row
    P.append(box(-2600, 2600, -D, -450, -2400, ZF, 0, "ground"))
    # 1 working platform on top of it
    P.append(box(-2600, 2600, -450, 0, -2400, ZF, 1, "sand"))
    back, front = [(-1000, -900), (1000, -900)], [(-1000, ZF), (1000, ZF)]
    HEAD = -120                            # cut-off, just under the platform's top
    # 4 the piles (concrete): the back row whole, the front row cut in half by the face
    for cx, cz in back:
        P += _round(cx, cz, R, -D, HEAD, 4, "concrete")
    for cx, cz in front:
        P += _round(cx, cz, R, -D, HEAD, 4, "concrete", sides=8, a0=math.pi, a1=2 * math.pi)
    # 6 the cages: bars standing up out of each head, hoops; in the front row the cut face shows the cage inside
    def hoops(cx, cz, ys):
        for y in ys:
            for i in range(8):
                a0, a1 = 2 * math.pi * (i + 0.5) / 8, 2 * math.pi * (i + 1.5) / 8
                P.append(member3d((cx + 222 * math.cos(a0), y, cz + 222 * math.sin(a0)),
                                  (cx + 222 * math.cos(a1), y, cz + 222 * math.sin(a1)), 24, 24, 6, "steel"))
    for cx, cz in back:
        for i in range(8):
            a = 2 * math.pi * (i + 0.5) / 8
            P.append(member3d((cx + 210 * math.cos(a), -D + 300, cz + 210 * math.sin(a)),
                              (cx + 210 * math.cos(a), 900, cz + 210 * math.sin(a)), 44, 44, 6, "steel"))
        hoops(cx, cz, (250, 650))
    for cx, cz in front:
        for i in range(8):                                                    # above the head: the whole cage
            a = 2 * math.pi * (i + 0.5) / 8
            P.append(member3d((cx + 210 * math.cos(a), HEAD, cz + 210 * math.sin(a)),
                              (cx + 210 * math.cos(a), 900, cz + 210 * math.sin(a)), 44, 44, 6, "steel"))
        hoops(cx, cz, (250, 650))
        for x in (cx - 200, cx - 70, cx + 70, cx + 200):                      # in the cut face: bars in section
            P.append(member3d((x, -D + 300, ZF + 20), (x, HEAD, ZF + 20), 44, 40, 6, "steel"))
        for y in range(-D + 500, HEAD - 100, 450):                            # ...and the ties
            P.append(member3d((cx - 222, y, ZF + 16), (cx + 222, y, ZF + 16), 24, 30, 6, "steel"))
    cfg = {"target": (0, -3000, 0), "yaw": 28, "pitch": 16, "dist": 26000, "scale": 2.1,
           "cy_hook": 1110, "cy_result": 860, "cy_cover": 985, "cover_scale": 0.85}
    return P, cfg
