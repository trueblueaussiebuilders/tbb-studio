"""039 Steel house frame: roll formed from coil, screwed into panels, fixed to the slab, braced, trussed, wired and earthed (residential)."""
import math
from engine.blueprint import *

META = {
    "category": "residential",
    "title": "STEEL HOUSE FRAME",
    "subtitle": "RESIDENTIAL  //  TYPICAL AU METHOD",
    "dwg": "039",
    "drawing": "STEEL WALL FRAMING",
    "section_label": "ELEVATION OF ONE WALL PANEL  (NTS)",
    "hook": ["THIS HOUSE FRAME", "STARTED AS", "A ROLL OF STEEL."],
    "hook_sub": "HOW A STEEL FRAME GOES UP",
    "cover": ["THIS HOUSE FRAME", "STARTED AS", "A ROLL OF STEEL."],
    "question": "Timber or steel frame at your place? Tell us below.",
    "hook_start": 0.55,                # frame 0: slab, wall frames and bracing in; the trusses still to come
    "hook_hot": [2],                   # hook callout: the steel wall frames
    "hook_tag": "STEEL WALL FRAMES",   # hook tag: names the callout parts on the model
    "xray": {"after_step": 5, "upto": 4, "hot": [4], "tag": "STEEL TRUSSES"},       # trusses on, no battens yet
    "focus": {1: (540, 805, 1.0), 6: (540, 805, 1.0)},       # detail A / B sit in the top band
    "steps": [
        ("ROLL FORMED", "A machine rolls coated steel strip into studs, punched and cut to the plan."),
        ("WALL PANELS", "Studs and plates are screwed into panels in a factory. Each is labelled."),
        ("FIXED DOWN", "On site, each panel stands on the slab and is anchored down."),
        ("STRAP BRACING", "Steel straps are tensioned across the wall so it can't rack."),
        ("STEEL TRUSSES", "Roof trusses sit on the top plate and are fixed with brackets."),
        ("SERVICES", "Cables run through the punched holes, protected by grommets."),
        ("EARTHED", "The electrician bonds the whole metal frame to earth."),
        ("LINED", "Plasterboard goes on. The frame won't rot, and termites can't eat it."),
    ],
    "result_line": "ROLLED, NOT SAWN.",        # carried onto the 3D shot in the result panel
    "result": "Rolled from a coil and made to the plan. Straight, light, and no food for termites.",
}

NARRATION = {
    "hook": "This house frame started as a roll of steel.",
    "steps": [
        "First, a roll forming machine shapes coated steel strip into studs. It punches and cuts each one to the plan.",
        "In a factory, the studs and plates are screwed together into wall panels. Each panel is labelled.",
        "On site, the panels stand on the slab, and are fixed down with masonry anchors.",
        "Steel strap bracing is tensioned across the wall, so it can't rack sideways.",
        "Steel roof trusses sit on the top plate, and are fixed down with brackets.",
        "Electrical cables run through the punched holes. Plastic grommets protect them from the sharp steel.",
        "Then the electrician bonds the whole frame to earth, because it is all metal.",
        "Finally, the plasterboard goes on. The frame is hidden, but it won't rot, and termites can't eat it.",
    ],
    "result": "Rolled from a coil, and made to the plan. Straight, light, and no food for termites.",
    "end": "Follow for more.",
}

CAPTION = """This house frame started as a roll of steel 👇 How a steel frame goes up.

Typical: light gauge steel house frames in Australia are cold-formed from thin, high-strength steel strip with a zinc or zinc-aluminium coating. The frame designer's software sends each member to a roll forming machine, which shapes the strip into C-sections, punches the service holes and screw holes, and cuts each piece to length. The studs, plates and noggings are screwed or riveted together into wall panels and roof trusses in the factory, and every panel is labelled for its spot on the plan. On site, the panels stand on the slab and are fixed down with masonry anchors or bolts at the spacing the engineer sets. Diagonal strap bracing (or bracing sheets) is tensioned across the walls to stop racking, then the steel trusses go on with tie-down brackets. Cables run through the punched holes with plastic grommets to protect them, and the electrician bonds the frame to the earthing system, as the wiring rules require for a metal frame. Steel won't rot, and termites can't eat it.
Member sizes, bracing, tie-downs and anchors come from the frame engineer's design (AS/NZS 4600 and the NASH standard cover light gauge steel framing).
Typical only. Your engineer's design governs.

#steelframe #houseframe #framing #newbuild #construction #australianhomes #australia #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS): one wall panel on the slab
SLAB_T, SLAB_B = 1090, 1146            # slab top / underside
BOT = 1206
BP = 1076                              # top of the bottom plate (the plate sits on the slab)
TP = 714                               # underside of the top plate
TPT = 700                              # top of the top plate (truss bearing)
STUDS = [180 + 92.5 * i for i in range(9)]   # 180 .. 920
SW = 9                                 # stud half width
NOG = 892                              # nogging row
HOLE = 1000                            # service hole row
APEX = (540, 548)                      # truss apex
TX0, TX1 = 104, 976                    # truss ends (eaves overhang)
SLAB_PTS = concrete_points(3901, 144, SLAB_T + 6, 996, SLAB_B - 4, 150)
ANCH = [226, 540, 874]                 # masonry anchors through the bottom plate
EARTH_X = 104                          # earth electrode, left of the slab


def fill_poly(ctx, pts, col, alpha):
    ctx.set_source_rgba(*col, alpha); ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.fill()


def box_(ctx, x0, y0, x1, y1, col, alpha=1.0, fill=0.12, w=2.5):
    if alpha <= 0: return
    fill_poly(ctx, rect_pts(x0, y0, x1, y1)[:4], mix(BG, col, fill), 0.95 * alpha)
    polyline(ctx, rect_pts(x0, y0, x1, y1), 1, col, w, alpha=alpha)


def roof_y(x):
    """Top chord level at x (a symmetric gable over the panel)."""
    return TPT - (1 - abs(x - APEX[0]) / (APEX[0] - TX0)) * (TPT - APEX[1])


def stud(ctx, x, col, a, dy=0.0, holes=True):
    """A C-section stud seen on its flange: outline, the lip line, and the punched service hole."""
    if a <= 0: return
    box_(ctx, x - SW, TP + dy, x + SW, BP + dy, col, a, fill=0.16, w=2)
    polyline(ctx, [(x + SW - 5, TP + dy + 4), (x + SW - 5, BP + dy - 4)], 1, col, 1.2, alpha=0.6 * a)
    if holes:
        ctx.save(); ctx.translate(x, HOLE + dy); ctx.scale(1, 1.7)
        ctx.set_source_rgba(*BG, a); ctx.new_path(); ctx.arc(0, 0, 5, 0, 2 * math.pi); ctx.fill_preserve()
        ctx.set_source_rgba(*col, 0.8 * a); ctx.set_line_width(1.2); ctx.stroke()
        ctx.restore()


def truss_lines():
    """Truss members as point pairs: bottom chord, the two top chords, then a zigzag of webs."""
    xs = [TX0 + (TX1 - TX0) * i / 8 for i in range(9)]
    lines = [((TX0, TPT), (TX1, TPT)), ((TX0, TPT), APEX), (APEX, (TX1, TPT))]
    for i in range(1, 8):
        a = (xs[i], TPT)
        b = (xs[i + 1] if i % 2 else xs[i - 1], roof_y(xs[i + 1] if i % 2 else xs[i - 1]))
        if i == 4: b = APEX
        lines.append((a, (xs[i], roof_y(xs[i]))))                     # vertical
        if 1 <= i <= 6 and i != 4: lines.append((a, b))
    return lines


TRUSS = truss_lines()


# ---------------------------------------------------------------- detail A: the strip being rolled into a C-section
def detail_a(ctx, t, tl, k):
    a = detail_open(ctx, k, (76, 416, 520, 640), src=(706, 912, 30), title="DETAIL A")
    if not a: return
    s1 = tl.s(1)
    text(ctx, "STRIP TO C-SECTION", 96, 446, 22, BLUE, bold=True, spacing=1)
    kb = prog(t, s1 + 0.9, 1.6)
    # final lipped C (flange up/down, web on the left), centred in the box; flat start = same path laid out straight
    C = [(372, 496), (372, 520), (290, 520), (290, 622), (372, 622), (372, 598)]
    L = [0]
    for i in range(1, len(C)): L.append(L[-1] + math.dist(C[i - 1], C[i]))
    flat = [(210 + L[i] * 0.6, 544) for i in range(len(C))]
    pts = [(flat[i][0] + (C[i][0] - flat[i][0]) * kb, flat[i][1] + (C[i][1] - flat[i][1]) * kb) for i in range(len(C))]
    polyline(ctx, pts, 1, ORANGE, 7)
    text(ctx, "WEB", 276, 578, 22, WHITE, alpha=prog(t, s1 + 2.5, 0.4), bold=True, anchor="r")
    text(ctx, "LIP", 388, 616, 22, WHITE, alpha=prog(t, s1 + 2.7, 0.4), bold=True)
    text(ctx, "FLANGE", 331, 508, 22, WHITE, alpha=prog(t, s1 + 2.9, 0.4), bold=True, anchor="c")
    detail_close(ctx, a)


# ---------------------------------------------------------------- detail B: a grommet in a punched hole
def detail_b(ctx, t, tl, k):
    a = detail_open(ctx, k, (540, 416, 984, 640), src=(STUDS[7], HOLE, 26), title="DETAIL B")
    if not a: return
    s6 = tl.s(6)
    text(ctx, "PUNCHED HOLE", 560, 446, 22, BLUE, bold=True, spacing=1)
    box_(ctx, 680, 462, 770, 628, WHITE, 1, fill=0.16)                 # the stud web, face on
    cx, cy = 725, 545
    kg = prog(t, s6 + 1.0, 0.5)
    ctx.set_source_rgba(*BG, 1); ctx.new_path(); ctx.arc(cx, cy, 30, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*WHITE, 1); ctx.set_line_width(2); ctx.new_path(); ctx.arc(cx, cy, 30, 0, 2 * math.pi); ctx.stroke()
    if kg > 0:                                                          # the grommet snaps in, then the cable passes
        ctx.set_source_rgba(*ORANGE, kg); ctx.set_line_width(9); ctx.new_path()
        ctx.arc(cx, cy, 25 + 12 * (1 - kg), 0, 2 * math.pi); ctx.stroke()
    kc = prog(t, s6 + 1.6, 0.8)
    if kc > 0:
        ctx.set_source_rgba(*WHITE, kc); ctx.new_path(); ctx.arc(cx, cy, 13, 0, 2 * math.pi); ctx.fill()
        polyline(ctx, [(580, cy), (cx - 13, cy)], kc, WHITE, 5, alpha=0.9)
    text(ctx, "GROMMET", 792, 520, 22, ORANGE, alpha=kg, bold=True)
    text(ctx, "CABLE", 792, 570, 22, WHITE, alpha=kc, bold=True)
    detail_close(ctx, a)


# ---------------------------------------------------------------- drawing
def draw_section(ctx, t, tl):
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0
    hot = prog(t, r0 + 0.3, 0.5) * gone(t, tl.end0 - 0.6, 0.5) if t >= r0 else 0.0
    earth_pulse = prog(t, s7 + 1.0, 0.4) * gone(t, s7 + 2.2, 0.6) if s7 <= t < s8 else 0.0
    fcol = mix(WHITE, ORANGE, max(hot, earth_pulse))                  # the frame glows (earthing, result)

    # ---- 1 roll former: a coil feeds strip through the rollers; studs come out punched and cut
    c1 = tl.col(1, t)
    kr = prog(t, s1 - 0.2, 0.6) * gone(t, s2 + 0.2, 0.5)
    if kr > 0:
        spin = (t - s1) * 0.5
        cx, cy, R = 220, 820, 92
        ctx.set_source_rgba(*mix(BG, c1, 0.14), 0.95 * kr); ctx.new_path(); ctx.arc(cx, cy, R, 0, 2 * math.pi); ctx.fill()
        for rr in (R, 66, 44):
            ctx.set_source_rgba(*c1, kr * (1 if rr == R else 0.55)); ctx.set_line_width(2.5 if rr == R else 1.5)
            ctx.new_path(); ctx.arc(cx, cy, rr, 0, 2 * math.pi); ctx.stroke()
        dot(ctx, cx, cy, 14, c1, kr)
        for n in range(3):                                            # spokes turning with the feed
            a_ = spin * 2 * math.pi + n * 2 * math.pi / 3
            polyline(ctx, [(cx + 16 * math.cos(a_), cy + 16 * math.sin(a_)),
                           (cx + 40 * math.cos(a_), cy + 40 * math.sin(a_))], 1, c1, 2, alpha=0.7 * kr)
        ks = prog(t, s1 + 0.2, 0.6)
        polyline(ctx, [(cx, cy + R), (700, cy + R)], ks, c1, 4, alpha=kr)        # the strip
        for i, x in enumerate((420, 490, 560, 630)):                  # roller pairs above and below the strip
            for yy in (cy + R - 26, cy + R + 26):
                ctx.save(); ctx.translate(x, yy)
                ctx.set_source_rgba(*c1, kr); ctx.set_line_width(2.5); ctx.new_path(); ctx.arc(0, 0, 21, 0, 2 * math.pi)
                ctx.stroke()
                ang = spin * 6 + i
                polyline(ctx, [(0, 0), (16 * math.cos(ang), 16 * math.sin(ang))], 1, c1, 2, alpha=0.7 * kr)
                ctx.restore()
        box_(ctx, 380, cy + R - 60, 670, cy + R + 60, c1, 0.5 * kr, fill=0.0, w=1.5)   # the machine's frame
        # the cut-off blade drops, and a punched stud slides out to the right
        cyc = ((t - s1 - 1.2) / 1.6) if t > s1 + 1.2 else -1
        if cyc >= 0:
            ph = cyc % 1.0
            blade = 0 if ph < 0.15 else (1 if ph < 0.3 else 0)
            box_(ctx, 700, cy + R - 60 + 34 * blade, 716, cy + R - 4 + 34 * blade, ORANGE, kr, fill=0.5)
            x0 = 724 + 70 * ease(ph / 0.9)
            a_ = kr * (1 - clamp((ph - 0.75) / 0.25))
            box_(ctx, x0, cy + R - 7, x0 + 190, cy + R + 7, c1, a_, fill=0.3, w=2)
            for hx in (x0 + 50, x0 + 140):
                dot(ctx, hx, cy + R, 4, BG, a_)
    label(ctx, clamp((t - s1 - 0.5) / 0.7), c1, (160, 885), (120, 1010), "STEEL COIL", a=gone(t, s2 + 0.1))
    label(ctx, clamp((t - s1 - 1.4) / 0.7), c1, (525, 972), (420, 1080), "ROLL FORMER", a=gone(t, s2 + 0.1))
    label(ctx, clamp((t - s1 - 2.6) / 0.7), c1, (850, 918), (800, 1010), "PUNCHED + CUT", anchor="r",
          a=gone(t, s2 + 0.1))
    detail_a(ctx, t, tl, prog(t, s1 + 0.5, 0.6) * gone(t, s2 - 0.45, 0.45))

    # ---- 3 the slab (the panel is built "in the factory" first, then lands on it)
    kg = prog(t, s3 - 0.1, 0.7)
    if kg > 0:
        earth_hatch(ctx, 64, SLAB_B, 1016, BOT, BLUE, 0.28, reveal=kg)
        box_(ctx, 144, SLAB_T, 996, SLAB_B, WHITE, kg, fill=0.05, w=2.5)
        ctx.save(); ctx.new_path(); ctx.rectangle(144, SLAB_T, 852 * kg, SLAB_B - SLAB_T); ctx.clip()
        draw_concrete(ctx, SLAB_PTS, BLUE, 0.6)
        ctx.restore()
    land = -46 * (1 - prog(t, s3 + 0.3, 0.6)) if t < s3 + 0.9 else 0.0   # panel set down onto the slab

    # ---- 2 the wall panel: plates, then studs one by one, then noggings
    c2 = tl.col(2, t)
    pc = c2 if t < s3 else (fcol if t >= s7 else WHITE)
    kb = prog(t, s2 + 0.1, 0.5)
    if kb > 0:
        box_(ctx, 170, BP + land - 60 * (1 - kb), 930, SLAB_T + land - 60 * (1 - kb), pc, kb, fill=0.2, w=2)
    kt = prog(t, s2 + 0.3, 0.5)
    if kt > 0:
        box_(ctx, 170, TPT + land - 60 * (1 - kt), 930, TP + land - 60 * (1 - kt), pc, kt, fill=0.2, w=2)
    for i, x in enumerate(STUDS):
        kk = prog(t, s2 + 0.5 + 0.13 * i, 0.4)
        if kk > 0:
            stud(ctx, x, pc, kk, dy=land - 50 * (1 - kk))
    kn = prog(t, s2 + 1.8, 0.6)
    if kn > 0:
        for i in range(len(STUDS) - 1):
            x0, x1 = STUDS[i] + SW, STUDS[i + 1] - SW
            ki = clamp(kn * 1.6 - i * 0.08)
            if ki > 0:
                box_(ctx, x0, NOG + land, x0 + (x1 - x0) * ki, NOG + 12 + land, pc, 1, fill=0.2, w=1.5)
    ktag = prog(t, s2 + 2.4, 0.4)
    if ktag > 0:                                                       # the panel's label on the bottom plate
        box_(ctx, 600, 1038 + land, 680, 1068 + land, ORANGE, ktag, fill=0.45, w=2)
        text(ctx, "W1", 640, 1062 + land, 24, WHITE, alpha=ktag, bold=True, anchor="c")
    dim_h(ctx, 660, STUDS[3], STUDS[4], "600 TYP", prog(t, s2 + 1.2, 0.6) * gone(t, s3 + 0.2), c2)
    label(ctx, clamp((t - s2 - 0.9) / 0.7), c2, (STUDS[1] - SW, 800), (150, 560), "STUD", a=gone(t, s3 + 0.2))
    label(ctx, clamp((t - s2 - 1.5) / 0.7), c2, (STUDS[7], TPT + 4), (800, 560), "TOP PLATE", a=gone(t, s3 + 0.2))
    label(ctx, clamp((t - s2 - 2.1) / 0.7), c2, (STUDS[6] + 40, NOG + 6), (800, 1180), "NOGGING", anchor="r",
          a=gone(t, s3 + 0.2))
    label(ctx, clamp((t - s2 - 2.8) / 0.7), c2, (640, 1038), (420, 1180), "PANEL LABEL", anchor="r",
          a=gone(t, s3 + 0.2))

    # ---- 3 masonry anchors through the bottom plate into the slab
    c3 = tl.col(3, t)
    for i, x in enumerate(ANCH):
        ka = prog(t, s3 + 1.0 + 0.35 * i, 0.5)
        if ka > 0:
            dy = -40 * (1 - ka)
            ac = c3 if t < s4 else (fcol if t >= s7 else WHITE)
            polyline(ctx, [(x, BP + 4 + dy), (x, SLAB_T + 46 + dy)], 1, ac, 5)
            box_(ctx, x - 10, BP - 8 + dy, x + 10, BP + dy, ac, 1, fill=0.6, w=1.5)
    label(ctx, clamp((t - s3 - 1.6) / 0.7), c3, (ANCH[2], SLAB_T + 30), (720, 1180), "MASONRY ANCHOR", anchor="r",
          a=gone(t, s4 + 0.2))
    label(ctx, clamp((t - s3 - 0.6) / 0.7), c3, (700, SLAB_T + 14), (800, 1180), "SLAB", a=gone(t, s4 + 0.2))

    # ---- 4 strap bracing: two diagonals draw on, then pull tight
    c4 = tl.col(4, t)
    sc = c4 if t < s5 else (fcol if t >= s7 else mix(WHITE, BLUE, 0.35))
    for n, (a_, b_) in enumerate((((STUDS[0], TP + 6), (STUDS[-1], BP - 6)), ((STUDS[-1], TP + 6), (STUDS[0], BP - 6)))):
        kd = prog(t, s4 + 0.2 + 0.7 * n, 0.8)
        if kd > 0:
            sag = 26 * (1 - prog(t, s4 + 1.9, 0.5))                  # slack until tensioned
            mid = ((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2 + sag)
            pts = [a_] + [(a_[0] + (b_[0] - a_[0]) * u, a_[1] + (b_[1] - a_[1]) * u + sag * math.sin(math.pi * u))
                          for u in [i / 12 for i in range(1, 13)]]
            polyline(ctx, pts, kd, sc, 4)
    kt2 = prog(t, s4 + 1.9, 0.4)
    if kt2 > 0:
        box_(ctx, 520, 878, 560, 906, ORANGE if t < s5 else WHITE, kt2, fill=0.5, w=2)
    label(ctx, clamp((t - s4 - 0.9) / 0.7), c4, (300, 778), (150, 600), "STRAP BRACE", a=gone(t, s5 + 0.2))
    label(ctx, clamp((t - s4 - 2.1) / 0.7), c4, (560, 892), (800, 600), "TENSIONED", a=gone(t, s5 + 0.2))

    # ---- 5 the steel truss lands on the top plate, with tie-down brackets at each end
    c5 = tl.col(5, t)
    tc = c5 if t < s6 else (fcol if t >= s7 else WHITE)
    ktr = prog(t, s5 + 0.2, 0.6)
    if ktr > 0:
        dy = -70 * (1 - ktr)
        for i, (p0, p1) in enumerate(TRUSS):
            kl = prog(t, s5 + 0.2 + 0.05 * i, 0.4)
            polyline(ctx, [(p0[0], p0[1] + dy), (p1[0], p1[1] + dy)], kl, tc, 4 if i < 3 else 2.5, alpha=ktr)
    for x, d in ((STUDS[0], 0.0), (STUDS[-1], 0.3)):
        kbr = prog(t, s5 + 1.6 + d, 0.4)
        if kbr > 0:
            box_(ctx, x - 22, TPT - 30, x - 14, TPT + 26, c5 if t < s6 else WHITE, kbr, fill=0.6, w=1.5)
            box_(ctx, x + 14, TPT - 30, x + 22, TPT + 26, c5 if t < s6 else WHITE, kbr, fill=0.6, w=1.5)
    label(ctx, clamp((t - s5 - 0.9) / 0.7), c5, (380, roof_y(380)), (300, 470), "STEEL TRUSS", anchor="r",
          a=gone(t, s6 + 0.2))
    label(ctx, clamp((t - s5 - 2.0) / 0.7), c5, (STUDS[-1] + 22, TPT - 10), (760, 470), "BRACKET",
          a=gone(t, s6 + 0.2))

    # ---- 6 a cable threads through the punched holes (detail B: the grommet)
    c6 = tl.col(6, t)
    kc = prog(t, s6 + 0.4, 2.2)
    if kc > 0:
        pts = [(110, HOLE - 4)] + [(x, HOLE) for x in STUDS] + [(980, HOLE + 6)]
        polyline(ctx, pts, kc, c6 if t < s7 else mix(WHITE, BLUE, 0.4), 4)
    label(ctx, clamp((t - s6 - 1.2) / 0.7), c6, (STUDS[2] + 40, HOLE), (420, 1180), "CABLE", anchor="r",
          a=gone(t, s7 + 0.2))
    detail_b(ctx, t, tl, prog(t, s6 + 0.5, 0.6) * gone(t, s7 - 0.45, 0.45))

    # ---- 7 the frame is bonded to earth: a bond wire from the bottom plate to an earth electrode
    c7 = tl.col(7, t)
    kw = prog(t, s7 + 0.2, 0.8)
    if kw > 0:
        wc = c7 if t < s8 else mix(WHITE, BLUE, 0.4)
        polyline(ctx, [(170, 1056), (EARTH_X, 1056), (EARTH_X, 1180)], kw, wc, 3)
        dot(ctx, 170, 1056, 7, wc, kw)
        ke = prog(t, s7 + 0.9, 0.4)
        for n, hw in enumerate((26, 17, 8)):
            polyline(ctx, [(EARTH_X - hw, 1180 + 9 * n), (EARTH_X + hw, 1180 + 9 * n)], ke, wc, 3)
    label(ctx, clamp((t - s7 - 0.8) / 0.7), c7, (EARTH_X, 1110), (200, 1180), "EARTH BOND", a=gone(t, s8 + 0.2))
    label(ctx, clamp((t - s7 - 1.4) / 0.7), c7, (STUDS[4], TP + 40), (420, 600), "WHOLE FRAME", a=gone(t, s8 + 0.2))

    # ---- 8 plasterboard sheets slide across the frame
    c8 = tl.col(8, t)
    for n, (x0, x1) in enumerate(((170, 550), (550, 930))):
        kp = prog(t, s8 + 0.3 + 0.7 * n, 0.8)
        if kp > 0:
            w = (x1 - x0) * kp
            fill_poly(ctx, rect_pts(x0, TP, x0 + w, BP)[:4], mix(BG, c8 if t < r0 else WHITE, 0.10), 0.78)
            polyline(ctx, rect_pts(x0, TP, x0 + w, BP), 1, c8 if t < r0 else WHITE, 2.5)
    label(ctx, clamp((t - s8 - 1.3) / 0.7), c8, (360, 820), (150, 600), "PLASTERBOARD", a=gone(t, r0 + 0.1))
    kst = prog(t, s8 + 2.2, 0.4)
    if kst > 0 and t < r0 + 0.5:
        stamp(ctx, "WON'T ROT", 700, 840, kst, ORANGE, fade=prog(t, r0, 0.5))

    # ---- result
    if t >= r0:
        pt = prog(t, r0 + 0.6, 0.5)
        if pt > 0:
            ctx.set_source_rgba(*BG, 0.9 * pt); ctx.rectangle(330, 420, 420, 54); ctx.fill()
            text(ctx, "ROLLED, NOT SAWN.", 540, 460, 38, ORANGE, alpha=pt, bold=True, anchor="c")


# ---------------------------------------------------------------- 3D model (mm): a single-storey steel frame on a slab
def model3d():
    from engine.three_d import box, member3d
    P = []
    X1, Z1 = 7200, -4800                   # slab footprint (x along the front, z back)
    H = 2400                               # wall height above the slab
    SL = 200                               # slab top
    g_ = box(-1200, X1 + 1200, -300, 0, Z1 - 1200, 1200, 0, "ground"); g_.base = True; P.append(g_)
    # 1 slab
    P.append(box(-100, X1 + 100, 0, SL, Z1 - 100, 100, 1, "concrete"))
    # 2 wall frames: plates, studs at 600 (window opening in the front wall), a nogging row, an internal wall
    def wall_x(z0, z1, x0, x1, opening=None):
        P.append(box(x0, x1, SL, SL + 40, z0, z1, 2, "steel"))
        P.append(box(x0, x1, SL + H - 40, SL + H, z0, z1, 2, "steel"))
        P.append(box(x0, x1, SL + 1180, SL + 1220, z0, z1, 2, "steel"))
        x = x0
        while x <= x1 + 1:
            if not (opening and opening[0] < x < opening[1]):
                P.append(box(max(x0, x - 20), min(x1, x + 20), SL + 40, SL + H - 40, z0, z1, 2, "steel"))
            x += 600
        if opening:
            P.append(box(opening[0], opening[1], SL + 2000, SL + 2160, z0, z1, 2, "steel"))   # lintel
            P.append(box(opening[0], opening[1], SL + 900, SL + 940, z0, z1, 2, "steel"))     # sill trimmer
    def wall_z(x0, x1, z0, z1):
        P.append(box(x0, x1, SL, SL + 40, z0, z1, 2, "steel"))
        P.append(box(x0, x1, SL + H - 40, SL + H, z0, z1, 2, "steel"))
        P.append(box(x0, x1, SL + 1180, SL + 1220, z0, z1, 2, "steel"))
        z = z1
        while z >= z0 - 1:
            P.append(box(x0, x1, SL + 40, SL + H - 40, max(z0, z - 20), min(z1, z + 20), 2, "steel"))
            z -= 600
    wall_x(-90, 0, 0, X1, opening=(2420, 3580))       # front
    wall_x(Z1, Z1 + 90, 0, X1)                         # back
    wall_z(0, 90, Z1, 0)                               # left
    wall_z(X1 - 90, X1, Z1, 0)                         # right
    wall_z(3600, 3690, Z1, 0)                          # internal wall
    # 3 strap bracing: an X on the left wall and on each side of the front opening
    for (a, b) in (((0, SL + 60, -300), (0, SL + H - 60, -2400)), ((0, SL + H - 60, -300), (0, SL + 60, -2400)),
                   ((0, SL + 60, Z1 + 300), (0, SL + H - 60, -2400)), ((0, SL + H - 60, Z1 + 300), (0, SL + 60, -2400))):
        P.append(member3d((a[0] - 8, a[1], a[2]), (b[0] - 8, b[1], b[2]), 60, 8, 3, "steel"))
    for (a, b) in (((300, SL + 60, 8), (2200, SL + H - 60, 8)), ((300, SL + H - 60, 8), (2200, SL + 60, 8)),
                   ((3800, SL + 60, 8), (6900, SL + H - 60, 8)), ((3800, SL + H - 60, 8), (6900, SL + 60, 8))):
        P.append(member3d(a, b, 60, 8, 3, "steel"))
    # 4 steel trusses across the short span (gable along x), at 1200 centres, eaves overhanging both walls
    TOPY = SL + H
    RISE = 1500
    ZM = Z1 / 2
    for x in range(0, X1 + 1, 1200):
        xx = min(max(x, 40), X1 - 40)
        ze0, ze1 = 450, Z1 - 450
        bot0, bot1 = (xx, TOPY + 45, ze0), (xx, TOPY + 45, ze1)
        apex = (xx, TOPY + 45 + RISE, ZM)
        P.append(member3d(bot0, bot1, 40, 90, 4, "steel"))
        P.append(member3d(bot0, apex, 40, 90, 4, "steel"))
        P.append(member3d(apex, bot1, 40, 90, 4, "steel"))
        for f in (0.25, 0.5, 0.75):                   # webs
            zb = ze0 + (ze1 - ze0) * f
            yt = TOPY + 45 + RISE * (1 - abs(zb - ZM) / abs(ZM - ze0))
            P.append(member3d((xx, TOPY + 45, zb), (xx, yt, zb), 30, 60, 4, "steel"))
        for f0, f1 in ((0.25, 0.375), (0.75, 0.625)):
            z0_, z1_ = ze0 + (ze1 - ze0) * f0, ze0 + (ze1 - ze0) * f1
            y1_ = TOPY + 45 + RISE * (1 - abs(z1_ - ZM) / abs(ZM - ze0))
            P.append(member3d((xx, TOPY + 45, z0_), (xx, y1_, z1_), 30, 60, 4, "steel"))
    # 5 roof battens across the trusses on the front slope
    for f in (0.12, 0.32, 0.52, 0.72, 0.9):
        z = 450 + (ZM - 450) * f
        y = TOPY + 45 + RISE * f + 70
        P.append(member3d((-300, y, z), (X1 + 300, y, z), 50, 40, 5, "steel"))
    cfg = {"target": (3600, 1500, -2400), "yaw": 32, "pitch": 22, "dist": 19000, "scale": 1.7,
           "cy_hook": 1090, "cy_result": 830, "cy_cover": 985, "cover_scale": 0.85}
    return P, cfg
