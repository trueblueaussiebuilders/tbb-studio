"""030 Kerb and channel: a slipformed (extruded) concrete kerb, squeezed out of a moving mould (civil)."""
import math
from engine.blueprint import *

META = {
    "category": "civil",
    "title": "KERB AND CHANNEL",
    "subtitle": "CIVIL  //  TYPICAL AU METHOD",
    "dwg": "030",
    "drawing": "KERB AND CHANNEL",
    "section_label": "SECTION THROUGH KERB  (NTS)",
    "hook": ["THIS KERB WAS", "SQUEEZED OUT", "LIKE TOOTHPASTE."],
    "hook_sub": "HOW A STREET KERB IS BUILT",
    "cover": ["THIS KERB WAS", "SQUEEZED OUT", "LIKE TOOTHPASTE."],
    "question": "Barrier kerb or roll-over kerb in your street? Tell us below.",
    "hook_start": 0.55,                # frame 0: base, string line, machine and the first kerb lengths
    "hook_hot": [4, 5, 6, 7],          # hook callout: the extruded kerb lengths
    "hook_tag": "EXTRUDED KERB",      # hook tag: names the callout parts on the model
    "focus": {3: (540, 805, 1.0), 4: (540, 805, 1.0), 5: (540, 805, 1.0), 6: (540, 805, 1.0)},  # inset spans the width
    "xray": {"after_step": 5, "upto": 7, "hot": [4, 5, 6, 7]},   # kerb out of the machine; road + backfill to come
    "steps": [
        ("SET OUT", "The kerb line is set out. A string line runs beside it at a set offset."),
        ("TRIM + BASE", "The ground is trimmed level. Crushed rock base is spread and compacted."),
        ("KERB MACHINE", "A steel mould in the kerb's shape. A sensor follows the string line."),
        ("STIFF CONCRETE", "Very stiff concrete goes into the hopper. It holds its own shape."),
        ("SQUEEZED OUT", "The machine creeps forward. The kerb comes out behind it. No formwork."),
        ("FINISH + JOINTS", "Edges are finished by hand. Joints are cut so cracks form in them."),
        ("CURE + BACKFILL", "Curing compound is sprayed on. Soil is backfilled behind the kerb."),
        ("ROAD + WATER", "The road is built up to the channel. Rain runs along it to a pit."),
    ],
    "result": "No formwork. A moving mould, and concrete stiff enough to stand up on its own.",
}

NARRATION = {
    "hook": "This kerb was squeezed out of a machine, like toothpaste.",
    "steps": [
        "First, the kerb line is set out. A string line is set up beside it, at an exact offset and height.",
        "The ground is trimmed level. Then a crushed rock base is spread and compacted.",
        "A kerb machine sits over the base. Its steel mould is the shape of the kerb. A sensor follows the string line.",
        "Very stiff concrete is fed into the hopper. It's dry enough to hold its own shape.",
        "The machine creeps forward. The kerb is squeezed out behind it. There's no formwork at all.",
        "The edges are finished by hand. Joints are cut every few metres, so any cracks form in the joints.",
        "Curing compound is sprayed on, so the concrete doesn't dry out too fast. Later, soil is backfilled behind the kerb.",
        "Finally, the road is built up to the channel. Rain runs along the channel to a drainage pit.",
    ],
    "result": "No formwork. Just a moving mould, and concrete stiff enough to stand up on its own.",
    "end": "Follow for more.",
}

CAPTION = """This kerb was squeezed out like toothpaste 👇 How kerb and channel is built.

Typical: in many new Australian streets, kerb and channel is slipformed (extruded) by a kerb machine instead of being poured into formwork. The kerb line and levels are set out by a surveyor, and a string line is set up beside the kerb at a set offset and height. The ground is trimmed and a compacted crushed rock base is placed under the kerb. The machine's steel mould is the shape of the kerb profile, and its sensors follow the string line, so the kerb comes out at the right line and level. Very stiff, low-slump concrete is fed into the hopper; it is dry enough to keep its shape as the machine creeps forward and the mould slides on. The edges are finished by hand, and contraction joints are cut or tooled at regular intervals (commonly every few metres) so shrinkage cracks form in the joints, with other joints at pits and driveways. A curing compound is sprayed on, and the kerb is backfilled behind once it has gained strength. The road pavement is then built up to the lip of the channel, and the channel carries stormwater along the street to the drainage pits.
Kerb profiles (barrier, semi-mountable, mountable), base, concrete strength and joint spacing come from the council's standard drawings and the project specification. Some kerbs are still formed and poured by hand, such as tight curves and short lengths.
Typical only. Your engineer's design and the council's standards govern.

#kerb #civilconstruction #concrete #roadconstruction #construction #engineering #australia #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS): road on the left, kerb, nature strip right
SUB = 985                             # trimmed subgrade level
KB = 930                              # underside of the kerb = top of its crushed rock base
LIP = 290                             # lip of the channel (road side)
# kerb and channel profile: lip, channel falling to the invert, battered kerb face, top, rounded back, base
K = [(LIP, 850), (520, 872), (548, 700), (626, 700), (634, 702), (640, 710), (640, KB), (LIP, KB)]
# the machine's steel mould: the profile's outside, 14px clear
MOULD = [(276, KB - 2), (276, 836), (507, 857), (536, 686), (632, 686), (654, 706), (654, KB - 2)]
HOPPER = [(470, 650), (710, 650), (630, 686), (550, 686)]
STR = (770, 690)                      # the string line (seen end-on) on its pin
PIN_X = 800
ROAD_TOP = lambda x: 836 + 14 * (x - 60) / (LIP - 60)       # asphalt surface, falling to the lip
FILL_TOP = lambda x: 710 - 12 * (x - 640) / 370              # backfill / nature strip, rising slightly to the footpath


def inside(poly, x, y):
    n, c = len(poly), False
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1): c = not c
    return c


KCONC = concrete_points(3001, LIP, 700, 640, KB, 150, inside=lambda x, y: inside(K, x, y) and inside(K, x - 5, y - 6)
                        and inside(K, x + 5, y + 5) and inside(K, x + 5, y - 6) and inside(K, x - 5, y + 5))
BASE_G = gravel(3002, 252, KB + 6, 688, SUB - 4, 70)
ROAD_POLY = [(60, 858), (LIP, 872), (LIP, KB), (250, KB), (250, SUB), (60, SUB)]
ROAD_G = gravel(3003, 62, 862, 288, SUB - 4, 70)
FILL_POLY = [(640, 710), (1010, 698), (1010, SUB), (690, SUB), (690, KB), (640, KB)]


def nat(x):
    """Natural ground before trimming (uneven, a little above the trimmed level)."""
    return 955 + 10 * math.sin(x / 70) + 6 * math.sin(x / 23 + 1)


def fill_poly(ctx, pts, col, alpha):
    ctx.set_source_rgba(*col, alpha); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.fill()


def clip_poly(ctx, pts):
    ctx.save(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.clip()


def drop(ctx, x, y, r, col, a):
    if a <= 0: return
    ctx.set_source_rgba(*col, a)
    ctx.move_to(x, y - 2.2 * r); ctx.curve_to(x + r, y - r, x + r, y + r, x, y + r)
    ctx.curve_to(x - r, y + r, x - r, y - r, x, y - 2.2 * r); ctx.fill()


def along(pts, u):
    """Point at fraction u along a polyline."""
    segs = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    target, acc = sum(segs) * clamp(u), 0
    for i, L in enumerate(segs):
        if acc + L >= target or i == len(segs) - 1:
            k = clamp((target - acc) / L) if L else 0
            return pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k
        acc += L


# ---------------------------------------------------------------- inset (top band): the machine seen along the street
IX0, IY0, IX1, IY1 = 90, 440, 990, 640
I_TOP, I_CH, I_BASE = 562, 584, 604   # kerb top, channel line, top of base (inset)
I_STR = 528
M0, M1, M2 = 330, 420, 780            # machine front x: rolls in to M1 (step 3), creeps to M2 (step 5)


def machine_x(t, tl):
    s3, s5 = tl.s(3), tl.s(5)
    return M0 + (M1 - M0) * prog(t, s3 + 0.1, 1.0) + (M2 - M1) * prog(t, s5 + 0.2, 3.2)


def inset(ctx, t, tl, a):
    if a <= 0: return
    s4, s5, s6 = tl.s(4), tl.s(5), tl.s(6)
    M = machine_x(t, tl)
    ctx.push_group()
    fill_poly(ctx, rect_pts(IX0, IY0, IX1, IY1)[:4], BG, 0.95)
    polyline(ctx, rect_pts(IX0, IY0, IX1, IY1), 1, WHITE, 2, alpha=0.7)
    text(ctx, "ALONG THE STREET", IX1 - 16, IY0 + 28, 22, BLUE, bold=True, anchor="r", spacing=1)
    # base and string line with its pins
    polyline(ctx, [(IX0 + 20, I_BASE), (IX1 - 20, I_BASE)], 1, WHITE, 2, alpha=0.8)
    draw_gravel(ctx, [(x, y, r) for x, y, r in gravel(3010, IX0 + 22, I_BASE + 5, IX1 - 22, IY1 - 8, 60)], WHITE, 0.4)
    for x in range(150, IX1 - 20, 180):
        polyline(ctx, [(x, I_STR - 6), (x, I_BASE)], 1, WHITE, 2, alpha=0.5)
    polyline(ctx, [(IX0 + 20, I_STR), (IX1 - 20, I_STR)], 1, ORANGE if t < s4 else WHITE, 2, alpha=0.9)
    # the extruded kerb behind the machine (grows as it moves)
    k0, k1 = M1 - 230, M - 230
    if k1 > k0 + 1:
        fill_poly(ctx, rect_pts(k0, I_TOP, k1, I_BASE)[:4], BG, 1)
        ctx.save(); ctx.rectangle(k0, I_TOP, k1 - k0, I_BASE - I_TOP); ctx.clip()
        draw_concrete(ctx, concrete_points(3011, M1 - 230, I_TOP + 4, M2 - 230, I_BASE - 4, 90), WHITE, 0.5)
        ctx.restore()
        col = mix(ORANGE, WHITE, prog(t, s6 - 0.2, 0.8))
        polyline(ctx, [(k1, I_TOP), (k0, I_TOP), (k0, I_BASE), (k1, I_BASE)], 1, col, 3)
        polyline(ctx, [(k0, I_CH), (k1, I_CH)], 1, col, 1.5, alpha=0.6, dash=[8, 6])
        # step 6: joints cut across it at regular intervals
        for j, x in enumerate(range(k0 + 70, int(k1) - 10, 70)):
            kj = prog(t, s6 + 0.6 + 0.18 * j, 0.3)
            if kj > 0:
                polyline(ctx, [(x, I_TOP - 4), (x, I_TOP - 4 + (I_BASE - I_TOP + 4) * kj)], 1,
                         mix(ORANGE, WHITE, prog(t, s6 + 3.0, 0.6)), 3)
        kjt = prog(t, s6 + 1.0, 0.5)
        if kjt > 0:
            text(ctx, "JOINTS", k0 + 105, I_TOP - 14, 22, ORANGE, alpha=kjt, bold=True, anchor="c")
    # the machine: body, hopper, mould under the back, tracks, sensor wand on the string
    colm = ORANGE if t < s6 else mix(ORANGE, WHITE, prog(t, s6, 0.6))
    fill_poly(ctx, rect_pts(M - 230, 480, M - 10, 548)[:4], BG, 1)
    polyline(ctx, rect_pts(M - 230, 480, M - 10, 548), 1, colm, 3)
    fill_poly(ctx, [(M - 175, 456), (M - 65, 456), (M - 100, 480), (M - 140, 480)], BG, 1)
    polyline(ctx, [(M - 175, 456), (M - 65, 456), (M - 100, 480), (M - 140, 480), (M - 175, 456)], 1, colm, 2.5)
    kc = prog(t, s4 + 0.3, 1.2)                                     # stiff concrete fills the hopper
    if kc > 0:
        for i in range(int(10 * kc)):
            dot(ctx, M - 150 + (i * 23) % 70, 474 - (i // 3) * 5, 3, WHITE, 0.8)
    fill_poly(ctx, rect_pts(M - 230, 548, M - 130, I_BASE)[:4], BG, 1)
    polyline(ctx, rect_pts(M - 230, 548, M - 130, I_BASE), 1, colm, 3)
    text(ctx, "MOULD", M - 180, 584, 18, colm, bold=True, anchor="c")
    for x0 in (M - 120,):
        ctx.set_source_rgba(*colm, 1); ctx.set_line_width(3)
        r = 10; x1 = M - 20; y0, y1 = 582, I_BASE
        ctx.new_path(); ctx.arc(x0 + r, y0 + r, r, math.pi, 1.5 * math.pi); ctx.arc(x1 - r, y0 + r, r, 1.5 * math.pi, 0)
        ctx.arc(x1 - r, y1 - r, r, 0, 0.5 * math.pi); ctx.arc(x0 + r, y1 - r, r, 0.5 * math.pi, math.pi)
        ctx.close_path(); ctx.stroke()
    polyline(ctx, [(M - 10, 500), (M + 22, I_STR)], 1, colm, 2.5)
    dot(ctx, M + 22, I_STR, 5, colm)
    # step 5: direction of travel
    kd = prog(t, s5 + 0.2, 0.4) * gone(t, s5 + 3.6, 0.5)
    if kd > 0:
        polyline(ctx, [(M + 34, 566), (M + 110, 566)], 1, ORANGE, 3, alpha=kd)
        fill_poly(ctx, [(M + 122, 566), (M + 106, 557), (M + 106, 575)], ORANGE, kd)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)


def draw_section(ctx, t, tl):
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0

    # ---- ground: natural ground, trimmed level in step 2
    kg = prog(t, s1 - 0.2, 0.6)
    trim = prog(t, s2 + 0.1, 1.0)
    if kg > 0:
        top = [(x, nat(x) + (SUB - nat(x)) * trim) for x in range(60, 1011, 10)]
        ctx.save(); ctx.move_to(*top[0])
        for p in top[1:]: ctx.line_to(*p)
        ctx.line_to(1010, 1200); ctx.line_to(60, 1200); ctx.close_path(); ctx.clip()
        earth_hatch(ctx, 60, 930, 1010, 1200, BLUE, 0.3, reveal=kg)
        ctx.restore()
        polyline(ctx, top, kg, WHITE if t < s2 else tl.col(2, t), 2, alpha=0.85)
        if 0 < trim < 1:
            polyline(ctx, [(x, nat(x)) for x in range(60, 1011, 10)], 1, WHITE, 1.5, alpha=0.6 * (1 - trim),
                     dash=[6, 6])

    # ---- 1 set out: a pin and the string line (end-on), the kerb line peg, the offset
    c1 = tl.col(1, t)
    kp = prog(t, s1 + 0.3, 0.6) * gone(t, s7 + 0.2, 0.5)
    if kp > 0:
        polyline(ctx, [(PIN_X, 1010), (PIN_X, 670)], 1, c1, 4, alpha=kp)
        polyline(ctx, [(PIN_X, STR[1]), (STR[0] - 6, STR[1])], 1, c1, 3, alpha=kp)
        ctx.set_source_rgba(*ORANGE, kp); ctx.set_line_width(3); ctx.new_path()
        ctx.arc(*STR, 7, 0, 2 * math.pi); ctx.stroke()
        dot(ctx, *STR, 3, ORANGE, kp)
    kk = prog(t, s1 + 0.9, 0.5) * gone(t, s2 + 0.3, 0.4)
    if kk > 0:                                                   # kerb line peg
        polyline(ctx, [(548, 1000), (548, 940)], 1, c1, 5, alpha=kk)
        polyline(ctx, [(548, 940), (548, 690)], 1, c1, 1.5, alpha=0.7 * kk, dash=[8, 6])
    ko = prog(t, s1 + 1.6, 0.6) * gone(t, s3, 0.4)
    if ko > 0:
        dim_h(ctx, STR[1], 548, STR[0] - 10, "OFFSET", ko, col=ORANGE)
    label(ctx, clamp((t - s1 - 0.8) / 0.7), ORANGE, (STR[0] + 4, STR[1] - 8), (730, 590), "STRING LINE", anchor="r",
          a=gone(t, s3 + 0.3))
    label(ctx, clamp((t - s1 - 1.4) / 0.7), c1, (548, 990), (430, 1100), "KERB LINE", anchor="r",
          a=gone(t, s2 + 0.3))

    # ---- 2 crushed rock base spread and compacted (plate compactor pass)
    c2 = tl.col(2, t)
    kb = prog(t, s2 + 1.0, 0.9)
    if kb > 0:
        xr = 250 + (690 - 250) * kb
        ctx.save(); ctx.rectangle(250, KB, xr - 250, SUB - KB); ctx.clip()
        fill_poly(ctx, rect_pts(250, KB, 690, SUB)[:4], BG, 1)
        draw_gravel(ctx, BASE_G, WHITE, 0.55)
        ctx.restore()
        polyline(ctx, [(250, SUB), (250, KB), (xr, KB)], 1, c2, 2.5)
        if kb >= 1: polyline(ctx, [(690, KB), (690, SUB)], 1, c2, 2.5)
    kc = prog(t, s2 + 2.0, 1.3) * gone(t, s2 + 3.4, 0.3)
    if kc > 0:                                                     # plate compactor
        x = 270 + 380 * kc
        jig = 2 * math.sin(t * 60)
        polyline(ctx, rect_pts(x - 34, KB - 26 + jig, x + 34, KB - 2 + jig), 1, ORANGE, 3)
        polyline(ctx, [(x - 10, KB - 26 + jig), (x - 70, KB - 110 + jig)], 1, ORANGE, 3)
    label(ctx, clamp((t - s2 - 0.6) / 0.7), c2, (160, SUB), (210, 1100), "TRIMMED LEVEL", a=gone(t, s3 + 0.3))
    label(ctx, clamp((t - s2 - 1.5) / 0.7), c2, (470, 958), (560, 1150), "CRUSHED ROCK BASE", a=gone(t, s3 + 0.3))

    # ---- 3 the machine's mould drops over the base, hopper above, sensor on the string line
    c3 = tl.col(3, t)
    km = prog(t, s3 + 0.1, 0.7)
    mg = gone(t, s5 + 1.2, 1.0)                                      # step 5: the mould moves on
    if km > 0 and mg > 0:
        dy = (1 - km) * -70
        pts = [(x, y + dy) for x, y in MOULD]
        polyline(ctx, pts, 1, c3, 6, alpha=km * mg, dash=None if t < s5 + 0.8 else [10, 8])
        hp = [(x, y + dy) for x, y in HOPPER]
        polyline(ctx, hp + [hp[0]], 1, c3, 3, alpha=km * mg)
        ks = prog(t, s3 + 1.0, 0.5)
        if ks > 0:
            polyline(ctx, [(654, 712 + dy), (700, 712 + dy), (STR[0] - 8, STR[1] + 4)], ks, c3, 3, alpha=mg)
    label(ctx, clamp((t - s3 - 0.8) / 0.7), c3, (276, 880), (220, 770), "MOULD", anchor="r", a=gone(t, s4 + 0.3))
    label(ctx, clamp((t - s3 - 1.6) / 0.7), c3, (720, 708), (850, 800), "SENSOR", a=gone(t, s4 + 0.3))

    # ---- 4 stiff concrete fills the mould from the hopper
    c4 = tl.col(4, t)
    kf = prog(t, s4 + 0.3, 1.6)
    if kf > 0:
        lvl = KB - (KB - 690) * kf
        clip_poly(ctx, K)
        ctx.rectangle(0, lvl, 1080, 1920); ctx.clip()
        fill_poly(ctx, K, BG, 1)
        draw_concrete(ctx, KCONC, WHITE, 0.6)
        ctx.restore()
        col = c4
        if t >= s6: col = WHITE
        if r0 <= t: col = mix(WHITE, ORANGE, prog(t, r0 + 0.2, 0.5) * gone(t, tl.end0 - 0.6, 0.5))
        if kf >= 1:
            polyline(ctx, K + [K[0]], 1, col, 3)
    kfa = prog(t, s4 + 0.2, 0.4) * gone(t, s4 + 2.0, 0.4)
    if kfa > 0:                                                     # concrete falling from the hopper
        for n in range(6):
            u = ((t - s4) * 1.4 + n / 6) % 1.0
            dot(ctx, 575 + 12 * (n % 3), 640 + u * 60, 4, WHITE, kfa)
    label(ctx, clamp((t - s4 - 0.8) / 0.7), c4, (520, 668), (300, 700), "HOPPER", anchor="r", a=gone(t, s5 + 0.3))
    label(ctx, clamp((t - s4 - 1.8) / 0.7), c4, (590, 780), (700, 880), "STIFF CONCRETE", a=gone(t, s5 + 0.3))

    # ---- 5 the mould moves on, the kerb stands on its own
    kst = prog(t, s5 + 1.8, 0.4)
    if kst > 0 and t < s6 + 0.5:
        stamp(ctx, "NO FORMWORK", 540, 1110, kst, ORANGE, fade=prog(t, s5 + 3.0, 0.6) + prog(t, s6, 0.4))
    label(ctx, clamp((t - s5 - 1.0) / 0.7), tl.col(5, t), (640, 820), (760, 900), "STANDS UP",
          a=gone(t, s6 + 0.3))

    # ---- 6 hand finishing: an edging tool runs along the top edges
    c6 = tl.col(6, t)
    ke = prog(t, s6 + 0.2, 2.2)
    if 0 < ke < 1:
        path = [(LIP + 4, 850), (518, 871), (546, 701), (628, 701), (640, 712)]
        x, y = along(path, ke)
        polyline(ctx, [(x - 24, y - 4), (x + 24, y - 4)], 1, ORANGE, 5)
        polyline(ctx, [(x, y - 4), (x + 40, y - 70)], 1, ORANGE, 3)
    kr = prog(t, s6 + 2.2, 0.5) * gone(t, s7, 0.5)
    if kr > 0:
        for (x, y) in ((548, 700), (636, 704), (LIP, 850)):
            ctx.set_source_rgba(*ORANGE, kr); ctx.set_line_width(3); ctx.new_path()
            ctx.arc(x, y, 14, 0, 2 * math.pi); ctx.stroke()
    label(ctx, clamp((t - s6 - 0.9) / 0.7), c6, (636, 704), (720, 900), "EDGES FINISHED", a=gone(t, s7 + 0.3))

    # ---- 7 curing compound sprayed, the string line comes out, soil backfilled behind (nature strip)
    c7 = tl.col(7, t)
    ksp = prog(t, s7 + 0.3, 0.4) * gone(t, s7 + 2.0, 0.4)
    if ksp > 0:
        nx, ny = 600, 610
        polyline(ctx, [(nx, ny), (nx + 60, ny - 60)], 1, ORANGE, 4, alpha=ksp)
        for n in range(28):
            u = ((t - s7) * 1.6 + n / 28) % 1.0
            ang = -1.4 + 2.8 * ((n * 37) % 28) / 28
            dot(ctx, nx + math.sin(ang * 0.5) * 120 * u, ny + 90 * u, 2.5, BLUE, ksp * (1 - u * 0.5))
    kfilm = prog(t, s7 + 0.6, 1.2)
    if kfilm > 0:
        polyline(ctx, [(LIP, 845), (520, 867), (548, 695), (628, 695), (645, 708)], kfilm, BLUE, 2.5,
                 alpha=0.9 * gone(t, r0, 0.6))
    kbf = prog(t, s7 + 2.0, 1.4)
    if kbf > 0:
        lvl = SUB - (SUB - 690) * kbf
        clip_poly(ctx, FILL_POLY)
        ctx.rectangle(0, lvl, 1080, 1920); ctx.clip()
        fill_poly(ctx, FILL_POLY, BG, 1)
        earth_hatch(ctx, 640, 690, 1010, SUB, WHITE, 0.22)
        ctx.restore()
        if kbf >= 1:
            polyline(ctx, [(640, 710), (1010, 698)], 1, c7, 2.5)
            for x in range(660, 1000, 34):                               # grass on the nature strip
                y = FILL_TOP(x)
                for dx in (-5, 0, 5):
                    polyline(ctx, [(x, y), (x + dx * 1.6, y - 14)], 1, c7, 1.5, alpha=0.7)
    label(ctx, clamp((t - s7 - 0.8) / 0.7), BLUE, (600, 696), (700, 600), "CURING COMPOUND", a=gone(t, s8 + 0.3))
    label(ctx, clamp((t - s7 - 3.0) / 0.7), c7, (860, 820), (880, 1100), "BACKFILL", anchor="r",
          a=gone(t, s8 + 0.3))

    # ---- 8 the road pavement is built up to the lip; rain runs off the road into the channel
    c8 = tl.col(8, t)
    kr1 = prog(t, s8 + 0.1, 1.0)
    if kr1 > 0:
        lvl = SUB - (SUB - 858) * kr1
        clip_poly(ctx, ROAD_POLY)
        ctx.rectangle(0, lvl, 1080, 1920); ctx.clip()
        fill_poly(ctx, ROAD_POLY, BG, 1)
        draw_gravel(ctx, ROAD_G, WHITE, 0.5)
        ctx.restore()
        if kr1 >= 1:
            polyline(ctx, [(60, 858), (LIP, 872)], 1, c8, 2)
    ka = prog(t, s8 + 1.1, 0.8)
    if ka > 0:
        xr = 60 + (LIP - 60) * ka
        asp = [(60, ROAD_TOP(60)), (xr, ROAD_TOP(xr)), (xr, 858 + 14 * (xr - 60) / (LIP - 60)), (60, 858)]
        fill_poly(ctx, asp, mix(BG, WHITE, 0.16), 1)
        polyline(ctx, [(60, ROAD_TOP(60)), (xr, ROAD_TOP(xr))], 1, c8, 3)
    kw = prog(t, s8 + 2.0, 0.6)
    if kw > 0:
        kd = gone(t, r0 + 0.2, 0.5)
        for n in range(4):                                             # drops run down the crossfall
            u = ((t - s8 - 2.0) * 0.8 + n / 4) % 1.0
            if u < 0.3:
                x, y = 90 + n * 50, 700 + (ROAD_TOP(90 + n * 50) - 700) * u / 0.3
            else:
                x0 = 90 + n * 50; x = x0 + (480 - x0) * (u - 0.3) / 0.7
                y = (ROAD_TOP(x) if x < LIP else 850 + 22 * (x - LIP) / 230) - 6
            drop(ctx, x, y, 5, BLUE, 0.9 * kw * kd)
        fill_poly(ctx, [(374, 858), (522, 858), (520, 872)], BLUE, 0.8 * kw)
    label(ctx, clamp((t - s8 - 0.7) / 0.7), c8, (150, 930), (210, 1100), "ROAD PAVEMENT", a=gone(t, r0 + 0.1))
    label(ctx, clamp((t - s8 - 1.6) / 0.7), c8, (110, 840), (160, 700), "ASPHALT", a=gone(t, r0 + 0.1))
    label(ctx, clamp((t - s8 - 2.4) / 0.7), BLUE, (470, 862), (430, 600), "WATER RUNS ALONG", anchor="r",
          a=gone(t, r0 + 0.1))

    # ---- inset: the machine along the street (steps 3-6)
    inset(ctx, t, tl, prog(t, s3 + 0.7, 0.5) * gone(t, s7 + 0.1, 0.4))

    # ---- result
    if t >= r0:
        pt = prog(t, r0 + 0.6, 0.5)
        if pt > 0:
            text(ctx, "NO FORMWORK.", 540, 560, 44, ORANGE, alpha=pt, bold=True, anchor="c")
        k = prog(t, r0 + 0.3, 0.6) * gone(t, tl.end0 - 0.6, 0.5)
        if k > 0:
            polyline(ctx, MOULD, 1, ORANGE, 3, alpha=0.5 * k * (0.6 + 0.4 * math.sin((t - r0) * 5)), dash=[10, 8])


# ---------------------------------------------------------------- 3D model (mm): a street edge, the kerb coming out of the machine
def _hex(x0, x1, front, back):
    """Prism along x: `front` / `back` are 4 (y, z) points each (bottom-front, bottom-back ordering as box())."""
    from engine.three_d import Part
    (fy0, fz0), (fy1, fz1) = front
    (by0, bz0), (by1, bz1) = back
    return Part([(x0, fy0, fz0), (x1, fy0, fz0), (x1, fy1, fz1), (x0, fy1, fz1),
                 (x0, by0, bz0), (x1, by0, bz0), (x1, by1, bz1), (x0, by1, bz1)])


def model3d():
    from engine.three_d import box, Part
    P = []
    L = 6000                               # kerb run built so far (x); the machine sits at its end
    g_ = box(-600, L + 3300, -700, -340, -4100, 2700, 0, "ground"); g_.base = True; P.append(g_)
    P.append(box(-300, L + 3200, -340, -240, 0, -900, 1, "sand"))           # 1 crushed rock base
    for x in range(0, L + 3001, 2000):                                         # 2 string line pins + string
        P.append(box(x - 20, x + 20, -340, 650, -1300, -1260, 2, "steel"))
    P.append(box(-200, L + 3200, 620, 640, -1290, -1270, 2, "steel"))
    # 3 the kerb machine at the end of the run: mould at the back, body, hopper, tracks, sensor arm
    M = L
    P.append(box(M, M + 700, -240, 320, 80, -760, 3, "steel"))                 # mould around the kerb
    P.append(box(M + 100, M + 2300, 320, 1400, 700, -1100, 3, "steel"))       # body
    hp = Part([(M + 250, 1400, 400), (M + 1150, 1400, 400), (M + 1450, 2000, 650), (M - 50, 2000, 650),
               (M + 250, 1400, -800), (M + 1150, 1400, -800), (M + 1450, 2000, -1050), (M - 50, 2000, -1050)],
              3, "steel")
    P.append(hp)
    for z0, z1 in ((700, 1150), (-1150, -1600)):
        P.append(box(M + 400, M + 2200, -340, 250, z0, z1, 3, "steel"))       # tracks
        P.append(box(M + 900, M + 1300, 250, 400, z0, z1, 3, "steel"))
    P.append(box(M + 2300, M + 2800, 600, 660, -1100, -1300, 3, "steel"))     # sensor arm to the string
    # 4-7 the kerb and channel (profile x1.6 so it reads), in lengths with a joint between them
    seg, gap = 1500, 45
    xs = list(range(0, L, seg))
    for i, x0 in enumerate(xs):
        x1 = min(x0 + seg - gap, L)
        order = 4 + (4 * i) // len(xs)
        ch = _hex(x0, x1, [(-240, 0), (0, 0)], [(-240, -480), (-35, -480)]); ch.order, ch.kind = order, "precast"
        kb = _hex(x0, x1, [(-240, -480), (240, -525)], [(-240, -680), (240, -680)]); kb.order, kb.kind = order, "precast"
        P += [ch, kb]
    # 8 backfill / nature strip behind the kerb, 9 road pavement up to the lip, 10 footpath
    P.append(box(0, L, -340, 230, -680, -3900, 8, "ground"))
    P.append(box(0, L, -340, -60, 0, 2500, 9, "sand"))
    P.append(box(0, L, -60, -5, 0, 2500, 9, "concrete"))
    P.append(box(0, L, 230, 330, -2300, -3700, 10, "concrete"))
    cfg = {"target": (4000, 300, -700), "yaw": 34, "pitch": 30, "dist": 15000, "scale": 1.2,
           "cy_hook": 1110, "cy_result": 830, "cy_cover": 985, "cover_scale": 0.85}
    for p in P:                            # recompute centres (orders/kinds set after construction)
        p.c = tuple(sum(v[i] for v in p.v) / 8 for i in range(3))
    return P, cfg
