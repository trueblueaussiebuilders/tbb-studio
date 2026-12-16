"""037 Screw piles: steel piles wound into the ground to firm soil, cut to level, bracketed, then the floor framed on top (structural)."""
import math
from engine.blueprint import *

META = {
    "category": "structural",
    "title": "SCREW PILES",
    "subtitle": "STRUCTURAL  //  TYPICAL AU METHOD",
    "dwg": "037",
    "drawing": "SCREW PILE FOOTINGS",
    "section_label": "SECTION THROUGH SUBFLOOR  (NTS)",
    "hook": ["THIS HOUSE IS", "SCREWED INTO", "THE GROUND."],
    "hook_sub": "HOW SCREW PILES GO IN",
    "cover": ["THIS HOUSE IS", "SCREWED INTO", "THE GROUND."],
    "question": "Screw piles or concrete stumps under your place? Tell us below.",
    "hook_start": 0.6,                 # frame 0: piles, brackets and bearers in; the floor still to come
    "hook_hot": [1],                   # hook callout: the screw piles
    "hook_tag": "STEEL SCREW PILES",   # hook tag: names the callout parts on the model
    "xray": {"after_step": 3, "upto": 1, "hot": [1], "tag": "PILES WOUND IN"},       # every pile wound down, nothing on top yet
    "focus": {3: (540, 805, 1.0)},                             # detail A + the gauge span the drawing
    "steps": [
        ("SET OUT", "Pile positions are set out from the house plan and pegged."),
        ("SCREW IN", "An excavator drive head turns each steel pile into the ground."),
        ("TO TORQUE", "It turns until it reaches firm ground and the engineer's torque."),
        ("CUT TO LEVEL", "Each pile is cut to height. A laser level keeps them all even."),
        ("HEAD BRACKET", "A steel bracket is fixed to the top of each pile."),
        ("BEARERS", "Bearers sit in the brackets and are bolted through."),
        ("JOISTS", "Floor joists run across the bearers and are fixed down."),
        ("FLOOR", "Flooring goes on. No holes dug and no concrete to cure."),
    ],
    "result_line": "SCREWED IN, NOT DUG.",     # carried onto the 3D shot in the result panel
    "result": "No digging, no waiting. Steel piles wound down to firm ground hold up the floor.",
}

NARRATION = {
    "hook": "This house is screwed into the ground. It was never dug in.",
    "steps": [
        "First, the pile positions are set out from the house plan, and marked with pegs.",
        "An excavator with a drive head turns each steel pile into the ground. It goes in like a giant screw.",
        "The helix at the tip pulls it down. It keeps turning until it reaches firm ground, and the torque the engineer set.",
        "Each pile is cut to height. A laser level keeps them all at the same level.",
        "A steel bracket is fixed to the top of each pile.",
        "The bearers sit in the brackets, and are bolted through.",
        "Floor joists run across the bearers, and are fixed down.",
        "Finally, the flooring goes on. No holes were dug, and there is no concrete to cure.",
    ],
    "result": "No digging, and no waiting. Steel piles, wound down to firm ground, hold up the floor.",
    "end": "Follow for more.",
}

CAPTION = """This house is screwed into the ground 👇 How screw piles go in.

Typical: a screw pile is a galvanised steel shaft with one or more helix plates welded near the tip. They are used under houses, extensions and decks in Australia, especially on reactive clay, filled ground, sloping blocks or tight sites where digging and pouring footings is hard. The pile positions are set out from the plan, then a hydraulic drive head on an excavator turns each pile into the ground, and the helix pulls it down like a screw. The installer monitors the depth and the installation torque, and keeps going until the pile reaches the founding layer and the torque set by the engineer from the site's soil report. Each pile is then cut to height off a laser level, a head bracket or cap is welded or bolted on, and the bearers sit in the brackets and are bolted through. Joists and flooring follow. There is little spoil, no concrete to cure, and the piles can usually take load straight away. Some designs fill the shaft with grout, and the corrosion protection suits the soil.
Pile type, size, depth and torque come from the engineer's design and the geotechnical report.
Typical only. Your engineer's design and the manufacturer's instructions govern.

#screwpiles #footings #subfloor #structuralengineering #newbuild #construction #australia #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS): two piles under one bearer
GL = 720                               # ground line
FIRM = 990                             # top of the firm layer (the founding layer)
TIP = 1160                             # pile tip, wound down
CUT = 640                              # cut-off level (top of pile after cutting)
LEN = 560                              # pile length as delivered (top at TIP - LEN before cutting)
PW = 11                                # pile shaft half width
X1, X2 = 330, 750                      # pile centres
BR_H = 62                              # head bracket side plate height
B_TOP = CUT - BR_H                     # 578: top of the bearer (bearer sits on the bracket base)
J_TOP = B_TOP - 82                     # joists on top of the bearer
F_TOP = J_TOP - 16                     # flooring
BX0, BX1 = 190, 890                    # bearer ends
BOT = 1210
FIRM_PTS = gravel(3701, 64, FIRM + 6, 1016, BOT - 4, 260)
JOISTS = [BX0 + 30 + 76 * i for i in range(10)]


def fill_poly(ctx, pts, col, alpha):
    ctx.set_source_rgba(*col, alpha); ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.fill()


def box_(ctx, x0, y0, x1, y1, col, alpha=1.0, fill=0.12, w=2.5):
    if alpha <= 0: return
    fill_poly(ctx, rect_pts(x0, y0, x1, y1)[:4], mix(BG, col, fill), 0.95 * alpha)
    polyline(ctx, rect_pts(x0, y0, x1, y1), 1, col, w, alpha=alpha)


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


def pile(ctx, x, tip, top, col, alpha=1.0, spin=None, fill=0.18):
    """A screw pile in elevation: shaft from `top` down to a pointed tip, one helix plate just above the tip.
    spin: phase 0..1 to draw the turning marks on the shaft (None = still)."""
    if alpha <= 0: return
    pts = [(x - PW, top), (x + PW, top), (x + PW, tip - 18), (x, tip), (x - PW, tip - 18)]
    fill_poly(ctx, pts, mix(BG, col, fill), 0.97 * alpha)
    polyline(ctx, pts + [pts[0]], 1, col, 2.5, alpha=alpha)
    hy = tip - 62                                                      # the helix plate, seen edge-on (sloped)
    polyline(ctx, [(x - 46, hy - 9), (x + 46, hy + 9)], 1, col, 5, alpha=alpha)
    if spin is not None:                                               # stripes running down the shaft as it turns
        ctx.save(); ctx.new_path(); ctx.rectangle(x - PW + 2, top + 2, 2 * PW - 4, tip - top - 22); ctx.clip()
        for n in range(-1, int((tip - top) / 26) + 2):
            y = top + (n + spin) * 26
            polyline(ctx, [(x - PW, y - 6), (x + PW, y + 6)], 1, col, 2, alpha=0.6 * alpha)
        ctx.restore()


def drive_head(ctx, x, top, a, spin):
    """The excavator's drive head on top of the pile, with the arm running off up-right and a turning arrow."""
    if a <= 0: return
    polyline(ctx, [(x, top - 64), (x + 60, top - 150), (x + 260, top - 260)], 1, ORANGE, 7, alpha=0.8 * a)
    box_(ctx, x - 34, top - 64, x + 34, top - 4, ORANGE, a, fill=0.35)
    ang = spin * 2 * math.pi
    ctx.set_source_rgba(*ORANGE, a); ctx.set_line_width(3); ctx.new_path()
    ctx.save(); ctx.translate(x, top - 34); ctx.scale(1, 0.32)
    ctx.arc(0, 0, 62, ang, ang + 4.2); ctx.restore(); ctx.stroke()
    ex, ey = x + 62 * math.cos(ang + 4.2), top - 34 + 20 * math.sin(ang + 4.2)
    dot(ctx, ex, ey, 6, ORANGE, a)


def gauge(ctx, x, y, k, a):
    """Torque gauge: the needle sweeps up as the pile bites into the firm layer."""
    if a <= 0: return
    ctx.set_source_rgba(*BG, 0.92 * a); ctx.new_path(); ctx.arc(x, y, 50, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*WHITE, a); ctx.set_line_width(2.5); ctx.new_path(); ctx.arc(x, y, 50, 0, 2 * math.pi); ctx.stroke()
    ctx.set_source_rgba(*ORANGE, a); ctx.set_line_width(6); ctx.new_path()
    ctx.arc(x, y, 40, math.radians(-30) - 0.45, math.radians(-30) + 0.45); ctx.stroke()       # the target band
    ang = math.radians(150 + 210 * k)
    polyline(ctx, [(x, y), (x + 36 * math.cos(ang), y + 36 * math.sin(ang))], 1, mix(WHITE, ORANGE, k), 4, alpha=a)
    dot(ctx, x, y, 6, WHITE, a)
    text(ctx, "TORQUE", x, y + 84, 24, WHITE, alpha=a, bold=True, anchor="c")


def bracket(ctx, x, col, a, dy=0.0):
    """Head bracket: base plate on the pile top, side plates up both faces of the bearer, two bolt holes."""
    if a <= 0: return
    y = CUT + dy
    box_(ctx, x - 40, y - 8, x + 40, y, col, a, fill=0.6, w=2)
    box_(ctx, x - 40, y - BR_H, x + 40, y - 8, col, a, fill=0.08, w=2.5)


# ---------------------------------------------------------------- detail A: the helix at the tip, close up
def detail_a(ctx, t, tl, k):
    a = detail_open(ctx, k, (500, 416, 1004, 640), src=(X1, TIP - 62, 52), title="DETAIL A")
    if not a: return
    s3 = tl.s(3)
    text(ctx, "HELIX AT THE TIP", 520, 446, 22, BLUE, bold=True, spacing=1)
    cx, cy = 720, 566
    ph = (t - s3) * 0.9
    # shaft
    box_(ctx, cx - 20, 452, cx + 20, 630, WHITE, 1, fill=0.2)
    # helix plate: one turn of a flight around the shaft (back half dashed, front half solid), turning
    for i in range(40):
        u0, u1 = i / 40, (i + 1) / 40
        a0, a1 = 2 * math.pi * (u0 + ph), 2 * math.pi * (u1 + ph)
        p0 = (cx + 125 * math.cos(a0), cy + 30 * math.sin(a0) - 44 * u0)
        p1 = (cx + 125 * math.cos(a1), cy + 30 * math.sin(a1) - 44 * u1)
        front = math.sin((a0 + a1) / 2) > 0
        polyline(ctx, [p0, p1], 1, ORANGE, 6 if front else 3, alpha=1.0 if front else 0.5)
    arrow(ctx, [(cx - 175, 500), (cx - 175, 610)], prog(t, s3 + 1.4, 0.6), ORANGE, 4, head=14)
    text(ctx, "PULLS IT DOWN", 905, 622, 22, ORANGE, alpha=prog(t, s3 + 1.8, 0.4), bold=True, anchor="c")
    detail_close(ctx, a)


# ---------------------------------------------------------------- drawing
def draw_section(ctx, t, tl):
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0
    hot = prog(t, r0 + 0.3, 0.5) * gone(t, tl.end0 - 0.6, 0.5) if t >= r0 else 0.0
    pcol = mix(WHITE, ORANGE, hot)                                    # the piles glow in the result

    # ---- ground: soft soil over a firm founding layer
    kg = prog(t, s1 - 0.4, 0.6)
    if kg <= 0: return
    earth_hatch(ctx, 64, GL, 1016, BOT, BLUE, 0.28, reveal=kg)
    kf = prog(t, s1, 0.8)
    if kf > 0:
        ctx.save(); ctx.new_path(); ctx.rectangle(64, FIRM, 952 * kf, BOT - FIRM); ctx.clip()
        draw_gravel(ctx, FIRM_PTS, BLUE, 0.45)
        ctx.restore()
        firm_col = tl.col(3, t) if s3 <= t < s4 else BLUE
        polyline(ctx, [(64, FIRM), (1016, FIRM)], kf, firm_col, 2, alpha=0.8, dash=[10, 7])
    polyline(ctx, [(64, GL), (1016, GL)], kg, WHITE, 2.5, alpha=0.9)

    # ---- 1 set out: pegs at both pile positions, a string line between them
    c1 = tl.col(1, t)
    kp = prog(t, s1 + 0.8, 0.5)
    for x, d in ((X1, 0.0), (X2, 0.3)):
        kk = prog(t, s1 + 0.8 + d, 0.5) * gone(t, s2 + 0.4 + d * 2, 0.4)
        if kk > 0:
            polyline(ctx, [(x, GL + 16), (x, GL - 56)], 1, c1, 6, alpha=kk)
            fill_poly(ctx, [(x - 6, GL - 56), (x + 6, GL - 56), (x + 6, GL - 70), (x - 6, GL - 70)], ORANGE, kk)
    ks = prog(t, s1 + 1.4, 0.8) * gone(t, s2 + 0.6, 0.4)
    if ks > 0:
        polyline(ctx, [(X1 - 140, GL - 40), (X2 + 140, GL - 40)], ks, c1, 1.5, alpha=0.8, dash=[9, 6])
    label(ctx, clamp((t - s1 - 1.0) / 0.7) * (kp > 0), c1, (X1 - 6, GL - 62), (250, 590), "PEGS", anchor="r",
          a=gone(t, s2 + 0.2))
    label(ctx, clamp((t - s1 - 1.8) / 0.7), c1, (560, GL - 40), (620, 590), "STRING LINE", a=gone(t, s2 + 0.2))

    # ---- 2 + 3 pile 1 is wound into the ground (step 2: through the soft soil; step 3: into the firm layer)
    c2 = tl.col(2, t)
    d2 = prog(t, s2 + 0.2, (s3 - s2) - 0.2)
    d3 = prog(t, s3, max(1.0, (s4 - s3) - 1.0))
    if t >= s2:
        tip = 880 + (1060 - 880) * d2 + (TIP - 1060) * d3
        turning = s2 + 0.2 < t < s3 + max(1.0, (s4 - s3) - 1.0)
        spin = ((t - s2) * 1.6) % 1.0 if turning else None
        k4 = prog(t, s4 + 0.6, 0.6)                                    # cut to level in step 4
        top = tip - LEN if t < s4 + 0.6 else CUT - (CUT - TIP + LEN) * (1 - k4)
        col = (c2 if t < s3 else tl.col(3, t)) if t < s4 else tl.col(4, t) if t < s5 else (pcol if t >= r0 else WHITE)
        ctx.save(); ctx.new_path(); ctx.rectangle(0, 395, 1080, 900); ctx.clip()
        pile(ctx, X1, tip, top, col, 1, spin=spin)
        ctx.restore()
        kh = prog(t, s2 + 0.1, 0.3) * gone(t, s4 - 0.2, 0.4)
        drive_head(ctx, X1, tip - LEN, kh, ((t - s2) * 1.6) % 1.0 if turning else 0.0)
        if s2 + 0.3 < t < s3 + 1.0:                                     # soil heave at the shaft as it goes in
            for side in (-1, 1):
                polyline(ctx, [(X1 + side * (PW + 2), GL), (X1 + side * (PW + 26), GL - 8)], 1, ORANGE, 2.5, alpha=0.7)
    label(ctx, clamp((t - s2 - 1.0) / 0.7), c2, (X1 + PW, 880), (560, 880), "STEEL PILE", a=gone(t, s3 + 0.2))

    # ---- 3 the torque rises as the helix bites into the firm layer; detail A shows the flight
    c3 = tl.col(3, t)
    kga = prog(t, s3 + 0.3, 0.4) * gone(t, s4 + 0.1, 0.4)
    gauge(ctx, 170, 830, clamp(d3 * 1.0), kga)
    label(ctx, clamp((t - s3 - 1.6) / 0.7), c3, (470, FIRM + 2), (510, 1050), "FIRM GROUND", a=gone(t, s4 + 0.2))
    detail_a(ctx, t, tl, prog(t, s3 + 0.4, 0.6) * gone(t, s4 - 0.45, 0.45))
    # pile 2 is already in by the end of step 3 (the same process at every position)
    k2 = prog(t, s4 - 0.6, 0.5)
    if k2 > 0:
        k4b = prog(t, s4 + 0.9, 0.6)
        top2 = TIP - LEN if t < s4 + 0.9 else CUT - (CUT - TIP + LEN) * (1 - k4b)
        col2 = WHITE if t < s4 or t >= s5 else tl.col(4, t)
        pile(ctx, X2, TIP, top2, pcol if t >= r0 else col2, k2)

    # ---- 4 a laser level sets the cut-off height; the offcuts come away
    c4 = tl.col(4, t)
    kl = prog(t, s4 + 0.1, 0.5) * gone(t, s5 + 0.3, 0.4)
    if kl > 0:
        polyline(ctx, [(110, GL), (130, CUT + 30), (150, GL)], 1, c4, 3, alpha=kl)       # tripod
        box_(ctx, 112, CUT - 14, 148, CUT + 30, ORANGE, kl, fill=0.4)
        polyline(ctx, [(150, CUT), (960, CUT)], prog(t, s4 + 0.3, 0.5), ORANGE, 2, alpha=kl, dash=[14, 6])
    for x, d in ((X1, 0.6), (X2, 0.9)):                                # offcuts drop away
        ko = prog(t, s4 + d, 0.8)
        if 0 < ko < 1:
            dy = 260 * ko * ko
            box_(ctx, x - PW + 40 * ko, TIP - LEN + dy, x + PW + 40 * ko, CUT + dy, ORANGE, 1 - ko, fill=0.3)
    label(ctx, clamp((t - s4 - 0.5) / 0.7), c4, (130, CUT - 14), (230, 500), "LASER LEVEL", a=gone(t, s5 + 0.2))
    label(ctx, clamp((t - s4 - 1.5) / 0.7), c4, (X2 + PW, CUT + 4), (680, 520), "CUT TO HEIGHT", a=gone(t, s5 + 0.2))

    # ---- 5 head brackets on top of each pile
    c5 = tl.col(5, t)
    for x, d in ((X1, 0.2), (X2, 0.6)):
        kb = prog(t, s5 + d, 0.6)
        if kb > 0:
            bracket(ctx, x, c5 if t < s6 else WHITE, kb, dy=-90 * (1 - kb))
    label(ctx, clamp((t - s5 - 1.0) / 0.7), c5, (X2 + 40, CUT - 30), (680, 500), "HEAD BRACKET", a=gone(t, s6 + 0.2))

    # ---- 6 the bearer drops into the brackets, bolted through
    c6 = tl.col(6, t)
    kbe = prog(t, s6 + 0.2, 0.7)
    if kbe > 0:
        dy = -110 * (1 - kbe)
        box_(ctx, BX0, B_TOP + dy, BX1, CUT - 8 + dy, c6 if t < s7 else WHITE, kbe, fill=0.12)
        for x in (X1, X2):                                             # bracket side plates stay in front
            polyline(ctx, rect_pts(x - 40, CUT - BR_H, x + 40, CUT - 8), 1, WHITE, 2.5, alpha=0.9)
    for x in (X1, X2):
        for n, yy in enumerate((B_TOP + 18, B_TOP + 40)):
            kbo = prog(t, s6 + 1.2 + 0.25 * n + (0.3 if x == X2 else 0), 0.3)
            if kbo > 0:
                dot(ctx, x, yy, 6, c6 if t < s7 else WHITE, kbo)
    label(ctx, clamp((t - s6 - 0.7) / 0.7), c6, (560, B_TOP + 30), (620, 500), "BEARER", a=gone(t, s7 + 0.2))
    label(ctx, clamp((t - s6 - 1.6) / 0.7), c6, (X1 - 8, B_TOP + 18), (230, 500), "BOLTED", anchor="r",
          a=gone(t, s7 + 0.2))

    # ---- 7 joists across the bearer (seen end-on), one after another
    c7 = tl.col(7, t)
    for i, x in enumerate(JOISTS):
        kj = prog(t, s7 + 0.2 + 0.12 * i, 0.4)
        if kj > 0:
            dy = -60 * (1 - kj)
            box_(ctx, x - 13, J_TOP + dy, x + 13, B_TOP + dy, c7 if t < s8 else WHITE, kj, fill=0.2, w=2)
            polyline(ctx, [(x - 13, J_TOP + dy), (x + 13, B_TOP + dy)], 1, c7 if t < s8 else WHITE, 1.5, alpha=0.5 * kj)
            polyline(ctx, [(x + 13, J_TOP + dy), (x - 13, B_TOP + dy)], 1, c7 if t < s8 else WHITE, 1.5, alpha=0.5 * kj)
    label(ctx, clamp((t - s7 - 1.6) / 0.7), c7, (JOISTS[6] + 13, J_TOP + 30), (800, 460), "JOISTS",
          a=gone(t, s8 + 0.2))

    # ---- 8 flooring on top; nothing was dug and no concrete was poured
    c8 = tl.col(8, t)
    kfl = prog(t, s8 + 0.2, 0.9)
    if kfl > 0:
        box_(ctx, BX0 - 10, F_TOP, BX0 - 10 + (BX1 - BX0 + 20) * kfl, J_TOP, c8 if t < r0 else WHITE, 1, fill=0.3, w=2)
    label(ctx, clamp((t - s8 - 0.9) / 0.7), c8, (300, F_TOP + 4), (230, 438), "FLOORING", anchor="r",
          a=gone(t, r0 + 0.1))
    kst = prog(t, s8 + 1.8, 0.4)
    if kst > 0 and t < r0 + 0.5:
        stamp(ctx, "NO CONCRETE", 545, 860, kst, ORANGE, fade=prog(t, r0, 0.5))

    # ---- result
    if t >= r0:
        pt = prog(t, r0 + 0.6, 0.5)
        if pt > 0:
            ctx.set_source_rgba(*BG, 0.9 * pt); ctx.rectangle(290, 414, 500, 54); ctx.fill()
            text(ctx, "SCREWED IN, NOT DUG.", 540, 454, 38, ORANGE, alpha=pt, bold=True, anchor="c")


# ---------------------------------------------------------------- 3D model (mm): a corner of a subfloor on 6 piles
def model3d():
    from engine.three_d import box, member3d
    P = []
    XS = [0, 1800, 3600]                    # pile centres along each bearer
    ZS = [0, -1800]                         # bearer lines
    PT, TIPY = 450, -2600                   # pile top (above ground), pile tip
    g_ = box(-800, 4400, -350, 0, -2700, 900, 0, "ground"); g_.base = True; P.append(g_)
    # 1 the screw piles: square shaft (NTS round), a helix plate near the tip (two plates at 45 deg read as a disc)
    for z in ZS:
        for x in XS:
            P.append(box(x - 55, x + 55, TIPY, PT, z - 55, z + 55, 1, "steel"))
            hy = TIPY + 250
            P.append(box(x - 190, x + 190, hy - 14, hy + 14, z - 190, z + 190, 1, "steel"))
            P.append(member3d((x - 190, hy, z - 190), (x + 190, hy, z + 190), 380, 28, 1, "steel"))
    # 2 head brackets: base plate + two side plates
    for z in ZS:
        for x in XS:
            P.append(box(x - 110, x + 110, PT, PT + 14, z - 80, z + 80, 2, "steel"))
            P.append(box(x - 110, x + 110, PT + 14, PT + 160, z + 50, z + 62, 2, "steel"))
            P.append(box(x - 110, x + 110, PT + 14, PT + 160, z - 62, z - 50, 2, "steel"))
    # 3 bearers in the brackets
    for z in ZS:
        P.append(box(-400, 4000, PT + 14, PT + 200, z - 48, z + 48, 3, "timber"))
    # 4 joists across the bearers
    for i in range(10):
        x = -300 + 450 * i
        P.append(box(x - 24, x + 24, PT + 200, PT + 360, -2300, 500, 4, "timber"))
    # 5 flooring sheets over part of the floor (the joists still show at the far end)
    for x0, x1 in ((-400, 1000), (1000, 2400)):
        P.append(box(x0 + 8, x1 - 8, PT + 360, PT + 382, -2300, 500, 5, "board"))
    cfg = {"target": (1800, -700, -900), "yaw": 30, "pitch": 16, "dist": 15000, "scale": 2.4,
           "cy_hook": 1110, "cy_result": 830, "cy_cover": 985, "cover_scale": 0.85}
    return P, cfg
