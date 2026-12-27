"""049 Jump form core: raft + starters, first lifts poured from the ground with anchors cast in, the climbing form
hung on the anchors, steel fixed and the lift poured, forms back, jacked up a lift, repeat, floors follow (structural)."""
import math
from engine.blueprint import *

META = {
    "category": "structural",
    "title": "JUMP FORM CORE",
    "subtitle": "STRUCTURAL  //  TYPICAL AU METHOD",
    "dwg": "049",
    "drawing": "JUMP FORM CORE",
    "section_label": "SECTION THROUGH THE CORE  (NTS)",
    "hook": ["THIS CORE WENT", "UP BEFORE", "THE FLOORS."],
    "hook_sub": "HOW A CONCRETE CORE CLIMBS",
    "cover": ["THIS CORE WENT", "UP BEFORE", "THE FLOORS."],
    "question": "Ever watched a core like this climb your city skyline? Tell us below.",
    "hook_start": 1.0,                 # frame 0: the finished core with the form on top, three floors below
    "hook_hot": [2, 4, 5, 6],          # hook callout: the core walls (every lift)
    "hook_tag": "CONCRETE CORE",
    "xray": [{"after_step": 2, "upto": 2, "hot": [2], "tag": "FIRST LIFTS"},
             {"after_step": 7, "upto": 7, "hot": [7], "tag": "CLIMBING FORM"}],
    "steps": [
        ("CORE BASE", "The core starts on a thick concrete base, with wall bars sticking up."),
        ("FIRST LIFTS", "The first lifts are poured from the ground, with anchors cast in."),
        ("CLIMBING FORM", "A crane lifts the climbing form on. It hangs on the anchors."),
        ("STEEL + POUR", "Steel is fixed from the top deck. The forms close and the lift is poured."),
        ("FORMS BACK", "Once the concrete is strong enough, the forms pull back off the wall."),
        ("JACKED UP", "Hydraulic jacks climb the whole rig up to the next anchors."),
        ("REPEAT", "Fix the steel, pour, pull back, climb. The core rises lift by lift."),
        ("FLOORS FOLLOW", "The floor slabs follow below, tied into bars cast in the core."),
    ],
    "result_line": "CORE FIRST, FLOORS AFTER.",
    "result": "The core carries the lifts, stairs and wind, so it goes up first.",
}

NARRATION = {
    "hook": "This concrete core went up before any of the floors around it.",
    "steps": [
        "The core starts on a thick concrete base. Wall bars stick up out of it, ready for the walls.",
        "The first lifts of wall are formed and poured from the ground. Steel anchors are cast into the concrete.",
        "Then a crane lifts the climbing form on. It hangs on those anchors, and wraps right around the core.",
        "Steel is fixed from the top deck. The forms close against the bars, and the next lift is poured.",
        "Once the concrete is strong enough, the forms are pulled back off the wall.",
        "Hydraulic jacks then climb the whole rig up the wall, to the next set of anchors.",
        "Then the cycle repeats. Fix the steel, pour, pull back, and climb. Lift after lift.",
        "Down below, the floor slabs follow. Bars cast into the core walls tie each floor to it.",
    ],
    "result": "The core carries the lifts, the stairs and the wind loads. So it goes up first, and the floors follow.",
    "end": "Follow for more.",
}

CAPTION = """This concrete core went up before the floors around it 👇 How a jump form core climbs.

Typical: in many Australian high-rise buildings the concrete core (the walls around the lifts, stairs and services) is built ahead of the floors with a jump form or self-climbing form. The core sits on a thick raft or pile cap with starter bars cast in. The first lifts of wall are formed conventionally from the ground, with climbing anchors (cast-in cones or bolts) set in the walls. The climbing form is then lifted on by crane and hung from those anchors. It is a system of wall forms and working decks that wraps the core: a top deck for fixing reinforcement, a main deck at the base of the forms, and hanging decks below for finishing the wall and recovering the anchors. Each cycle the reinforcement is fixed, the forms close and the lift is poured. Once the concrete reaches the strength set by the engineer and the formwork supplier, the forms are pulled back and the whole system climbs to the next anchors, on hydraulic jacks (self-climbing) or by crane. Cast-in couplers, pull-out bars or set-downs are left in the walls so the floor slabs can be connected as they follow below. The core usually braces the building against wind as well as carrying the lifts and stairs.
Lift heights, cycle times, anchor positions and stripping strengths come from the engineer's design and the formwork supplier's engineering.
Typical only. Your engineer's design governs.

#jumpform #concretecore #highrise #structuralengineering #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS): section through the core
X0, X1 = 64, 1016                      # drawing ends
GL = 1110                              # ground = top of the raft
RX0, RX1, RB = 240, 840, 1176          # raft
LW = (400, 440)                        # left core wall (cut)
RW = (640, 680)                        # right core wall (cut)
H = 100                                # one lift (about a floor)
NLIFT = 6
FT = 16                                # floor slab thickness
FX0, FX1 = 92, 988                     # floor slab ends
COLS = (128, 952)                      # columns under the floor edges


def top(k):
    """Top of lift k (1..6)."""
    return GL - k * H


RAFT_PTS = concrete_points(4901, RX0 + 4, GL + 4, RX1 - 4, RB - 4, 70)
WALL_PTS = [concrete_points(4910 + k, 0, 4, 36, H - 4, 9) for k in range(NLIFT * 2)]
FLOOR_PTS = concrete_points(4930, 0, 3, 300, FT - 3, 14)


def fill_poly(ctx, pts, col, alpha):
    ctx.set_source_rgba(*col, alpha); ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.fill()


def kf(t, frames):
    """Eased value through keyframes [(t0, v0), (t1, v1), ...] (held before the first and after the last)."""
    if t <= frames[0][0]: return frames[0][1]
    for (ta, va), (tb, vb) in zip(frames, frames[1:]):
        if t <= tb:
            return va + (vb - va) * (ease((t - ta) / (tb - ta)) if tb > ta else 1.0)
    return frames[-1][1]


def arrow_up(ctx, x, y0, y1, col, a):
    if a <= 0: return
    polyline(ctx, [(x, y0), (x, y1 + 12)], 1, col, 4, alpha=a)
    fill_poly(ctx, [(x, y1), (x - 12, y1 + 18), (x + 12, y1 + 18)], col, a)


class Plan:
    """Every moving thing in the section, worked out once per frame from the step times."""
    def __init__(self, tl, t):
        s = [None] + [tl.s(i) for i in range(1, 9)]
        self.s = s
        d7 = tl.step_end(7) - s[7]
        u = lambda x: s[7] + x * d7 / 5.4       # step 7's cycle is laid out on a 5.4s grid and scaled to fit
        self.u = u
        # lift k: (bars grow, pour start, pour length, step it belongs to)
        self.lifts = {
            1: (s[2] + 0.2, s[2] + 0.5, 1.0, 2),
            2: (s[2] + 1.4, s[2] + 1.7, 1.0, 2),
            3: (s[4] + 0.3, s[4] + 2.1, 1.5, 4),
            4: (u(0.2), u(0.9), 0.6, 7),
            5: (u(2.4), u(2.85), 0.5, 7),
            6: (u(4.1), u(4.55), 0.6, 7),
        }
        # the climbing form: pour level (top of the lift it forms), drop-in, forms open (1) / closed (0)
        self.yt = kf(t, [(s[6] + 0.5, top(3)), (s[6] + 2.1, top(4)),
                         (u(1.8), top(4)), (u(2.35), top(5)), (u(3.6), top(5)), (u(4.05), top(6))])
        self.drop = 1 - prog(t, s[3] + 0.2, 1.5)
        self.back = kf(t, [(s[4] + 1.2, 1), (s[4] + 1.8, 0), (s[5] + 0.4, 0), (s[5] + 1.2, 1),
                           (u(0.6), 1), (u(0.85), 0), (u(1.5), 0), (u(1.75), 1),
                           (u(2.6), 1), (u(2.8), 0), (u(3.35), 0), (u(3.55), 1),
                           (u(4.3), 1), (u(4.5), 0)])
        self.rig_a = prog(t, s[3] + 0.1, 0.4)

    def fill(self, k, t):
        _, p0, d, _ = self.lifts[k]
        return clamp((t - p0) / d)

    def bars(self, k, t):
        b0 = self.lifts[k][0]
        return prog(t, b0, 0.5)


def draw_wall_lift(ctx, x0, x1, k, f, col, pts, a=1.0):
    """One lift of one wall, filled with concrete from the bottom up to f (0..1); outline once it's poured."""
    yb, yt = top(k - 1), top(k)
    if f <= 0: return
    yf = yb - (yb - yt) * f
    ctx.set_source_rgba(*mix(BG, WHITE, 0.07), 0.97 * a); ctx.rectangle(x0, yf, x1 - x0, yb - yf); ctx.fill()
    ctx.save(); ctx.rectangle(x0, yf, x1 - x0, yb - yf); ctx.clip(); ctx.translate(x0, yt)
    draw_concrete(ctx, pts, BLUE, 0.55 * a); ctx.restore()
    polyline(ctx, [(x0, yb), (x0, yf), (x1, yf), (x1, yb)], 1, col, 2.5, alpha=a)


def draw_rig(ctx, yt, back, col, a, jack=0.0):
    """The climbing form set to pour the lift whose top is yt: wall forms on both faces of both walls (open by
    `back`), top deck, main deck, hanging deck, climbing rails, brackets on the anchors one lift down, jacks."""
    if a <= 0: return
    off = 18 * back
    dk = mix(BG, col, 0.25)
    # wall forms (8px panels) on all four faces
    for x0, x1 in ((LW[0] - 8 - off, LW[0] - off), (LW[1] + off, LW[1] + 8 + off),
                   (RW[0] - 8 - off, RW[0] - off), (RW[1] + off, RW[1] + 8 + off)):
        ctx.set_source_rgba(*dk, 0.95 * a); ctx.rectangle(x0, yt - 6, x1 - x0, H + 6); ctx.fill()
        polyline(ctx, rect_pts(x0, yt - 6, x1, yt + H), 1, col, 2, alpha=a)
    # climbing rails (outside the forms) and the screens at the deck ends
    yb = yt + 2 * H - 10
    for x in (356, 724):
        polyline(ctx, [(x, yt - 24), (x, yb)], 1, col, 4, alpha=a)
    for x in (300, 780):
        polyline(ctx, [(x, yt - 60), (x, yb)], 1, col, 2, alpha=0.8 * a, dash=[6, 5])
    # decks: top (steel fixing), main (base of the forms), hanging (finishing, anchors)
    polyline(ctx, [(296, yt - 24), (784, yt - 24)], 1, col, 4, alpha=a)
    for x in (300, 780):
        polyline(ctx, [(x, yt - 24), (x, yt - 60)], 1, col, 3, alpha=a)
    polyline(ctx, [(300, yt - 60), (372, yt - 60)], 1, col, 2.5, alpha=a)
    polyline(ctx, [(708, yt - 60), (780, yt - 60)], 1, col, 2.5, alpha=a)
    ym = yt + H + 4
    for xa, xb in ((296, LW[0] - 26), (RW[1] + 26, 784), (LW[1] + 26, RW[0] - 26)):
        polyline(ctx, [(xa, ym), (xb, ym)], 1, col, 4, alpha=a)
    for xa, xb in ((304, LW[0] - 4), (RW[1] + 4, 776)):
        polyline(ctx, [(xa, yb), (xb, yb)], 1, col, 3.5, alpha=a)
    # brackets: from the rail onto the anchor in the lift below, with a strut
    ya = yt + H + 30
    for xr, xw, s in ((356, LW[0], 1), (724, RW[1], -1)):
        polyline(ctx, [(xr, ya), (xw, ya)], 1, col, 3.5, alpha=a)
        polyline(ctx, [(xr, ym), (xr + 0 * s, ya + 34), (xw, ya + 6)], 1, col, 2, alpha=a)
        dot(ctx, xw, ya, 5, col, a)
    # jacks on the rails
    for x in (356, 724):
        jy = yt + H - 44 - 10 * jack
        ctx.set_source_rgba(*BG, 0.95 * a); ctx.rectangle(x - 9, jy, 18, 30); ctx.fill()
        polyline(ctx, rect_pts(x - 9, jy, x + 9, jy + 30), 1, col, 2.5, alpha=a)


# ---------------------------------------------------------------- drawing
def draw_section(ctx, t, tl):
    pl = Plan(tl, t)
    s1, s2, s3, s4, s5, s6, s7, s8 = pl.s[1:]
    r0 = tl.res0
    hot = prog(t, r0 + 0.3, 0.5) * gone(t, tl.end0 - 0.6, 0.5) if t >= r0 else 0.0
    k0 = prog(t, s1 - 0.3, 0.5)
    if k0 <= 0: return
    c1, c2, c3, c4 = tl.col(1, t), tl.col(2, t), tl.col(3, t), tl.col(4, t)
    c5, c6, c7, c8 = tl.col(5, t), tl.col(6, t), tl.col(7, t), tl.col(8, t)
    dim = mix(WHITE, BLUE, 0.4)

    # ---- ground and raft
    ctx.save(); ctx.new_path(); ctx.rectangle(X0, GL, X1 - X0, 1200 - GL)
    ctx.rectangle(RX1, GL, RX0 - RX1, RB - GL)                       # (reversed: the raft is cut out of the hatch)
    ctx.clip(); earth_hatch(ctx, X0, GL, X1, 1200, BLUE, 0.26 * k0); ctx.restore()
    polyline(ctx, [(X0, GL), (X1, GL)], k0, dim, 2.5)
    kr = prog(t, s1 + 0.2, 0.8)
    if kr > 0:
        ctx.save(); ctx.rectangle(RX0, GL, (RX1 - RX0) * kr, RB - GL); ctx.clip()
        ctx.set_source_rgba(*mix(BG, WHITE, 0.07), 0.97); ctx.rectangle(RX0, GL, RX1 - RX0, RB - GL); ctx.fill()
        draw_concrete(ctx, RAFT_PTS, BLUE, 0.55)
        polyline(ctx, rect_pts(RX0, GL, RX1, RB), 1, mix(c1, ORANGE, 0), 2.5)
        ctx.restore()
    # starter bars out of the raft
    ks = prog(t, s1 + 1.0, 0.7)
    for x in (LW[0] + 11, LW[1] - 11, RW[0] + 11, RW[1] - 11):
        if ks > 0:
            polyline(ctx, [(x, RB - 14), (x, RB - 14 - (RB - 14 - (GL - 30)) * ks)], 1,
                     c1 if t < s2 else dim, 2.5, alpha=1 if t < s2 + 0.5 else 0.6)
    label(ctx, clamp((t - s1 - 0.6) / 0.7), c1, (700, 1150), (930, 1150), "RAFT", anchor="r", a=gone(t, s2 + 0.2))
    label(ctx, clamp((t - s1 - 1.6) / 0.7), c1, (LW[0] + 11, GL - 26), (150, 990), "STARTER BARS", a=gone(t, s2 + 0.2))

    # ---- the core walls, lift by lift, with bars and cast-in anchors
    for k in range(1, NLIFT + 1):
        step = pl.lifts[k][3]
        kb = pl.bars(k, t)
        if kb <= 0: continue
        yb, yt = top(k - 1), top(k)
        cb = tl.col(step, t)
        fk = pl.fill(k, t)
        cl = cb if t < tl.step_end(step) + 0.6 else WHITE
        cl = mix(cl, ORANGE, hot)
        for wi, (x0, x1) in enumerate((LW, RW)):
            draw_wall_lift(ctx, x0, x1, k, fk, cl, WALL_PTS[(k - 1) * 2 + wi])
            for x in (x0 + 11, x1 - 11):                            # bars, lapping up past the lift
                y_top = yb - (yb - (yt - 26)) * kb
                polyline(ctx, [(x, yb + 20), (x, y_top)], 1, cb if fk < 1 else dim, 2.5,
                         alpha=1.0 if fk < 1 else 0.45)
        if fk >= 1:                                                 # cast-in climbing anchors near the lift's top
            ka = prog(t, pl.lifts[k][1] + pl.lifts[k][2], 0.3)
            for x in (LW[0] + 4, RW[1] - 4):
                dot(ctx, x, yt + 30, 5, cb if t < tl.step_end(step) else dim, ka)
    # step 2: the first lifts' conventional forms (gone once poured)
    for k in (1, 2):
        af = prog(t, pl.lifts[k][0], 0.3) * gone(t, pl.lifts[k][1] + 1.2, 0.3)
        if af > 0:
            for x in (LW[0] - 9, LW[1] + 1, RW[0] - 9, RW[1] + 1):
                ctx.set_source_rgba(*mix(BG, c2, 0.25), 0.9 * af); ctx.rectangle(x, top(k), 8, H); ctx.fill()
                polyline(ctx, rect_pts(x, top(k), x + 8, top(k) + H), 1, c2, 2, alpha=af)
    label(ctx, clamp((t - s2 - 1.0) / 0.7), c2, (LW[0], top(2) + 50), (150, 880), "FIRST LIFTS", a=gone(t, s3 + 0.2))
    label(ctx, clamp((t - s2 - 2.4) / 0.7), c2, (RW[1] - 4, top(2) + 30), (930, 860), "ANCHORS CAST IN", anchor="r",
          a=gone(t, s3 + 0.2))

    # ---- the climbing form (steps 3 on)
    if t >= s3:
        yt = pl.yt - 320 * pl.drop
        if t < s4: rc = c3
        elif t < s7: rc = tl.col(6, t) if t >= s6 else (c5 if t >= s5 else c4)
        else: rc = c7
        if t >= r0 or (t >= tl.step_end(7) + 0.6): rc = dim
        jack = 0.5 + 0.5 * math.sin((t - s6) * 9) if (s6 + 0.5 <= t < s6 + 2.1) else 0.0
        draw_rig(ctx, yt, pl.back, rc, pl.rig_a, jack)
    label(ctx, clamp((t - s3 - 1.6) / 0.7), c3, (300, top(3) - 40), (150, 560), "CLIMBING FORM",
          a=gone(t, s4 + 0.2))
    label(ctx, clamp((t - s3 - 2.6) / 0.7), c3, (RW[1], top(3) + H + 30), (930, 600), "HUNG ON ANCHORS", anchor="r",
          a=gone(t, s4 + 0.2))
    # step 4
    label(ctx, clamp((t - s4 - 0.6) / 0.7), c4, (LW[1] - 11, top(3) - 20), (150, 520), "STEEL FIXED",
          a=gone(t, s5 + 0.2))
    label(ctx, clamp((t - s4 - 2.6) / 0.7), c4, (RW[0] + 20, top(3) + 60), (930, 560), "LIFT POURED", anchor="r",
          a=gone(t, s5 + 0.2))
    # step 5: gap arrows at the open forms
    label(ctx, clamp((t - s5 - 1.2) / 0.7), c5, (LW[0] - 26, top(3) + 50), (150, 560), "FORMS BACK",
          a=gone(t, s6 + 0.2))
    # step 6: the rig climbs one lift; arrow up beside it
    if s6 <= t < s7:
        aa = prog(t, s6 + 0.3, 0.3) * gone(t, s6 + 2.6, 0.4)
        arrow_up(ctx, 840, top(3) + 120, top(3) - 40 - 100 * prog(t, s6 + 0.5, 1.6), tl.col(6, t), aa)
    label(ctx, clamp((t - s6 - 1.2) / 0.7), tl.col(6, t), (724, pl.yt + H - 30), (930, 560), "HYDRAULIC JACKS",
          anchor="r", a=gone(t, s7 + 0.2))
    # step 7: a lift counter
    if s7 <= t < s8 + 0.4:
        n = 4 if t < pl.u(2.4) else (5 if t < pl.u(4.1) else 6)
        an = prog(t, s7 + 0.2, 0.3) * gone(t, s8 + 0.1, 0.3)
        pop = 1 + 0.12 * (1 - prog(t, pl.lifts[n][0], 0.25))
        ctx.set_source_rgba(*BG, 0.92 * an); ctx.rectangle(820, 440, 180, 50); ctx.fill()
        polyline(ctx, rect_pts(820, 440, 1000, 490), 1, c7, 2.5, alpha=an)
        ctx.save(); ctx.translate(910, 466); ctx.scale(pop, pop)
        text(ctx, f"LIFT {n}", 0, 11, 30, c7, alpha=an, bold=True, anchor="c", spacing=2)
        ctx.restore()

    # ---- step 8: the floors follow below, tied into the core, on columns
    for i in range(3):
        kf_ = prog(t, s8 + 0.3 + 0.55 * i, 0.6)
        if kf_ <= 0: continue
        y = top(i + 1)
        cf = mix(c8 if t < r0 else dim, ORANGE, 0)
        for xa, xb in ((FX0, LW[0]), (RW[1], FX1)):
            w = (xb - xa) * kf_
            x0 = xb - w if xa == FX0 else xa
            ctx.set_source_rgba(*mix(BG, WHITE, 0.07), 0.97); ctx.rectangle(x0, y, w, FT); ctx.fill()
            ctx.save(); ctx.rectangle(x0, y, w, FT); ctx.clip(); ctx.translate(x0, y)
            draw_concrete(ctx, FLOOR_PTS, BLUE, 0.5); ctx.translate(300, 0); draw_concrete(ctx, FLOOR_PTS, BLUE, 0.5)
            ctx.restore()
            polyline(ctx, rect_pts(x0, y, x0 + w, y + FT), 1, cf, 2.5)
        kc = prog(t, s8 + 0.6 + 0.55 * i, 0.5)
        for x in COLS:                                              # columns down to the floor below
            if kc > 0:
                yb = top(i) if i > 0 else GL
                polyline(ctx, rect_pts(x - 9, y + FT, x + 9, y + FT + (yb - y - FT) * kc), 1, cf, 2.5)
        kcp = prog(t, s8 + 0.5 + 0.55 * i, 0.3)
        for x in (LW[0] + 2, RW[1] - 2):                            # couplers / pull-out bars into the walls
            if kcp > 0:
                polyline(ctx, [(x - 28 if x < 540 else x + 28, y + 8), (x + 24 if x < 540 else x - 24, y + 8)], kcp,
                         c8 if t < r0 else dim, 3)
    label(ctx, clamp((t - s8 - 1.2) / 0.7), c8, (900, top(3) + 8), (930, 760), "FLOORS FOLLOW", anchor="r",
          a=gone(t, r0 + 0.1))
    label(ctx, clamp((t - s8 - 2.2) / 0.7), c8, (RW[1] + 20, top(1) + 8), (930, 1060), "TIED INTO CORE", anchor="r",
          a=gone(t, r0 + 0.1))

    # ---- result: the core named, the punchline under the drawing
    if t >= r0:
        ka = prog(t, r0 + 0.3, 0.5) * gone(t, tl.end0 - 0.6, 0.5)
        if ka > 0:
            ctx.set_source_rgba(*BG, 0.88 * ka); ctx.rectangle(470, 840, 140, 34); ctx.fill()
            text(ctx, "CORE", 540, 867, 28, ORANGE, alpha=ka, bold=True, anchor="c", spacing=3)
        pt = prog(t, r0 + 0.6, 0.5)
        if pt > 0:
            ctx.set_source_rgba(*BG, 0.9 * pt); ctx.rectangle(220, 1124, 640, 54); ctx.fill()
            text(ctx, "CORE FIRST, FLOORS AFTER.", 540, 1163, 36, ORANGE, alpha=pt, bold=True, anchor="c")


# ---------------------------------------------------------------- 3D model (mm)
def model3d():
    """The core as a concrete tube on its raft, one ring of walls per lift, the climbing form around the top
    (decks and rails), and three floor plates on columns either side, lower down. Lifts are build orders 2-6, so the
    replay and the exploded view show the core climbing before the floors (order 8) arrive."""
    from engine.three_d import box
    LX, LZ, T = 3500, 3000, 300            # core half-sizes (outer) and wall thickness
    R0 = 600                               # top of the raft
    HL = 3000                              # lift height
    parts = []
    g_ = box(-13000, 13000, -250, 0, -8000, 8000, 0, "ground"); g_.base = True; parts.append(g_)
    parts.append(box(-5500, 5500, 0, R0, -5000, 5000, 1, "concrete"))
    order = {1: 2, 2: 2, 3: 4, 4: 5, 5: 6, 6: 6}
    for k in range(1, NLIFT + 1):
        y0, y1 = R0 + (k - 1) * HL, R0 + k * HL
        o = order[k]
        parts.append(box(-LX, LX, y0, y1, LZ - T, LZ, o, "concrete"))           # front wall
        parts.append(box(-LX, LX, y0, y1, -LZ, -LZ + T, o, "concrete"))         # back wall
        parts.append(box(-LX, -LX + T, y0, y1, -LZ + T, LZ - T, o, "concrete"))  # left wall
        parts.append(box(LX - T, LX, y0, y1, -LZ + T, LZ - T, o, "concrete"))   # right wall
    # the climbing form around the top lift: main deck ring, top deck ring, hanging deck ring, rails at the corners
    ytop = R0 + NLIFT * HL
    E = 1400                               # how far the decks stand out from the walls
    def ring(y0, y1, e):
        return [box(-LX - e, LX + e, y0, y1, LZ + 100, LZ + e, 7, "steel"),
                box(-LX - e, LX + e, y0, y1, -LZ - e, -LZ - 100, 7, "steel"),
                box(-LX - e, -LX - 100, y0, y1, -LZ - 100, LZ + 100, 7, "steel"),
                box(LX + 100, LX + e, y0, y1, -LZ - 100, LZ + 100, 7, "steel")]
    parts += ring(ytop - HL - 150, ytop - HL, E)                             # main deck
    parts += ring(ytop + 500, ytop + 650, E)                                 # top deck
    parts += ring(ytop - 2 * HL + 400, ytop - 2 * HL + 520, E - 400)         # hanging deck
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * (LX + E - 120), sz * (LZ + E - 120)
            parts.append(box(x - 70, x + 70, ytop - 2 * HL + 400, ytop + 1500, z - 70, z + 70, 7, "steel"))
    # floors either side (left and right), three levels, on columns
    for i in range(3):
        y = R0 + (i + 1) * HL
        for sx in (-1, 1):
            xa, xb = (-12000, -LX) if sx < 0 else (LX, 12000)
            parts.append(box(xa, xb, y - 250, y, -6000, 6000, 8, "concrete"))
            for z in (-5400, 0, 5400):
                cx = sx * 11400
                parts.append(box(cx - 250, cx + 250, y - HL, y - 250, z - 250, z + 250, 8, "concrete"))
    cfg = {"target": (0, 9800, 0), "yaw": -32, "pitch": 16, "dist": 60000, "scale": 1.8,
           "cy_hook": 1080, "cy_result": 830, "cy_cover": 985, "cover_scale": 0.85}
    return parts, cfg
