"""050 Lift installation: the shaft and pit, plumb lines, rail brackets and guide rails, the counterweight filled with
steel blocks, the machine and sheave at the top, the car built on the rails, ropes reeved over the sheave, landing
doors, buffers and a test run. The counterweight balances the car (commercial)."""
import math
from engine.blueprint import *

META = {
    "category": "commercial",
    "title": "LIFT INSTALLATION",
    "subtitle": "COMMERCIAL  //  TYPICAL AU METHOD",
    "dwg": "050",
    "drawing": "TRACTION LIFT",
    "section_label": "SECTION THROUGH THE LIFT SHAFT  (NTS)",
    "hook": ["THIS LIFT IS", "BALANCED BY", "A STEEL STACK."],
    "hook_sub": "HOW A LIFT IS INSTALLED",
    "cover": ["THIS LIFT IS", "BALANCED BY", "A STEEL STACK."],
    "question": "Have you ever seen inside a lift shaft? Tell us below.",
    "hook_start": 1.0,                 # frame 0: the finished shaft, the counterweight glowing at the top
    "hook_hot": [4],                   # hook callout: the counterweight
    "hook_tag": "COUNTERWEIGHT",
    "xray": [{"after_step": 4, "upto": 4, "hot": [4], "tag": "COUNTERWEIGHT"},
             {"after_step": 6, "upto": 6, "hot": [6], "tag": "LIFT CAR"}],
    "steps": [
        ("SHAFT + PIT", "The lift shaft rises with the building. A pit sits below the bottom floor."),
        ("PLUMB LINES", "Plumb lines hang down the shaft, so every rail is set dead straight."),
        ("GUIDE RAILS", "Brackets are fixed to the walls. Steel rails go up, section by section."),
        ("COUNTERWEIGHT", "The counterweight frame runs in its own rails, filled with steel blocks."),
        ("MACHINE", "At the top, the motor turns a grooved wheel, called a sheave."),
        ("LIFT CAR", "The car frame and cabin are built on the rails, at the bottom floor."),
        ("STEEL ROPES", "Ropes run from the car, over the sheave, down to the counterweight."),
        ("DOORS + TESTS", "Landing doors at every floor, buffers in the pit, then test runs."),
    ],
    "result_line": "BALANCED, NOT LIFTED.",
    "result": "The counterweight balances the car, so the motor only lifts the difference.",
}

# sound cues (engine audio.spec_cues): a clack as each steel block drops into the counterweight frame (step 4)
SFX_CUES = [(4, 1.15 + 0.32 * b, "clack") for b in range(6)]

NARRATION = {
    "hook": "This lift is balanced by a stack of steel weights, hidden in the shaft.",
    "steps": [
        "The lift shaft goes up with the building. A pit is left below the bottom floor.",
        "The installers hang plumb lines down the shaft. Every rail is set out from these lines, dead straight.",
        "Steel brackets are fixed to the walls. The guide rails go up section by section, joined end to end.",
        "The counterweight frame runs in its own rails. It is filled with steel blocks, one by one.",
        "At the top of the shaft, the machine goes in. Its motor turns a grooved wheel, called a sheave.",
        "The car frame and the cabin are built on the guide rails, down at the bottom floor.",
        "Steel ropes run from the top of the car, over the sheave, and down to the counterweight.",
        "Landing doors go in at every floor, and buffers go in the pit. Then the safety gear is tested.",
    ],
    "result": "The counterweight balances the car. So the motor only has to lift the difference.",
    "end": "Follow for more.",
}

CAPTION = """This lift is balanced by a stack of steel weights, hidden in the shaft 👇 How a passenger lift is installed.

Typical: most passenger lifts in Australian commercial buildings are traction lifts, and many are machine-room-less, with the machine at the top of the shaft. The builder delivers the shaft (a concrete core, precast or blockwork) to the lift contractor's dimensions, with a pit below the lowest floor and clear overrun space above the top floor. The lift contractor sets out from plumb lines or lasers hung down the shaft, fixes rail brackets to the walls and stands the car and counterweight guide rails section by section, joined and aligned. The counterweight frame is filled with steel or concrete filler weights, usually to balance the car plus part of its rated load, so the motor only lifts the difference. The machine and its grooved traction sheave go in at the top, the car frame, platform and cabin are built on the rails, and the steel ropes or coated belts are run from the car, over the sheave, to the counterweight. Landing doors go in at every floor and buffers in the pit, and the safety gear, overspeed governor and door locks are tested before handover.
Lifts in Australia follow AS 1735, and each state has its own registration and inspection rules. Shaft, pit and overrun sizes come from the lift supplier's drawings.
Typical only. The lift supplier's and your engineer's design governs.

#liftinstallation #elevator #commercialconstruction #buildingservices #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS): section through the shaft
X0, X1 = 64, 1016                      # drawing ends
LW = (312, 342)                        # left shaft wall (cut)
RW = (698, 728)                        # right shaft wall (cut)
TOPS = (420, 438)                      # shaft roof slab (y)
BEAM = (442, 454)                      # machine beam (y)
FLOORS = [1080, 960, 840, 720]         # G, L1, L2, L3 floor levels (y, top of slab)
FT = 14                                # floor slab thickness
FX0 = 84                               # floor slabs run from here to the left wall
PIT = 1160                             # pit floor
PITB = 1182                            # underside of the pit slab
GL = FLOORS[0]
CAR = (366, 564)                       # car (x)
CARH = 90                              # car height
CAR_RAILS = (356, 574)
CW = (601, 669)                        # counterweight (x)
CWH = 130
CW_RAILS = (593, 677)
SHV = (550, 540, 85)                   # sheave centre and radius (car centre 465, counterweight centre 635)
ROPE_K = 1620                          # car top y + counterweight top y (the ropes' fixed length)
NFILL = 6                              # filler blocks in the counterweight

PIT_PTS = concrete_points(5001, LW[0] + 4, PIT + 3, RW[1] - 4, PITB - 3, 40)
WALL_PTS = concrete_points(5002, 0, 0, 26, 760, 60)
FLOOR_PTS = concrete_points(5003, 0, 3, 228, FT - 3, 12)
ROOF_PTS = concrete_points(5004, 0, 2, 416, 16, 20)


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


def car_floor(tl, t):
    """Car floor level (y). Parked at G until step 8's test run (up to L1 and back), then in the result it runs
    up to L3 and back to G, so the counterweight passes it the other way."""
    s8, r0, e0 = tl.s(8), tl.res0, tl.end0
    d8 = tl.step_end(8) - s8
    a = s8 + 0.45 * d8
    fr = [(a, FLOORS[0]), (a + 1.0, FLOORS[1]), (a + 1.6, FLOORS[1]), (a + 2.6, FLOORS[0]),
          (r0 + 0.2, FLOORS[0]), (r0 + 1.4, FLOORS[3])]
    return kf(t, fr) if t < r0 + 1.5 else FLOORS[3] if t < e0 else kf(t, [(e0, FLOORS[3]), (e0 + 1.0, FLOORS[0])])


def draw_concrete_rect(ctx, x0, y0, x1, y1, pts, col, a=1.0, ox=None, oy=None):
    ctx.set_source_rgba(*mix(BG, WHITE, 0.07), 0.97 * a); ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.fill()
    ctx.save(); ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.clip()
    ctx.translate(x0 if ox is None else ox, y0 if oy is None else oy)
    draw_concrete(ctx, pts, BLUE, 0.5 * a); ctx.restore()
    polyline(ctx, rect_pts(x0, y0, x1, y1), 1, col, 2.5, alpha=a)


def draw_ropes(ctx, cy_top, cw_top, col, p, a=1.0):
    """Ropes from the car's crosshead, up and over the sheave, down to the counterweight; draws on with p."""
    if p <= 0 or a <= 0: return
    cx, cy, r = SHV
    up = cy_top - cy
    arc = math.pi * r
    dn = cw_top - cy
    L = up + arc + dn
    n = L * p
    for off in (-5, 5):                                  # two ropes side by side read as a rope set
        rr = r + off * 0.6
        x0, x1 = cx - rr, cx + rr
        ctx.set_source_rgba(*col, a); ctx.set_line_width(2.2); ctx.new_path()
        ctx.move_to(x0, cy_top)
        if n <= up:
            ctx.line_to(x0, cy_top - n); ctx.stroke(); continue
        ctx.line_to(x0, cy)
        k = min(1.0, (n - up) / arc)
        ctx.arc(cx, cy, rr, math.pi, math.pi + math.pi * k)
        if n > up + arc:
            ctx.line_to(x1, cy + (n - up - arc))
        ctx.stroke()


def draw_sheave(ctx, col, a, spin):
    if a <= 0: return
    cx, cy, r = SHV
    ctx.set_source_rgba(*BG, 0.95 * a); ctx.new_path(); ctx.arc(cx, cy, r, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(3); ctx.new_path(); ctx.arc(cx, cy, r, 0, 2 * math.pi)
    ctx.stroke()
    ctx.set_line_width(1.5); ctx.new_path(); ctx.arc(cx, cy, r - 9, 0, 2 * math.pi); ctx.stroke()
    for i in range(6):                                   # spokes (turn with the ropes)
        ang = spin + i * math.pi / 3
        polyline(ctx, [(cx + 18 * math.cos(ang), cy + 18 * math.sin(ang)),
                       (cx + (r - 9) * math.cos(ang), cy + (r - 9) * math.sin(ang))], 1, col, 2, alpha=0.8 * a)
    dot(ctx, cx, cy, 14, col, a)


# ---------------------------------------------------------------- drawing
def draw_section(ctx, t, tl):
    s = [None] + [tl.s(i) for i in range(1, 9)]
    s1, s2, s3, s4, s5, s6, s7, s8 = s[1:]
    r0 = tl.res0
    k0 = prog(t, s1 - 0.3, 0.5)
    if k0 <= 0: return
    c1, c2, c3, c4 = tl.col(1, t), tl.col(2, t), tl.col(3, t), tl.col(4, t)
    c5, c6, c7, c8 = tl.col(5, t), tl.col(6, t), tl.col(7, t), tl.col(8, t)
    dim = mix(WHITE, BLUE, 0.4)
    hot = prog(t, r0 + 0.3, 0.5) * gone(t, tl.end0 - 0.6, 0.5) if t >= r0 else 0.0

    # ---- ground (both sides of the shaft) and the pit
    ctx.save(); ctx.new_path()
    ctx.rectangle(X0, GL + FT, LW[0] - X0, 1200 - GL - FT)
    ctx.rectangle(RW[1], GL, X1 - RW[1], 1200 - GL)
    ctx.rectangle(LW[0], PITB, RW[1] - LW[0], 1200 - PITB)
    ctx.clip(); earth_hatch(ctx, X0, GL, X1, 1200, BLUE, 0.26 * k0); ctx.restore()
    polyline(ctx, [(RW[1], GL), (X1, GL)], k0, dim, 2.5)
    kp = prog(t, s1 + 0.1, 0.6)
    if kp > 0:
        draw_concrete_rect(ctx, LW[0], PIT, RW[1], PITB, PIT_PTS, c1, kp, ox=0, oy=0)

    # ---- shaft walls grow up from the pit; floors and the roof slab follow
    kw = prog(t, s1 + 0.4, 1.4)
    if kw > 0:
        ytop = PIT - (PIT - TOPS[0]) * kw
        for i, (x0, x1) in enumerate((LW, RW)):
            draw_concrete_rect(ctx, x0, ytop, x1, PIT, WALL_PTS, c1, 1.0, ox=x0, oy=TOPS[0])
    for i, y in enumerate(FLOORS):
        kfl = prog(t, s1 + 0.7 + 0.3 * i, 0.5)
        if kfl > 0:
            w = (LW[0] - FX0) * kfl
            draw_concrete_rect(ctx, LW[0] - w, y, LW[0], y + FT, FLOOR_PTS, c1 if i else dim, 1.0,
                               ox=FX0, oy=y)
    kr = prog(t, s1 + 1.8, 0.5)
    if kr > 0:
        draw_concrete_rect(ctx, LW[0], TOPS[0], LW[0] + (RW[1] - LW[0]) * kr, TOPS[1], ROOF_PTS, c1, 1.0,
                           ox=LW[0], oy=TOPS[0])
    for i, y in enumerate(FLOORS):                                   # floor names beside the slabs
        ka = prog(t, s1 + 1.0 + 0.3 * i, 0.4)
        if ka > 0:
            text(ctx, ["G", "L1", "L2", "L3"][i], 100, y - 12, 24, dim, alpha=ka, bold=True)
    label(ctx, clamp((t - s1 - 1.2) / 0.7), c1, (RW[1], 700), (975, 700), "LIFT SHAFT", anchor="r",
          a=gone(t, s2 + 0.2))
    label(ctx, clamp((t - s1 - 2.4) / 0.7), c1, (660, PIT + 10), (975, 1140), "PIT", anchor="r",
          a=gone(t, s2 + 0.2))

    # ---- step 2: plumb lines down the shaft (gone once the rails are set)
    for j, x in enumerate(CAR_RAILS + CW_RAILS):
        kl = prog(t, s2 + 0.3 + 0.25 * j, 1.0) * gone(t, s4, 0.5)
        if kl > 0:
            yb = TOPS[1] + 10 + (PIT - 30 - TOPS[1] - 10) * kl
            polyline(ctx, [(x + 7, TOPS[1] + 4), (x + 7, yb)], 1, c2, 1.5, alpha=kl, dash=[8, 6])
            fill_poly(ctx, [(x + 1, yb), (x + 13, yb), (x + 7, yb + 14)], c2, kl)
    label(ctx, clamp((t - s2 - 1.4) / 0.7), c2, (CW_RAILS[1] + 7, 520), (975, 520), "PLUMB LINES", anchor="r",
          a=gone(t, s3 + 0.2))

    # ---- step 3: brackets on the walls, then the rails stood up in sections, joined end to end
    cr = c3 if t < r0 else dim
    nb = 6
    for b in range(nb):
        kb = prog(t, s3 + 0.2 + 0.12 * b, 0.3)
        if kb <= 0: continue
        y = PIT - 60 - b * (PIT - 60 - TOPS[1] - 40) / (nb - 1)
        polyline(ctx, [(LW[1], y), (CAR_RAILS[0] + 4, y)], kb, cr, 4)                   # left wall -> car rail
        polyline(ctx, [(RW[0], y), (CW_RAILS[1] - 4, y)], kb, cr, 4)                    # right wall -> CW rail
        polyline(ctx, [(CAR_RAILS[1] - 4, y), (CW_RAILS[0] + 4, y)], kb, cr, 3)         # shared bracket
    nsec = 4
    for j, x in enumerate(CAR_RAILS + CW_RAILS):
        for k in range(nsec):
            ks = prog(t, s3 + 1.0 + 0.35 * k + 0.06 * j, 0.35)
            if ks <= 0: continue
            ya = PIT - k * (PIT - TOPS[1] - 14) / nsec
            yb = ya - (PIT - TOPS[1] - 14) / nsec
            yy = ya - (ya - yb) * ks
            polyline(ctx, [(x, ya), (x, yy)], 1, cr, 5)
            if ks >= 1 and k < nsec - 1:
                polyline(ctx, [(x - 6, yb), (x + 6, yb)], 1, cr, 3)                     # joint plate
    label(ctx, clamp((t - s3 - 1.0) / 0.7), c3, (CW_RAILS[1] - 4, PIT - 60 - 2 * (PIT - 60 - TOPS[1] - 40) / 5),
          (975, 840), "RAIL BRACKETS", anchor="r", a=gone(t, s4 + 0.2))
    label(ctx, clamp((t - s3 - 2.4) / 0.7), c3, (CW_RAILS[0], 990), (975, 980), "GUIDE RAILS", anchor="r",
          a=gone(t, s4 + 0.2))

    # ---- car position (parked at G, test run in step 8, runs in the result) and the counterweight opposite
    yf = car_floor(tl, t)
    car_top = yf - CARH
    cw_top = ROPE_K - car_top

    # ---- step 4: counterweight frame at the top of its rails, filled block by block
    kc = prog(t, s4 + 0.2, 0.5)
    if kc > 0:
        cc = mix(c4 if t < r0 else dim, ORANGE, hot)
        ctx.set_source_rgba(*BG, 0.95 * kc); ctx.rectangle(CW[0], cw_top, CW[1] - CW[0], CWH); ctx.fill()
        polyline(ctx, rect_pts(CW[0], cw_top, CW[1], cw_top + CWH), 1, cc, 3, alpha=kc)
        bh = (CWH - 16) / NFILL
        for b in range(NFILL):
            kb = prog(t, s4 + 0.9 + 0.32 * b, 0.25)
            if kb <= 0: continue
            yb = cw_top + CWH - 8 - (b + 1) * bh
            drop = 40 * (1 - kb)
            ctx.set_source_rgba(*mix(BG, cc, 0.35), 0.95 * kb)
            ctx.rectangle(CW[0] + 6, yb - drop + 1, CW[1] - CW[0] - 12, bh - 2); ctx.fill()
            polyline(ctx, rect_pts(CW[0] + 6, yb - drop + 1, CW[1] - 6, yb - drop + bh - 1), 1, cc, 1.5,
                     alpha=kb)
        dot(ctx, (CW[0] + CW[1]) / 2, cw_top - 4, 5, cc, kc)                            # rope hitch
    label(ctx, clamp((t - s4 - 0.5) / 0.7), c4, (CW[1], cw_top + 20), (975, cw_top + 20), "COUNTERWEIGHT",
          anchor="r", a=gone(t, s5 + 0.2))
    label(ctx, clamp((t - s4 - 1.6) / 0.7), c4, (CW[1] - 6, cw_top + 95), (975, cw_top + 100), "STEEL BLOCKS",
          anchor="r", a=gone(t, s5 + 0.2))

    # ---- step 5: machine beam, motor and sheave at the top
    km = prog(t, s5 + 0.2, 0.6)
    if km > 0:
        cm = c5 if t < r0 else dim
        ctx.set_source_rgba(*mix(BG, cm, 0.2), 0.95 * km); ctx.rectangle(LW[1], BEAM[0], RW[0] - LW[1], BEAM[1] - BEAM[0])
        ctx.fill(); polyline(ctx, rect_pts(LW[1], BEAM[0], RW[0], BEAM[1]), 1, cm, 2.5, alpha=km)
        ctx.set_source_rgba(*mix(BG, cm, 0.15), 0.95 * km)
        ctx.rectangle(SHV[0] - 40, BEAM[1], 80, 40); ctx.fill()
        polyline(ctx, rect_pts(SHV[0] - 40, BEAM[1], SHV[0] + 40, BEAM[1] + 40), 1, cm, 2, alpha=km)
        spin = (car_top - (FLOORS[0] - CARH)) / SHV[2]
        draw_sheave(ctx, cm, prog(t, s5 + 0.6, 0.5), spin)
    label(ctx, clamp((t - s5 - 1.0) / 0.7), c5, (SHV[0] + 40, BEAM[1] + 20), (975, 470), "MACHINE", anchor="r",
          a=gone(t, s6 + 0.2))
    label(ctx, clamp((t - s5 - 2.4) / 0.7), c5, (SHV[0] - SHV[2] + 6, SHV[1] + 20), (150, 560), "SHEAVE",
          a=gone(t, s6 + 0.2))

    # ---- step 6: the car frame, then the cabin, built at the bottom floor
    kf_ = prog(t, s6 + 0.2, 0.6)
    if kf_ > 0:
        ccar = mix(c6 if t < r0 else dim, ORANGE, hot)
        # frame (sling): stiles beside the cabin, crosshead on top, plank underneath
        polyline(ctx, [(CAR[0] + 2, yf + 8), (CAR[0] + 2, car_top - 10), (CAR[1] - 2, car_top - 10),
                       (CAR[1] - 2, yf + 8)], kf_, ccar, 3.5)
        polyline(ctx, [(CAR[0] - 2, yf + 8), (CAR[1] + 2, yf + 8)], kf_, ccar, 4)
        for x in (CAR_RAILS[0], CAR_RAILS[1]):                                          # guide shoes on the rails
            for y in (car_top - 10, yf + 4):
                ctx.set_source_rgba(*ccar, kf_); ctx.rectangle(x - 6, y - 5, 12, 10); ctx.fill()
        kcab = prog(t, s6 + 0.9, 0.6)
        if kcab > 0:
            ctx.set_source_rgba(*mix(BG, ccar, 0.18), 0.95 * kcab)
            ctx.rectangle(CAR[0] + 12, car_top, CAR[1] - CAR[0] - 24, CARH); ctx.fill()
            polyline(ctx, rect_pts(CAR[0] + 12, car_top, CAR[1] - 12, yf), 1, ccar, 2.5, alpha=kcab)
            polyline(ctx, [(465, car_top + 8), (465, yf - 4)], 1, ccar, 1.5, alpha=0.6 * kcab)  # car doors
        dot(ctx, 465, car_top - 14, 5, ccar, kf_)                                       # rope hitch
    label(ctx, clamp((t - s6 - 0.7) / 0.7), c6, (CAR[0] + 2, yf - 60), (100, 1030), "CAR FRAME",
          a=gone(t, s7 + 0.2))
    label(ctx, clamp((t - s6 - 1.5) / 0.7), c6, (CAR[1] - 30, yf - 50), (975, 1030), "CABIN", anchor="r",
          a=gone(t, s7 + 0.2))

    # ---- step 7: ropes from the crosshead, over the sheave, down to the counterweight
    kro = prog(t, s7 + 0.3, 2.2)
    if kro > 0:
        draw_ropes(ctx, car_top - 14, cw_top - 4, c7 if t < r0 else dim, kro)
    label(ctx, clamp((t - s7 - 1.0) / 0.7), c7, (SHV[0] - SHV[2], 760), (100, 780), "STEEL ROPES",
          a=gone(t, s8 + 0.2))
    if s7 + 2.6 <= t < s8:                                           # opposite arrows: car up, counterweight down
        aa = prog(t, s7 + 2.6, 0.3) * gone(t, s8 - 0.3, 0.3)
        for x, up in ((CAR[1] + 14, True), (CW[1] + 14, False)):
            y0, y1 = (700, 600) if up else (640, 740)
            polyline(ctx, [(x, y0), (x, y1 + (12 if up else -12))], 1, c7, 3, alpha=aa)
            fill_poly(ctx, [(x, y1), (x - 9, y1 + (14 if up else -14)), (x + 9, y1 + (14 if up else -14))], c7, aa)

    # ---- step 8: landing doors at every floor (seen through the front), buffers in the pit, test run
    for i, y in enumerate(FLOORS):
        kd = prog(t, s8 + 0.2 + 0.2 * i, 0.4)
        if kd <= 0: continue
        cd = c8 if t < r0 else dim
        polyline(ctx, rect_pts(CAR[0] + 18, y - CARH + 6, CAR[1] - 18, y), kd, cd, 2, alpha=0.75, dash=[7, 5])
        polyline(ctx, [(465, y - CARH + 6), (465, y)], kd, cd, 1.5, alpha=0.6, dash=[7, 5])
    for x in (415, 515, 635):                                         # spring buffers on the pit floor
        kbuf = prog(t, s8 + 1.0 + 0.15 * (x > 600), 0.4)
        if kbuf <= 0: continue
        cb = c8 if t < r0 else dim
        h = 30 * kbuf
        pts = [(x, PIT)]
        for z in range(7):
            pts.append((x + (8 if z % 2 == 0 else -8), PIT - (z + 0.5) * h / 7))
        pts.append((x, PIT - h))
        polyline(ctx, pts, 1, cb, 2)
        polyline(ctx, [(x - 10, PIT - h), (x + 10, PIT - h)], 1, cb, 3)
    label(ctx, clamp((t - s8 - 0.5) / 0.7), c8, (CAR[0] + 30, FLOORS[2] - 40), (100, 790), "LANDING DOORS",
          a=gone(t, r0 + 0.1))
    label(ctx, clamp((t - s8 - 1.5) / 0.7), c8, (642, PIT - 20), (975, 1140), "BUFFERS", anchor="r",
          a=gone(t, r0 + 0.1))

    # ---- result: car and counterweight named as they pass, the punchline under the drawing
    if t >= r0:
        ka = prog(t, r0 + 0.3, 0.5) * gone(t, tl.end0 - 0.6, 0.5)
        if ka > 0:
            ctx.set_source_rgba(*BG, 0.88 * ka); ctx.rectangle(408, car_top + 28, 114, 34); ctx.fill()
            text(ctx, "CAR", 465, car_top + 55, 28, ORANGE, alpha=ka, bold=True, anchor="c", spacing=3)
            label(ctx, ka, ORANGE, (CW[1], cw_top + CWH / 2), (975, cw_top + CWH / 2), "COUNTERWEIGHT", anchor="r")
        pt = prog(t, r0 + 0.6, 0.5)
        if pt > 0:
            ctx.set_source_rgba(*BG, 0.9 * pt); ctx.rectangle(220, 1124, 640, 54); ctx.fill()
            text(ctx, "BALANCED, NOT LIFTED.", 540, 1163, 36, ORANGE, alpha=pt, bold=True, anchor="c")


# ---------------------------------------------------------------- 3D model (mm)
def model3d():
    """A lift shaft cut open at the front, inside a four-level building: floor plates either side on columns, the
    car and counterweight rails, the counterweight up top, the machine and its sheave under the roof slab, the car at
    the bottom floor, ropes over the sheave, and door frames at every floor."""
    from engine.three_d import box, pipe
    IX, BZ, FZ, T = 2000, -1500, 1400, 250       # shaft inner half-width, back face, open front, wall thickness
    HF = 3200                                    # floor to floor
    TOP = 4 * HF + 1400                          # underside of the shaft roof
    CXC, WXC = -800, 1250                        # car centre, counterweight centre (x)
    SX, SY = (CXC + WXC) / 2, TOP - 1500         # sheave centre
    SR = (WXC - CXC) / 2
    parts = []
    g_ = box(-10000, 5500, -250, 0, -6500, 4500, 0, "ground"); g_.base = True; parts.append(g_)
    # shaft: back and side walls (the front is cut away), roof slab
    parts.append(box(-IX - T, IX + T, 0, TOP + 300, BZ - T, BZ, 1, "concrete"))
    parts.append(box(-IX - T, -IX, 0, TOP + 300, BZ, FZ, 1, "concrete"))
    parts.append(box(IX, IX + T, 0, TOP + 300, BZ, FZ, 1, "concrete"))
    parts.append(box(-IX - T, IX + T, TOP, TOP + 300, BZ - T, FZ, 1, "concrete"))
    # floor plates (L1-L3) on columns, on the lobby side of the shaft
    for i in range(1, 4):
        y = i * HF
        parts.append(box(-8500, -IX - T, y - 250, y, -5500, FZ, 1, "concrete"))
        for z in (-5000, 900):
            parts.append(box(-8220, -7780, y - HF, y - 250, z - 220, z + 220, 1, "concrete"))
    # guide rails: car rails either side of the car, counterweight rails either side of it
    for x in (CXC - 1080, CXC + 1080, WXC - 610, WXC + 610):
        parts.append(box(x - 60, x + 60, 0, TOP - 600, -60, 60, 3, "steel"))
    # counterweight near the top (the car is at the bottom)
    cw0, cw1 = TOP - 6200, TOP - 2900
    parts.append(box(WXC - 550, WXC + 550, cw0, cw1, -450, 450, 4, "steel"))
    # machine beam, motor and sheave under the roof slab
    parts.append(box(-IX, IX, TOP - 450, TOP, -450, 450, 5, "steel"))
    parts.append(box(SX - 500, SX + 500, SY - 500, TOP - 450, -1350, -560, 5, "steel"))
    parts += pipe((SX, SY, -560), (SX, SY, 420), SR, 5, "steel", sides=20)
    # the car at the bottom floor: platform, cabin, crosshead
    parts.append(box(CXC - 1000, CXC + 1000, 0, 150, -1100, 1100, 6, "steel"))
    parts.append(box(CXC - 1000, CXC + 1000, 150, 2600, -1100, 1100, 6, "board"))
    parts.append(box(CXC - 1060, CXC + 1060, 2600, 2800, -180, 180, 6, "steel"))
    # ropes: up from the crosshead and down to the counterweight, either side of the sheave
    for dz in (-150, 150):
        parts += pipe((CXC, 2800, dz), (CXC, SY, dz), 50, 7, "steel", sides=6)
        parts += pipe((WXC, cw1, dz), (WXC, SY, dz), 50, 7, "steel", sides=6)
    # landing door frames at every floor (jambs and head only, so the car stays in view)
    for i in range(4):
        y = i * HF
        for x in (CXC - 1000, CXC + 1000):
            parts.append(box(x - 60, x + 60, y, y + 2300, FZ - 120, FZ, 8, "steel"))
        parts.append(box(CXC - 1060, CXC + 1060, y + 2300, y + 2420, FZ - 120, FZ, 8, "steel"))
    cfg = {"target": (-1500, 7200, 0), "yaw": -12, "pitch": 10, "dist": 60000, "scale": 2.7,
           "cy_hook": 1080, "cy_result": 830, "cy_cover": 985, "cover_scale": 0.85}
    return parts, cfg
