"""047 Underpinning: a cracked wall on a sinking footing, bays numbered, hit-and-miss pits dug to firm ground, poured,
dry packed, the next bays, the last bays, backfilled and the cracks repaired (reno)."""
import math
from engine.blueprint import *

META = {
    "category": "reno",
    "title": "UNDERPINNING",
    "subtitle": "RENOVATION  //  TYPICAL AU METHOD",
    "dwg": "047",
    "drawing": "MASS CONCRETE UNDERPINNING",
    "section_label": "ELEVATION ALONG THE FOOTING  (NTS)",
    "hook": ["THEY DUG UNDER", "THIS HOUSE", "WHILE IT STOOD."],
    "hook_sub": "HOW UNDERPINNING WORKS",
    "cover": ["THEY DUG UNDER", "THIS HOUSE", "WHILE IT STOOD."],
    "question": "Got cracks in the walls at your place? Tell us below.",
    "hook_start": 1.0,                 # frame 0: the finished wall on its row of new concrete bays
    "hook_hot": [4, 6, 7],             # hook callout: the underpinning bays
    "hook_tag": "UNDERPINNING",
    "xray": [{"after_step": 4, "upto": 4, "hot": [4], "tag": "FIRST BAYS"},
             {"after_step": 6, "upto": 6, "hot": [6], "tag": "SECOND BAYS"}],
    "steps": [
        ("CRACKED", "The footing sits on soft ground and has started to sink."),
        ("BAYS MARKED", "The footing is split into short bays, each with a number."),
        ("FIRST PITS", "Only the number 1 bays are dug, under the footing to firm ground."),
        ("POURED", "The pits are filled with concrete, stopping short of the footing."),
        ("DRY PACKED", "Once set, the gap is rammed full of a stiff, dry mortar."),
        ("BAYS 2", "The number 2 bays are dug, poured and packed. The rest hold the wall."),
        ("BAYS 3", "The number 3 bays close the last gaps along the wall."),
        ("BACKFILLED", "The pits are backfilled, and the cracks in the wall are repaired."),
    ],
    "result_line": "ONE GAP AT A TIME.",
    "result": "The wall never loses its support. Now it sits on firm ground.",
}

NARRATION = {
    "hook": "They dug under this house while it was still standing.",
    "steps": [
        "This old brick wall has cracked. Its footing sits on soft ground, and it has started to sink.",
        "An engineer designs the fix. The footing is split into short bays, and each bay gets a number.",
        "Only the number one bays are dug first. Each pit goes under the footing, down to firm ground.",
        "The pits are filled with concrete. It stops just short of the underside of the footing.",
        "Once the concrete has set, the gap is rammed full of a stiff, dry mortar.",
        "Then the number two bays are dug, poured and packed. The bays beside them hold the wall up.",
        "Last, the number three bays are done the same way, and the gaps are closed.",
        "Finally, the pits are backfilled and compacted, and the cracks in the wall are repaired.",
    ],
    "result": "One gap at a time. The wall never loses its support, and now it sits on firm ground.",
    "end": "Follow for more.",
}

CAPTION = """They dug under this house while it was still standing 👇 How underpinning works.

Typical: traditional mass concrete underpinning under an older Australian brick house that has settled, often on soft fill or reactive clay. An engineer looks at the cracking, the soil and the footings, and designs the fix. The footing is split into short bays, often around a metre long, and the bays are numbered so they are dug in a hit and miss sequence: never two side by side at once, and only a small part of the footing is unsupported at any time. Each pit is dug beside and then under the footing, down to the firm founding layer the engineer specifies, and inspected. It is filled with concrete to just below the underside of the footing. Once that has set, the gap is rammed tight with a stiff, dry sand and cement mortar (dry pack), so the footing bears on the new concrete with no gap left by shrinkage. Then the next numbered bays are done, and the next, until the whole length is underpinned. The pits are backfilled and compacted, and the cracks in the walls are repaired once the movement has stopped.
Other methods include screw piles, bored piers and resin injection. Underpinning usually needs an engineer's design and a building permit, and in Victoria work near a boundary can also involve protection work for the neighbour.
Typical only. Your engineer's design governs.

#underpinning #foundations #renovation #homereno #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS): elevation of the wall, ground cut away
WX0, WX1 = 110, 970                    # the wall's ends (break lines)
WTOP = 452                             # the wall is cut off here (break line)
GL = 720                               # ground level
FX0, FX1 = 92, 988                     # strip footing ends
FT0, FT1 = 800, 860                    # footing top / underside
PK = 878                               # top of the new concrete (the dry pack fills FT1..PK)
UB = 1112                              # underside of the underpinning (just into the firm layer)
FIRM = 1076                            # top of the firm founding layer
BOT = 1200
NB = 7
BW = (WX1 - WX0) / NB
SEQ = [1, 2, 3, 1, 2, 3, 1]            # hit and miss: pass 1, then 2, then 3
COURSE = 26                            # brick course height (px)
WIN = (612, 492, 812, 640)             # window opening
CRACK = [(612, 640), (612, 640 + 26), (586, 666), (586, 692), (556, 692), (556, 718), (530, 718), (530, 744),
         (500, 744), (500, 770), (474, 770), (474, 796)]
BAY_PTS = [concrete_points(4700 + i, WX0 + i * BW + 5, PK + 4, WX0 + (i + 1) * BW - 5, UB - 4, 34) for i in range(NB)]
FOOT_PTS = concrete_points(4710, FX0 + 4, FT0 + 4, FX1 - 4, FT1 - 4, 90)
BF_PTS = gravel(4711, WX0, GL + 4, WX1, FT0 - 4, 120)


def fill_poly(ctx, pts, col, alpha):
    ctx.set_source_rgba(*col, alpha); ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.fill()


def arrow(ctx, x, y0, y1, col, a, w=3):
    """A vertical arrow from y0 to y1 (head at y1)."""
    if a <= 0: return
    polyline(ctx, [(x, y0), (x, y1)], 1, col, w, alpha=a)
    s = 12 if y1 > y0 else -12
    fill_poly(ctx, [(x - 9, y1 - s), (x + 9, y1 - s), (x, y1)], col, a)


def bay_x(i):
    return WX0 + i * BW, WX0 + (i + 1) * BW


def bay_times(tl, i):
    """(dig start, pour start, pack start) for bay i, by its pass. Pass 1 takes steps 3, 4, 5; passes 2 and 3 do the
    whole bay inside their own step."""
    p = SEQ[i]
    if p == 1:
        return tl.s(3) + 0.3, tl.s(4) + 0.3, tl.s(5) + 0.6
    s = tl.s(6 if p == 2 else 7)
    return s + 0.1, s + 1.1, s + 2.0


# ---------------------------------------------------------------- the wall (bricks, window, the crack)
def brick_wall(ctx, k, col):
    ctx.save()
    ctx.new_path(); ctx.rectangle(WX0, WTOP, WX1 - WX0, FT0 - WTOP)
    ctx.rectangle(WIN[0], WIN[1], WIN[2] - WIN[0], WIN[3] - WIN[1]); ctx.set_fill_rule(1); ctx.clip()  # even-odd: not the window
    ctx.set_fill_rule(0)
    ctx.set_source_rgba(*mix(BG, WHITE, 0.07), k); ctx.paint()
    ctx.set_line_width(1.3); ctx.set_source_rgba(*BLUE, 0.42 * k)
    y, row = FT0, 0
    while y > WTOP:
        ctx.move_to(WX0, y); ctx.line_to(WX1, y)
        off = 0 if row % 2 else 30
        x = WX0 + off
        while x < WX1:
            ctx.move_to(x, y); ctx.line_to(x, y - COURSE); x += 60
        y -= COURSE; row += 1
    ctx.stroke()
    ctx.restore()
    polyline(ctx, [(WX0, WTOP), (WX0, FT0)], 1, col, 2.5, alpha=k)
    polyline(ctx, [(WX1, WTOP), (WX1, FT0)], 1, col, 2.5, alpha=k)
    # break line across the top
    pts, x = [], WX0
    while x <= WX1:
        pts.append((x, WTOP + (6 if int((x - WX0) / 40) % 2 else -6))); x += 40
    polyline(ctx, pts, 1, mix(WHITE, BLUE, 0.4), 2, alpha=k)
    # the window: frame, sill, glass
    polyline(ctx, rect_pts(*WIN), 1, col, 2.5, alpha=k)
    polyline(ctx, rect_pts(WIN[0] + 12, WIN[1] + 12, WIN[2] - 12, WIN[3] - 12), 1, col, 1.5, alpha=0.7 * k)
    polyline(ctx, [((WIN[0] + WIN[2]) / 2, WIN[1] + 12), ((WIN[0] + WIN[2]) / 2, WIN[3] - 12)], 1, col, 1.5,
             alpha=0.7 * k)
    fill_poly(ctx, rect_pts(WIN[0] - 10, WIN[3], WIN[2] + 10, WIN[3] + 12)[:4], mix(BG, WHITE, 0.2), 0.95 * k)
    polyline(ctx, rect_pts(WIN[0] - 10, WIN[3], WIN[2] + 10, WIN[3] + 12), 1, col, 2, alpha=k)


def crack(ctx, p, col, a, w=4):
    """The stepped crack, drawn on from the window corner down along the joints."""
    if p <= 0 or a <= 0: return
    polyline(ctx, CRACK, p, col, w, alpha=a)


# ---------------------------------------------------------------- detail A: dry pack rammed into the gap
def detail_a(ctx, t, tl, k):
    a = detail_open(ctx, k, (60, 420, 480, 690), src=(bay_x(0)[0] + BW / 2, (FT1 + PK) / 2, 30), title="DETAIL A")
    if not a: return
    s5 = tl.s(5)
    col = WHITE
    # footing above, new concrete below, the gap between
    fill_poly(ctx, rect_pts(80, 470, 460, 540)[:4], mix(BG, WHITE, 0.14), 0.95)
    draw_concrete(ctx, concrete_points(4720, 84, 474, 456, 536, 30), BLUE, 0.6)
    polyline(ctx, [(80, 540), (460, 540)], 1, col, 2.5)
    text(ctx, "FOOTING", 96, 508, 22, BLUE, bold=True, spacing=1)
    fill_poly(ctx, rect_pts(110, 586, 430, 680)[:4], mix(BG, WHITE, 0.14), 0.95)
    draw_concrete(ctx, concrete_points(4721, 114, 590, 426, 676, 30), BLUE, 0.6)
    polyline(ctx, [(110, 680), (110, 586), (430, 586), (430, 680)], 1, col, 2.5)
    text(ctx, "NEW CONCRETE", 126, 640, 22, BLUE, bold=True, spacing=1)
    # the dry pack fills the gap from the left as it is rammed in
    kp = prog(t, s5 + 1.0, 2.2)
    if kp > 0:
        xr = 110 + 320 * kp
        fill_poly(ctx, rect_pts(110, 541, xr, 585)[:4], mix(BG, ORANGE, 0.4), 0.95)
        for j in range(int(26 * kp)):
            dot(ctx, 118 + (j * 37) % 310 * kp, 552 + (j * 13) % 26, 2.5, ORANGE, 0.9)
        # the rammer bar pushing in at the packing face
        rx = min(xr, 425)
        ka = 0.5 + 0.5 * math.sin(t * 14)
        polyline(ctx, [(rx + 4 + 10 * ka, 563), (rx + 70 + 10 * ka, 563)], 1, ORANGE, 6, alpha=gone(t, s5 + 3.4, 0.4))
        for dx in (0, 1):
            fill_poly(ctx, [(rx + 2 + 10 * ka, 563), (rx + 14 + 10 * ka, 555), (rx + 14 + 10 * ka, 571)], ORANGE,
                      gone(t, s5 + 3.4, 0.4))
    text(ctx, "RAMMED TIGHT", 270, 615 + 0 * k, 22, ORANGE, alpha=prog(t, s5 + 2.4, 0.5), bold=True, anchor="c")
    detail_close(ctx, a)


# ---------------------------------------------------------------- drawing
def draw_section(ctx, t, tl):
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0
    hot = prog(t, r0 + 0.3, 0.5) * gone(t, tl.end0 - 0.6, 0.5) if t >= r0 else 0.0
    k0 = prog(t, s1 - 0.3, 0.5)
    if k0 <= 0: return

    # ---- ground: soft soil, the firm layer under it (dashed line), all hatched
    earth_hatch(ctx, 64, GL, 1016, FIRM, BLUE, 0.2 * k0)
    earth_hatch(ctx, 64, FIRM, 1016, BOT, BLUE, 0.4 * k0)
    polyline(ctx, [(64, FIRM), (1016, FIRM)], k0, mix(WHITE, BLUE, 0.3), 2, alpha=0.7, dash=[14, 8])
    polyline(ctx, [(64, GL), (1016, GL)], k0, mix(WHITE, BLUE, 0.4), 2.5)

    # ---- pits: each bay's pit is dug (ground cleared) and, at backfill, filled again
    c3 = tl.col(3, t)
    kbf = prog(t, s8 + 0.3, 1.6)                                                 # backfill (step 8)
    digs = []
    for i in range(NB):
        x0, x1 = bay_x(i)
        td, tp, tk = bay_times(tl, i)
        kd = prog(t, td, 1.0)
        digs.append(kd)
        if kd > 0:
            yb = GL + (UB - GL) * kd
            fill_poly(ctx, rect_pts(x0 + 2, GL + 1, x1 - 2, yb)[:4], BG, 0.97)
    # the wall sits behind the ground; below ground level it shows only where a pit has been dug
    brick_wall(ctx, k0, WHITE)
    for i in range(NB):
        x0, x1 = bay_x(i)
        kd = digs[i]
        yc = GL + (FT0 - GL) * clamp(kd * 2.5)                                  # undug ground still in front
        if yc < FT0:
            fill_poly(ctx, rect_pts(x0, yc, x1, FT0)[:4], BG, 0.6 * k0)
            earth_hatch(ctx, x0, yc, x1, FT0, BLUE, 0.2 * k0)
        if kbf > 0 and kd > 0:                                                   # backfill in front of the wall
            yf = FT0 - (FT0 - GL) * kbf
            fill_poly(ctx, rect_pts(x0 + 2, yf, x1 - 2, FT0)[:4], mix(BG, WHITE, 0.06), 0.9)
            ctx.save(); ctx.new_path(); ctx.rectangle(x0 + 2, yf, x1 - x0 - 4, FT0 - yf); ctx.clip()
            draw_gravel(ctx, BF_PTS, BLUE, 0.55); ctx.restore()
            polyline(ctx, [(x0 + 2, yf), (x1 - 2, yf)], 1, tl.col(8, t) if t < r0 else WHITE, 2.5)
    for i in range(NB):
        x0, x1 = bay_x(i)
        td, tp, tk = bay_times(tl, i)
        kd = digs[i]
        if kd <= 0: continue
        yb = GL + (UB - GL) * kd
        pc = (c3 if SEQ[i] == 1 else tl.col(6 if SEQ[i] == 2 else 7, t)) if t < tp + 0.6 else mix(WHITE, BLUE, 0.4)
        polyline(ctx, [(x0 + 2, GL), (x0 + 2, yb), (x1 - 2, yb), (x1 - 2, GL)], 1, pc, 2, alpha=1 - 0.6 * kbf,
                 dash=[8, 6])

    # ---- footing (concrete in elevation)
    fill_poly(ctx, rect_pts(FX0, FT0, FX1, FT1)[:4], mix(BG, WHITE, 0.14), 0.95 * k0)
    draw_concrete(ctx, FOOT_PTS, BLUE, 0.6 * k0)
    c1 = tl.col(1, t)
    polyline(ctx, rect_pts(FX0, FT0, FX1, FT1), k0, c1 if s1 <= t < s2 else WHITE, 2.5)

    # ---- 1 the crack opens, the footing settles (arrows into the soft ground)
    kc = prog(t, s1 + 0.4, 1.6)
    kfix = prog(t, s8 + 1.8, 1.0)                                                # repaired in step 8
    crack(ctx, kc, mix(c1 if t < s2 else mix(WHITE, ORANGE, 0.6), WHITE, kfix), 1 - 0.75 * kfix, w=4 - 2 * kfix)
    ka = prog(t, s1 + 1.4, 0.6) * gone(t, s2 + 0.3, 0.4)
    for x in (640, 760, 880):
        arrow(ctx, x, FT1 + 12, FT1 + 12 + 50 * ka, c1, ka)
    label(ctx, clamp((t - s1 - 1.0) / 0.7), c1, (530, 744), (150, 600), "CRACKED WALL", a=gone(t, s2 + 0.2))
    label(ctx, clamp((t - s1 - 2.0) / 0.7), c1, (760, 960), (930, 990), "SOFT GROUND", anchor="r",
          a=gone(t, s2 + 0.2))

    # ---- 2 the bays: tick marks on the footing, numbers in circles below ground level
    c2 = tl.col(2, t)
    for i in range(NB + 1):
        kt = prog(t, s2 + 0.3 + 0.12 * i, 0.3)
        if kt > 0:
            x = WX0 + i * BW
            polyline(ctx, [(x, FT0 - 14), (x, FT1 + 14)], kt, c2 if t < s3 else mix(WHITE, BLUE, 0.4), 2.5)
    for i in range(NB):
        kn = prog(t, s2 + 1.0 + 0.15 * i, 0.35)
        if kn <= 0: continue
        cx, cy = bay_x(i)[0] + BW / 2, (GL + FT0) / 2 + 2
        pas = SEQ[i]
        active = {1: (s3, s6), 2: (s6, s7), 3: (s7, s8)}[pas]
        nc = tl.col(2, t) if t < s3 else (ORANGE if active[0] <= t < active[1] else mix(WHITE, BLUE, 0.4))
        a = kn * gone(t, s8 + 0.8, 0.6)
        ctx.set_source_rgba(*BG, 0.92 * a); ctx.new_path(); ctx.arc(cx, cy, 22, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(*nc, a); ctx.set_line_width(2.5); ctx.new_path(); ctx.arc(cx, cy, 22 * (0.6 + 0.4 * kn), 0, 2 * math.pi); ctx.stroke()
        text(ctx, str(pas), cx, cy + 10, 28, nc, alpha=a, bold=True, anchor="c")
    label(ctx, clamp((t - s2 - 2.2) / 0.7), c2, (bay_x(1)[0] + BW / 2, (GL + FT0) / 2 - 22), (150, 600),
          "NUMBERED BAYS", a=gone(t, s3 + 0.2))

    # ---- the new concrete in each bay, then its dry pack
    for i in range(NB):
        x0, x1 = bay_x(i)
        td, tp, tk = bay_times(tl, i)
        pas = SEQ[i]
        cs = 4 if pas == 1 else (6 if pas == 2 else 7)
        kp = prog(t, tp, 1.0)
        if kp > 0:
            yt = UB - (UB - PK) * kp
            fill_poly(ctx, rect_pts(x0 + 5, yt, x1 - 5, UB)[:4], mix(BG, WHITE, 0.14), 0.95)
            ctx.save(); ctx.new_path(); ctx.rectangle(x0 + 5, yt, x1 - x0 - 10, UB - yt); ctx.clip()
            draw_concrete(ctx, BAY_PTS[i], BLUE, 0.6); ctx.restore()
            cc = tl.col(cs, t) if t < (s5 if pas == 1 else s8) else WHITE
            polyline(ctx, rect_pts(x0 + 5, yt, x1 - 5, UB), 1, mix(cc, ORANGE, hot), 2.5)
        kk = prog(t, tk, 0.8)
        if kk > 0:
            xr = x0 + 5 + (x1 - x0 - 10) * kk
            ck = tl.col(5 if pas == 1 else cs, t) if t < (s6 if pas == 1 else s8) else mix(WHITE, BLUE, 0.3)
            fill_poly(ctx, rect_pts(x0 + 5, FT1 + 1, xr, PK - 1)[:4], mix(BG, mix(ck, ORANGE, hot), 0.45), 0.95)
    # step 3 labels
    label(ctx, clamp((t - s3 - 1.2) / 0.7), c3, (bay_x(3)[0] + BW / 2, 1000), (930, 1150), "PIT UNDER FOOTING",
          anchor="r", a=gone(t, s4 + 0.2))
    label(ctx, clamp((t - s3 - 2.2) / 0.7), c3, (bay_x(2)[0] + BW / 2, 960), (150, 1150), "STILL SUPPORTED",
          a=gone(t, s4 + 0.2))
    kfl = prog(t, s3 + 2.6, 0.5) * gone(t, s4 + 0.2, 0.4)
    if kfl > 0:
        ctx.set_source_rgba(*BG, 0.9 * kfl); ctx.rectangle(430, FIRM + 6, 220, 34); ctx.fill()
        text(ctx, "FIRM GROUND", 540, FIRM + 32, 26, c3, alpha=kfl, bold=True, anchor="c", spacing=2)
    # step 4 labels
    c4 = tl.col(4, t)
    label(ctx, clamp((t - s4 - 1.0) / 0.7), c4, (bay_x(0)[0] + BW / 2, 1000), (150, 1150), "MASS CONCRETE",
          a=gone(t, s5 + 0.2))
    label(ctx, clamp((t - s4 - 1.6) / 0.7), c4, (bay_x(3)[1] - 10, (FT1 + PK) / 2), (930, 1150), "GAP LEFT",
          anchor="r", a=gone(t, s5 + 0.2))
    # step 5: detail A
    c5 = tl.col(5, t)
    detail_a(ctx, t, tl, prog(t, s5 + 0.3, 0.6) * gone(t, s6 - 0.45, 0.45))
    label(ctx, clamp((t - s5 - 1.6) / 0.7), c5, (bay_x(6)[0] + BW / 2, (FT1 + PK) / 2), (930, 1150), "DRY PACK",
          anchor="r", a=gone(t, s6 + 0.2))
    # step 6 / 7 labels
    c6, c7 = tl.col(6, t), tl.col(7, t)
    label(ctx, clamp((t - s6 - 0.8) / 0.7), c6, (bay_x(4)[0] + BW / 2, 1000), (930, 1150), "BAYS 2",
          anchor="r", a=gone(t, s7 + 0.2))
    label(ctx, clamp((t - s6 - 1.7) / 0.7), c6, (bay_x(0)[0] + BW / 2, 1000), (150, 1150), "HOLDING THE WALL",
          a=gone(t, s7 + 0.2))
    label(ctx, clamp((t - s7 - 1.0) / 0.7), c7, (bay_x(5)[0] + BW / 2, 960), (930, 1040), "BAYS 3",
          anchor="r", a=gone(t, s8 + 0.2))
    kd = prog(t, s7 + 2.2, 0.6) * gone(t, s8 + 0.2, 0.4)
    if kd > 0:
        dim_h(ctx, 1160, WX0, WX1, "FULL LENGTH", kd, c7)
    # step 8 labels
    c8 = tl.col(8, t)
    label(ctx, clamp((t - s8 - 1.0) / 0.7), c8, (bay_x(5)[0] + BW / 2, 760), (930, 600), "BACKFILLED",
          anchor="r", a=gone(t, r0 + 0.1))
    label(ctx, clamp((t - s8 - 2.2) / 0.7), c8, (530, 744), (150, 600), "CRACKS REPAIRED", a=gone(t, r0 + 0.1))

    # ---- result
    if t >= r0:
        pt = prog(t, r0 + 0.6, 0.5)
        if pt > 0:
            ctx.set_source_rgba(*BG, 0.9 * pt); ctx.rectangle(290, 540, 500, 54); ctx.fill()
            text(ctx, "ONE GAP AT A TIME.", 540, 580, 38, ORANGE, alpha=pt, bold=True, anchor="c")


# ---------------------------------------------------------------- 3D model (mm)
def model3d():
    """A length of old brick wall on its strip footing, the ground cut away in front so the row of new concrete bays
    under the footing shows. Each pass of bays is its own build order, so the replay and the exploded view show the
    hit and miss sequence."""
    from engine.three_d import box
    P = []
    L = 3500                               # half length of the wall
    YF0, YF1 = -700, -400                  # footing underside / top
    YP = -760                              # top of the new concrete (dry pack between)
    YU = -1900                             # underside of the underpinning
    g_ = box(-4300, 4300, -2500, -2250, -2600, 2400, 0, "ground"); g_.base = True; P.append(g_)
    # firm layer, and the soft soil behind the wall (the front is dug away)
    P.append(box(-L - 400, L + 400, -2250, YU + 300, -2200, 1600, 0, "ground"))
    P.append(box(-L - 400, L + 400, YU + 300, 0, -2200, -360, 0, "ground"))
    # 1 the footing and the brick wall (courses as stacked boxes so the coursing reads)
    P.append(box(-L - 200, L + 200, YF0, YF1, -330, 330, 1, "concrete"))
    y = YF1
    while y < 1700:
        P.append(box(-L, L, y, min(1700, y + 344), -115, 115, 1, "brick")); y += 344
    # the bays: 1 2 3 1 2 3 1
    seq, bw = [1, 2, 3, 1, 2, 3, 1], 2 * L / 7
    for i, p in enumerate(seq):
        x0, x1 = -L + i * bw + 15, -L + (i + 1) * bw - 15
        o = {1: 4, 2: 6, 3: 7}[p]
        P.append(box(x0, x1, YU, YP, -360, 360, o, "concrete"))
        P.append(box(x0, x1, YP, YF0, -330, 330, 5 if p == 1 else o, "sand"))
    cfg = {"target": (0, -600, 0), "yaw": 34, "pitch": 18, "dist": 26000, "scale": 2.6,
           "cy_hook": 1110, "cy_result": 860, "cy_cover": 985, "cover_scale": 0.85}
    return P, cfg
