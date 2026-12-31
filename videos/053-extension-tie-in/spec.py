"""053 Extension tie-in: new footings beside an old brick veneer house, stumps, bearers and joists level with the old
floor, wall frames up with the old back wall left in place, the old gutter off and the new roof flashed in, bricks,
windows and doors to lock-up, props both sides of the old wall, the opening cut under a new beam and steel lintel, then
the floor joined and the room plastered (reno)."""
import math
from engine.blueprint import *

META = {
    "category": "reno",
    "title": "EXTENSION TIE-IN",
    "subtitle": "RENOVATION  //  TYPICAL AU METHOD",
    "dwg": "053",
    "drawing": "REAR EXTENSION TIE-IN",
    "section_label": "SECTION THROUGH THE OLD BACK WALL  (NTS)",
    "hook": ["THE OLD WALL", "CAME OUT", "LAST."],
    "hook_sub": "HOW AN EXTENSION TIES IN",
    "cover": ["THE OLD WALL", "CAME OUT", "LAST."],
    "question": "Thinking about an extension at your place? Tell us below.",
    "focus": {5: (620, 860, 1.1), 7: (540, 805, 1.0), 8: (540, 805, 1.0)},   # 7: the detail box spans the top band; 8: floor + ceiling
    "hook_start": 1.0,                 # frame 0: the finished extension, open to the old house
    "hook_hot": [7],                   # hook callout: the new beam and lintel where the wall was
    "hook_tag": "WALL WAS HERE",
    "xray": [{"after_step": 5, "upto": 5, "hot": ["removed"], "tag": "OLD WALL STAYS", "secs": 2.2},
             {"after_step": 7, "upto": 7, "hot": [7], "tag": "NEW BEAM"}],
    "steps": [
        ("FOOTINGS", "New footings are dug and poured beside the old house."),
        ("FLOOR FRAME", "Stumps, bearers and joists go in, level with the old floor."),
        ("WALL FRAMES", "The new wall frames go up. The old back wall stays put."),
        ("ROOF", "The old gutter comes off. The new roof is flashed in under the old one."),
        ("LOCK-UP", "Bricks, windows and doors close it in. It's weathertight."),
        ("PROPPED", "Props go in each side of the old wall, holding the ceiling."),
        ("WALL OUT", "Only now is the old wall cut out, under a new beam."),
        ("JOINED", "Props out, floors joined, then plaster and paint."),
    ],
    "result_line": "WALL OUT LAST.",
    "result": "The house stayed secure and dry the whole build.",
}

# sound cues (engine audio.spec_cues): the new frame standing up (step 3), the beam going in and the old wall
# dropping out (step 7); the "LOCKED UP" stamp gets its thud from the engine
SFX_CUES = [(3, 0.9, "clack"), (7, 0.7, "clack"), (7, 1.75, "thud")]

NARRATION = {
    "hook": "The old back wall came out last, after the new room was closed in.",
    "steps": [
        "First, new footings are dug and poured, right beside the old house.",
        "Stumps, bearers and joists go in. The new floor is set level with the old one.",
        "The new wall frames go up. The old back wall stays exactly where it is.",
        "The old gutter comes off. The new roof is flashed in under the old roof.",
        "Bricks, windows and doors go in. Now the extension is locked up and weathertight.",
        "Inside, temporary props go in on both sides of the old wall, holding up the ceiling.",
        "Only now is the old wall cut out. A new beam carries the roof over the opening.",
        "The props come out. The floors are joined, and the new room is plastered and painted.",
    ],
    "result": "The old wall came out last. So the house stayed secure and dry, the whole build.",
    "end": "Follow for more.",
}

CAPTION = """The old back wall came out last, after the new room was closed in 👇 How an extension ties into an old house.

Typical: a single-storey rear extension on an older Australian brick veneer house with a timber floor on stumps. The extension is drawn up by a building designer or architect, with an engineer for the footings and any beams, and in Victoria it usually needs a building permit. New footings are designed for the site's soil and dug beside the house, then stumps, bearers and joists are set so the new floor finishes level with the old one. The wall frames and roof go up while the old back wall stays in place, so the house stays secure and weatherproof for most of the build. The old gutter comes off where the roofs meet, and the new roof is flashed in to the old one. Once the extension is at lock-up (bricks, windows and doors in), the opening is cut through: the ceiling and roof are propped on both sides, a beam or lintel sized by the engineer or the framing span tables goes in, the bricks over the opening are carried on a steel lintel, and the studs and bricks are cut out. Then the floor is patched through, and the walls and ceilings are lined and painted.
Timber framing is typically to AS 1684, and footings to AS 2870.
Typical only. Your engineer's design governs.

#houseextension #renovation #homereno #carpentry #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS): section through the back wall
GL = 1080                              # ground level
FL = 1008                              # top of the floor (old and new)
JOIST = (1014, 1032)                   # joists (under the flooring)
BEARER = (1032, 1050)                  # bearers (seen end on)
PAD = (1094, 1110)                     # stump pads
FOOT = (1094, 1126)                    # strip footings under the brick walls
OTP = 700                              # old ceiling / top of the old wall frame
NTP = 752                              # new ceiling
OF = (430, 446)                        # old wall frame
OB = (452, 474)                        # old brick veneer
NF = (858, 874)                        # new wall frame
NB = (880, 902)                        # new brick veneer
HEAD = 776                             # opening head (underside of the new beam and steel lintel)
SOFFIT = 745                           # old eave lining (boxed eave)
WIN = (820, 930)                       # new window head / sill
OLD_STUMPS = (5, 140, 275, 405)
NEW_STUMPS = (520, 650, 780)
DIM = mix(WHITE, BLUE, 0.45)           # existing work
TIMBER = mix(BG, WHITE, 0.10)

FOOT_OLD_PTS = concrete_points(5301, 0, 0, 70, 32, 10)
FOOT_NEW_PTS = concrete_points(5302, 0, 0, 70, 32, 10)


def y_raf(x):
    """Underside of the old roof's rafters (22.5 degree pitch, sitting on the old top plate)."""
    return OTP + (x - 438) * 0.41


def y_new(x):
    """Underside of the new roof's rafters (low-pitch skillion falling away from the old wall)."""
    return 716 + (x - 474) * 0.059


def fill_poly(ctx, pts, col, alpha):
    ctx.set_source_rgba(*col, alpha); ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.fill()


def box_(ctx, x0, y0, x1, y1, col, a=1.0, fill=0.12, w=2.2):
    if a <= 0: return
    fill_poly(ctx, rect_pts(x0, y0, x1, y1)[:4], mix(BG, col, fill), 0.95 * a)
    polyline(ctx, rect_pts(x0, y0, x1, y1), 1, col, w, alpha=a)


def concrete_rect(ctx, x0, y0, x1, y1, pts, col, a=1.0):
    if a <= 0: return
    ctx.set_source_rgba(*mix(BG, WHITE, 0.07), 0.97 * a); ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.fill()
    ctx.save(); ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.clip()
    ctx.translate(x0, y0); draw_concrete(ctx, pts, BLUE, 0.5 * a); ctx.restore()
    polyline(ctx, rect_pts(x0, y0, x1, y1), 1, col, 2.5, alpha=a)


def bricks(ctx, x0, x1, y0, y1, col, a=1.0):
    """Brick veneer in section: a filled strip with a mortar joint every course."""
    if a <= 0 or y1 - y0 < 1: return
    fill_poly(ctx, rect_pts(x0, y0, x1, y1)[:4], mix(BG, col, 0.16), 0.95 * a)
    ctx.set_source_rgba(*col, 0.45 * a); ctx.set_line_width(1.2); ctx.new_path()
    y = y1 - 10
    while y > y0 + 2:
        ctx.move_to(x0, y); ctx.line_to(x1, y); y -= 10
    ctx.stroke()
    polyline(ctx, rect_pts(x0, y0, x1, y1), 1, col, 2.2, alpha=a)


def stud(ctx, x0, x1, y0, y1, col, a=1.0):
    """A wall frame in section: the stud between its plates."""
    if a <= 0 or y1 - y0 < 1: return
    fill_poly(ctx, rect_pts(x0, y0, x1, y1)[:4], TIMBER, 0.95 * a)
    polyline(ctx, [((x0 + x1) / 2, y0 + 4), ((x0 + x1) / 2, y1 - 4)], 1, col, 1.2, alpha=0.5 * a)
    polyline(ctx, rect_pts(x0, y0, x1, y1), 1, col, 2.2, alpha=a)


def floor_frame(ctx, x0, x1, stumps, col, a=1.0, kj=1.0, kf=1.0, ks=1.0):
    """Stumps on pads, bearers end on, joists and flooring from x0 to x1 (kj / kf: how far along they're drawn)."""
    if a <= 0: return
    for i, x in enumerate(stumps):
        k = clamp(ks * len(stumps) - i)
        if k <= 0: continue
        ytop = PAD[0] - (PAD[0] - BEARER[1]) * k
        box_(ctx, x - 7, ytop, x + 7, PAD[0], col, a, fill=0.1, w=2)
        if k >= 1: box_(ctx, x - 9, BEARER[0], x + 9, BEARER[1], col, a, fill=0.2, w=2)
    if kj > 0:
        box_(ctx, x0, JOIST[0], x0 + (x1 - x0) * kj, JOIST[1], col, a, fill=0.1, w=2)
    if kf > 0:
        box_(ctx, x0, FL, x0 + (x1 - x0) * kf, JOIST[0], col, a, fill=0.25, w=1.8)


def prop(ctx, x, ytop, col, a, head=(30, 30)):
    """An adjustable steel prop: base plate, tube with its pin collar, a timber strongback under the ceiling."""
    if a <= 0: return
    box_(ctx, x - 14, FL - 6, x + 14, FL, col, a, fill=0.4, w=1.6)
    polyline(ctx, [(x, FL - 6), (x, ytop + 12)], 1, col, 5, alpha=a)
    box_(ctx, x - 6, (FL + ytop) / 2 - 8, x + 6, (FL + ytop) / 2 + 8, col, a, fill=0.5, w=1.6)
    box_(ctx, x - head[0], ytop, x + head[1], ytop + 12, col, a, fill=0.3, w=1.8)


def arrow_head(ctx, tip, frm, col, a, size=14):
    ang = math.atan2(tip[1] - frm[1], tip[0] - frm[0])
    l = (tip[0] - size * math.cos(ang - 0.45), tip[1] - size * math.sin(ang - 0.45))
    r = (tip[0] - size * math.cos(ang + 0.45), tip[1] - size * math.sin(ang + 0.45))
    fill_poly(ctx, [tip, l, r], col, a)


# ---------------------------------------------------------------- detail A: the head of the new opening
DET = (560, 432, 1000, 700)


def detail_a(ctx, t, tl, k):
    a = detail_open(ctx, k, DET, src=((OF[0] + OB[1]) / 2, HEAD - 20, 44), title="DETAIL A")
    if not a: return
    s7 = tl.s(7)
    col = WHITE
    # old frame (left) and brick veneer (right), cut off at the top with a break line
    stud(ctx, 610, 650, 470, 520, col)
    polyline(ctx, [(600, 470), (660, 470)], 1, col, 3)                                   # top plate
    bricks(ctx, 690, 744, 462, 600, col)
    kb = prog(t, s7 + 0.4, 0.5)                                                         # the beam slides in
    if kb > 0:
        yb = 520 + 80 * kb
        box_(ctx, 610, 520, 650, yb, ORANGE, 1.0, fill=0.35, w=2.5)
        polyline(ctx, [(614, 530), (646, yb - 10)], 1, ORANGE, 1.2, alpha=0.6)
    kl = prog(t, s7 + 0.8, 0.5)                                                         # the steel lintel
    if kl > 0:
        polyline(ctx, [(684, 600), (684 + 66 * kl, 600)], 1, ORANGE, 6)
        polyline(ctx, [(684, 600), (684, 600 - 30 * kl)], 1, ORANGE, 5)
    ko = prog(t, s7 + 1.5, 0.6)                                                         # the opening below
    if ko > 0:
        polyline(ctx, [(610, 600), (610, 690)], 1, col, 2, alpha=1 - ko)
        polyline(ctx, [(650, 600), (650, 690)], 1, col, 2, alpha=1 - ko)
        polyline(ctx, [(690, 600), (690, 690)], 1, col, 2, alpha=1 - ko)
        polyline(ctx, [(744, 600), (744, 690)], 1, col, 2, alpha=1 - ko)
        text(ctx, "OPENING", 677, 660, 24, DIM, alpha=ko, bold=True, anchor="c", spacing=2)
    label(ctx, clamp((t - s7 - 0.9) / 0.6), ORANGE, (640, 560), (770, 520), "NEW BEAM", size=24)
    label(ctx, clamp((t - s7 - 1.4) / 0.6), ORANGE, (730, 600), (770, 600), "STEEL LINTEL", size=24)
    detail_close(ctx, a)


# ---------------------------------------------------------------- drawing
def draw_section(ctx, t, tl):
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0
    k0 = prog(t, s1 - 0.3, 0.5)
    if k0 <= 0: return
    c1, c2, c3, c4 = tl.col(1, t), tl.col(2, t), tl.col(3, t), tl.col(4, t)
    c5, c6, c7, c8 = tl.col(5, t), tl.col(6, t), tl.col(7, t), tl.col(8, t)
    hot = prog(t, r0 + 0.3, 0.5) * gone(t, tl.end0 - 0.6, 0.5) if t >= r0 else 0.0

    # ---- ground (hatched), the trench for the new footing dug out of it in step 1
    earth_hatch(ctx, 20, GL + 4, 1060, 1420, BLUE, 0.22 * k0)     # runs past the clip: the camera never shows its edge
    kd = prog(t, s1 + 0.2, 0.6)
    kbk = prog(t, s1 + 2.6, 0.6)                                       # trench backfilled
    if kd > 0 and kbk < 1:
        fill_poly(ctx, rect_pts(840, GL + 1, 922, GL + 1 + (FOOT[1] + 4 - GL) * kd)[:4], BG, 0.97 * (1 - kbk))
        if kbk <= 0:
            polyline(ctx, [(840, GL), (840, GL + (FOOT[1] + 4 - GL) * kd), (922, GL + (FOOT[1] + 4 - GL) * kd),
                           (922, GL)], 1, c1, 2, dash=[8, 6])
    polyline(ctx, [(20, GL), (1060, GL)], k0, DIM, 2.5)

    # ---- existing house: footing, floor, ceiling, roof (dim)
    concrete_rect(ctx, 418, FOOT[0], 488, FOOT[1], FOOT_OLD_PTS, DIM, k0)
    for x in OLD_STUMPS:
        box_(ctx, x - 20, PAD[0], x + 20, PAD[1], DIM, k0, fill=0.2, w=1.8)
    floor_frame(ctx, 0, OF[1], OLD_STUMPS, DIM, k0)
    polyline(ctx, [(0, OTP), (OF[1], OTP)], k0, DIM, 3)                                # old ceiling
    polyline(ctx, [(0, OTP + 4), (OF[0] - 2, OTP + 4)], k0, DIM, 1.2, alpha=0.6)
    # old rafter, tiles on battens; the eave (rafter tail, fascia, gutter, soffit) is cut back in step 4
    kcut = prog(t, s4 + 0.2, 0.7)
    xe = 548 - (548 - 486) * kcut                                                      # rafter end
    polyline(ctx, [(0, y_raf(0)), (xe, y_raf(xe))], k0, DIM, 3)
    polyline(ctx, [(0, y_raf(0) - 12), (xe, y_raf(xe) - 12)], k0, DIM, 2)
    x = 10
    while x < xe - 8:                                                                  # tiles (lapped)
        polyline(ctx, [(x, y_raf(x) - 14), (x + 30, y_raf(x + 30) - 14), (x + 30, y_raf(x + 30) - 22)],
                 k0, DIM, 1.6, alpha=0.8)
        x += 30
    polyline(ctx, [(220, y_raf(220)), (220, OTP)], k0, DIM, 1.6, alpha=0.6)            # strut
    ke = k0 * (1 - kcut)
    if ke > 0:                                                                         # the old eave
        polyline(ctx, [(OB[1], SOFFIT), (548, SOFFIT)], 1, c4 if t >= s4 else DIM, 2, alpha=ke)
        polyline(ctx, [(548, y_raf(548) - 14), (548, SOFFIT + 6)], 1, c4 if t >= s4 else DIM, 3, alpha=ke)
        polyline(ctx, [(552, 732), (552, 752), (574, 752), (578, 732)], 1, c4 if t >= s4 else DIM, 2.5,
                 alpha=ke)                                                             # old gutter
        if t >= s4:                                                                    # it comes off: drops away
            dy = 40 * kcut
            polyline(ctx, [(552, 732 + dy), (552, 752 + dy), (574, 752 + dy), (578, 732 + dy)], 1, c4, 2.5,
                     alpha=ke * 0.5)
    text(ctx, "EXISTING HOUSE", 236, 846, 26, DIM, alpha=0.75 * k0 * gone(t, s5 - 0.3, 0.4), bold=True,
         anchor="c", spacing=2)

    # ---- the old back wall: frame and brick veneer; the part in the opening drops out in step 7
    kw = prog(t, s7 + 1.6, 0.7)                                                        # wall out
    cw = c7 if s7 <= t < s8 else DIM
    stud(ctx, OF[0], OF[1], OTP, HEAD, cw, k0)
    bricks(ctx, OB[0], OB[1], SOFFIT if kcut < 1 else y_new(OB[1]) + 2, HEAD, DIM, k0)
    bricks(ctx, OB[0], OB[1], FL, FOOT[0], DIM, k0)
    if kw < 1:
        ctx.save(); ctx.translate(0, 70 * kw * kw)
        stud(ctx, OF[0], OF[1], HEAD, FL, cw, k0 * (1 - kw))
        bricks(ctx, OB[0], OB[1], HEAD, FL, cw, k0 * (1 - kw))
        ctx.restore()
    c_old = c3 if s3 <= t < s4 else None
    if c_old:                                                                          # step 3: the old wall stays
        polyline(ctx, rect_pts(OF[0] - 4, OTP - 4, OB[1] + 4, FL), 1, c3, 2.5, alpha=prog(t, s3 + 1.4, 0.4),
                 dash=[10, 6])

    # ---- 1 new footing under the outer wall, pads under the stumps
    kf = prog(t, s1 + 0.9, 0.7)
    if kf > 0:
        concrete_rect(ctx, 846, FOOT[1] - (FOOT[1] - FOOT[0]) * kf, 916, FOOT[1], FOOT_NEW_PTS,
                      c1 if t < s2 else WHITE)
    for i, x in enumerate(NEW_STUMPS):
        kp = prog(t, s1 + 1.3 + 0.25 * i, 0.4)
        box_(ctx, x - 20, PAD[0], x + 20, PAD[1], c1 if t < s2 else WHITE, kp, fill=0.25, w=2)
    label(ctx, clamp((t - s1 - 1.4) / 0.7), c1, (881, 1112), (950, 1170), "NEW FOOTING", anchor="r",
          a=gone(t, s2 + 0.2))
    label(ctx, clamp((t - s1 - 2.3) / 0.7), c1, (650, 1104), (580, 1170), "STUMP PADS", anchor="r",
          a=gone(t, s2 + 0.2))

    # ---- 2 stumps, bearers, joists, flooring, set level with the old floor
    cfl = c2 if t < s3 else WHITE
    floor_frame(ctx, OB[1], NF[1], NEW_STUMPS, mix(cfl, ORANGE, 0), 1.0 if t >= s2 else 0.0,
                kj=prog(t, s2 + 1.2, 0.8), kf=prog(t, s2 + 1.9, 0.8), ks=prog(t, s2 + 0.2, 1.0))
    klv = prog(t, s2 + 2.6, 0.5) * gone(t, s3 + 0.2, 0.4)
    if klv > 0:
        polyline(ctx, [(64, FL - 3), (NF[1], FL - 3)], klv, c2, 2.5, dash=[12, 8])
    label(ctx, clamp((t - s2 - 1.0) / 0.7), c2, (650, 1060), (590, 1170), "STUMPS + BEARERS", anchor="r",
          a=gone(t, s3 + 0.2))
    label(ctx, clamp((t - s2 - 2.6) / 0.7), c2, (760, FL - 3), (820, 900), "SAME FLOOR LEVEL", anchor="r",
          a=gone(t, s3 + 0.2))

    # ---- 3 the new wall frame (window framed in), ceiling joists back to the old wall
    k3 = prog(t, s3 + 0.3, 0.8)
    cfr = c3 if t < s4 else WHITE
    if k3 > 0:
        ytop = FL - (FL - NTP + 8) * k3
        stud(ctx, NF[0], NF[1], ytop, FL, cfr)
        if k3 >= 1:
            polyline(ctx, [(NF[0] - 2, NTP - 8), (NF[1] + 2, NTP - 8)], 1, cfr, 3)       # top plate
            box_(ctx, NF[0], WIN[0] - 14, NF[1], WIN[0], cfr, 1.0, fill=0.3, w=2)         # window head
            box_(ctx, NF[0], WIN[1], NF[1], WIN[1] + 8, cfr, 1.0, fill=0.3, w=2)          # sill trimmer
    kc = prog(t, s3 + 1.1, 0.9)
    if kc > 0:
        polyline(ctx, [(NF[0], NTP), (NF[0] - (NF[0] - OB[1]) * kc, NTP)], 1, cfr, 3)   # ceiling joist
    if t >= s3 + 0.3:
        text(ctx, "EXTENSION", 668, 975, 26, DIM, alpha=0.75 * prog(t, s3 + 0.6, 0.5) * gone(t, s5 + 0.2, 0.4),
             bold=True, anchor="c", spacing=2)
    label(ctx, clamp((t - s3 - 1.0) / 0.7), c3, (866, 790), (810, 600), "NEW FRAME", anchor="r",
          a=gone(t, s4 + 0.2))
    label(ctx, clamp((t - s3 - 1.8) / 0.7), c3, (OB[1] + 2, 880), (560, 880), "OLD WALL STAYS",
          a=gone(t, s4 + 0.2))

    # ---- 4 the new roof: rafters and sheets from the old wall to a new gutter, flashed in under the old roof
    k4 = prog(t, s4 + 0.8, 0.9)
    crf = c4 if t < s5 else WHITE
    if k4 > 0:
        xr = OB[1] + (936 - OB[1]) * k4
        polyline(ctx, [(OB[1], y_new(OB[1])), (xr, y_new(xr))], 1, crf, 3)                       # rafter
        polyline(ctx, [(OB[1], y_new(OB[1]) - 8), (xr, y_new(xr) - 8)], 1, crf, 2.5)              # roof sheet
        x = OB[1] + 14
        while x < xr - 6:
            polyline(ctx, [(x, y_new(x) - 8), (x, y_new(x) - 12)], 1, crf, 1.5, alpha=0.7)       # ribs
            x += 22
        if k4 >= 1:
            polyline(ctx, [(936, y_new(936) - 10), (936, y_new(936) + 6)], 1, crf, 3)            # fascia
            polyline(ctx, [(940, 738), (940, 758), (960, 758), (964, 738)], 1, crf, 2.5)         # new gutter
    kfl = prog(t, s4 + 1.8, 0.5)
    if kfl > 0:                                                                                  # flashing
        cfls = c4 if t < s5 else mix(WHITE, ORANGE, 0.35)
        pts = [(430, y_raf(430) - 22), (486, y_raf(486) - 22), (486, y_raf(486) - 10), (520, y_new(520) - 11)]
        polyline(ctx, pts, kfl, cfls, 3.5)
    label(ctx, clamp((t - s4 - 2.0) / 0.7), c4, (500, y_new(500) - 10), (620, 540), "FLASHED IN",
          a=gone(t, s5 + 0.2))
    label(ctx, clamp((t - s4 - 2.8) / 0.7), c4, (760, y_new(760) - 6), (850, 620), "NEW ROOF", anchor="r",
          a=gone(t, s5 + 0.2))

    # ---- 5 lock-up: brick veneer (window gap), window, the stamp
    k5 = prog(t, s5 + 0.1, 1.0)
    cbr = c5 if t < s6 else WHITE
    if k5 > 0:
        ytop = FOOT[0] - (FOOT[0] - y_new(NB[1]) - 2) * k5
        bricks(ctx, NB[0], NB[1], max(ytop, WIN[1]), FOOT[0], cbr)
        if ytop < WIN[0]:
            bricks(ctx, NB[0], NB[1], ytop, WIN[0], cbr)
    kwin = prog(t, s5 + 1.0, 0.5)
    if kwin > 0:
        box_(ctx, NF[1] + 1, WIN[0], NB[0] + 4, WIN[1], cbr, kwin, fill=0.4, w=2)                # window frame
        polyline(ctx, [((NF[1] + NB[0]) / 2 + 2, WIN[0] + 6), ((NF[1] + NB[0]) / 2 + 2, WIN[1] - 6)], 1,
                 mix(cbr, BLUE, 0.5), 2, alpha=kwin)
        polyline(ctx, [(NB[0], WIN[1] + 2), (NB[1] + 8, WIN[1] + 10)], 1, cbr, 3, alpha=kwin)    # sill
    stamp(ctx, "LOCKED UP", 668, 890, prog(t, s5 + 1.9, 0.35) * gone(t, s6 + 0.3, 0.5), ORANGE, fade=0.0)
    label(ctx, clamp((t - s5 - 0.8) / 0.7), c5, (891, 1040), (820, 1170), "BRICK VENEER", anchor="r",
          a=gone(t, s6 + 0.2))
    label(ctx, clamp((t - s5 - 1.3) / 0.7), c5, (877, 875), (820, 620), "WINDOWS", anchor="r",
          a=gone(t, s6 + 0.2))

    # ---- 6 props each side of the old wall (out again in step 8)
    kpo = gone(t, s8 + 0.3, 0.5)
    cp = c6 if t < s7 else DIM
    prop(ctx, 395, OTP + 4, cp, prog(t, s6 + 0.4, 0.5) * kpo, head=(40, 30))
    prop(ctx, 512, NTP + 2, cp, prog(t, s6 + 0.9, 0.5) * kpo, head=(30, 40))
    label(ctx, clamp((t - s6 - 1.2) / 0.7), c6, (395, 860), (300, 860), "PROPS", anchor="r",
          a=gone(t, s7 + 0.2))
    label(ctx, clamp((t - s6 - 1.9) / 0.7), c6, (512, 860), (600, 860), "BOTH SIDES", a=gone(t, s7 + 0.2))

    # ---- 7 the new beam and steel lintel go in, then the wall below them comes out
    kb = prog(t, s7 + 0.4, 0.5)
    cbm = mix(c7 if t < s8 else WHITE, ORANGE, hot)
    if kb > 0:
        box_(ctx, OF[0], OTP + 8, OF[1], OTP + 8 + (HEAD - OTP - 8) * kb, cbm, 1.0, fill=0.35, w=2.2)
    kl = prog(t, s7 + 0.8, 0.4)
    if kl > 0:
        polyline(ctx, [(OB[0] - 2, HEAD), (OB[0] - 2 + (OB[1] - OB[0] + 6) * kl, HEAD)], 1, cbm, 4.5)
        polyline(ctx, [(OB[0] - 2, HEAD), (OB[0] - 2, HEAD - 18 * kl)], 1, cbm, 3.5)
    detail_a(ctx, t, tl, prog(t, s7 + 0.2, 0.6) * gone(t, s8 - 0.45, 0.45))
    label(ctx, clamp((t - s7 - 2.0) / 0.7), c7, (OB[1] - 6, 940), (300, 1170), "WALL CUT OUT", anchor="r",
          a=gone(t, s8 + 0.2))

    # ---- 8 the floor joined through the opening, plaster and paint
    kj = prog(t, s8 + 0.8, 0.6)
    if kj > 0:
        box_(ctx, OF[0], FL, OF[0] + (OB[1] - OF[0]) * kj, JOIST[0], c8 if t < r0 else WHITE, 1.0, fill=0.4, w=2)
    kpl = prog(t, s8 + 1.4, 0.8)
    if kpl > 0:
        cpl = c8 if t < r0 else mix(WHITE, BLUE, 0.3)
        polyline(ctx, [(OB[1] + 2, NTP + 4), (NF[0] - 2, NTP + 4)], kpl, cpl, 2)               # new ceiling lining
        polyline(ctx, [(NF[0] - 3, NTP + 4), (NF[0] - 3, FL - 2)], kpl, cpl, 2)                # wall lining
        polyline(ctx, [(OF[0] - 3, HEAD + 3), (OB[1] + 3, HEAD + 3)], kpl, cpl, 2)             # bulkhead lining
    label(ctx, clamp((t - s8 - 1.0) / 0.7), c8, (OF[0] + 20, FL + 2), (300, 1170), "FLOOR JOINED", anchor="r",
          a=gone(t, r0 + 0.1))
    label(ctx, clamp((t - s8 - 1.9) / 0.7), c8, (640, NTP + 4), (560, 860), "PLASTER + PAINT",
          a=gone(t, r0 + 0.1))

    # ---- result: where the wall was (dashed, orange), the punchline in the top band
    if t >= r0:
        kr = prog(t, r0 + 0.2, 0.5) * gone(t, tl.end0 - 0.4, 0.4)
        if kr > 0:
            polyline(ctx, rect_pts(OF[0] - 2, HEAD + 4, OB[1] + 2, FL - 2), kr, ORANGE, 2.5, dash=[8, 6])
        pt = prog(t, r0 + 0.6, 0.5)
        if pt > 0:
            ctx.set_source_rgba(*BG, 0.9 * pt); ctx.rectangle(600, 520, 360, 54); ctx.fill()
            text(ctx, "WALL OUT LAST.", 780, 560, 38, ORANGE, alpha=pt, bold=True, anchor="c")


# ---------------------------------------------------------------- 3D model (mm)
def model3d():
    """A slice through the back of an old brick veneer house on stumps (left) and the new extension (right), cut
    square at the front so the section reads: floors on stumps and bearers, the old wall's opening under the new beam
    and steel lintel, the low-pitch roof flashed in under the old tiled roof. The old wall in the opening is marked
    removed() at order 7: the lock-up x-ray shows it still standing, the replay lifts it out as the beam goes in."""
    from engine.three_d import box, member, removed
    P = []
    Z0, Z1 = -2400, 2400                   # slice depth (the cut face is at Z1)
    ZO = -1300                             # the opening runs from here to the cut face
    g = box(-5300, 5300, -300, 0, -3200, 3000, 0, "ground"); g.base = True; P.append(g)

    def floor(x0, x1, stumps, o, joist_x1):
        for x in stumps:
            for z in (-1800, 0, 1800):
                P.append(box(x - 200, x + 200, -100, 100, z - 200, z + 200, 1 if o else 0, "concrete"))
                P.append(box(x - 60, x + 60, 100, 420, z - 60, z + 60, o, "timber"))
            P.append(box(x - 55, x + 55, 420, 520, Z0, Z1, o, "timber"))
        for z in range(Z0 + 150, Z1, 450):
            P.append(box(x0, joist_x1, 520, 580, z - 22, z + 22, o, "timber"))
        P.append(box(x0, x1, 580, 600, Z0, Z1, o, "board"))

    # ---- existing house (order 0): footing, floor, the old back wall around its opening, ceiling, tiled roof
    P.append(box(-200, 260, -200, 120, Z0, Z1, 0, "concrete"))
    floor(-4600, -90, (-3700, -2200, -700), 0, -90)
    P.append(box(-90, 0, 600, 3300, Z0, ZO, 0, "timber"))                                # old frame, beside the opening
    P.append(box(-90, 0, 3200, 3300, ZO, Z1, 0, "timber"))                               # old top plate over it
    P.append(box(40, 150, 120, 3150, Z0, ZO, 0, "brick"))                                # old brick veneer
    P.append(box(40, 150, 120, 600, ZO, Z1, 0, "brick"))                                 # below the floor
    P.append(box(40, 150, 2760, 3150, ZO, Z1, 0, "brick"))                               # over the opening
    # the old wall where the opening goes: standing until the beam goes in (step 7), then cut out
    P.append(removed(box(-90, 0, 600, 3200, ZO, Z1, 0, "timber"), 7))
    P.append(removed(box(40, 150, 600, 2760, ZO, Z1, 0, "brick"), 7))
    P.append(box(-4600, 0, 3300, 3340, Z0, Z1, 0, "board"))                              # old ceiling
    P.append(box(-4600, 150, 120, 3150, Z0 - 150, Z0 - 40, 0, "brick"))                  # old side wall (far side)
    P.append(box(-4600, -90, 600, 3300, Z0, Z0 + 15, 0, "board"))
    P.append(member((-4600, 3330 + 4600 * 0.41 + 140), (230, 3330 - 230 * 0.41 + 140), 200, Z0, Z1, 0, "brick"))

    # ---- 1 + 2 new footing, stumps, bearers, joists, flooring (level with the old floor)
    P.append(box(4040, 4460, -200, 120, Z0, Z1, 1, "concrete"))
    floor(150, 4190, (700, 2000, 3300), 2, 4100)

    # ---- 3 the new wall frame (window framed in) and ceiling joists
    WZ = (-1000, 1000)
    for z in range(Z0 + 50, Z1, 600):
        if WZ[0] < z < WZ[1]:
            P.append(box(4100, 4190, 645, 1500, z - 22, z + 22, 3, "timber"))
            P.append(box(4100, 4190, 2650, 2955, z - 22, z + 22, 3, "timber"))
        else:
            P.append(box(4100, 4190, 645, 2955, z - 22, z + 22, 3, "timber"))
    P.append(box(4100, 4190, 600, 645, Z0, Z1, 3, "timber"))
    P.append(box(4100, 4190, 2955, 3000, Z0, Z1, 3, "timber"))
    P.append(box(4100, 4190, 1455, 1500, WZ[0], WZ[1], 3, "timber"))
    P.append(box(4100, 4190, 2500, 2650, WZ[0], WZ[1], 3, "timber"))
    for z in range(Z0 + 300, Z1, 600):
        P.append(box(150, 4190, 3000, 3090, z - 22, z + 22, 3, "timber"))
    for x in range(450, 4100, 600):                                                      # far side wall frame
        P.append(box(x - 22, x + 22, 645, 2955, Z0 + 15, Z0 + 105, 3, "timber"))
    P.append(box(150, 4100, 600, 645, Z0 + 15, Z0 + 105, 3, "timber"))
    P.append(box(150, 4100, 2955, 3000, Z0 + 15, Z0 + 105, 3, "timber"))

    # ---- 4 the roof: rafters, sheets, gutter, the flashing up under the old tiles
    for z in range(Z0 + 300, Z1, 900):
        P.append(member((150, 3290), (4700, 3080), 140, z - 25, z + 25, 4, "timber"))
    P.append(member((150, 3380), (4700, 3170), 30, Z0, Z1, 4, "steel"))
    P.append(box(4700, 4860, 3020, 3170, Z0, Z1, 4, "steel"))
    P.append(member((-120, 3480), (520, 3365), 24, Z0, Z1, 4, "membrane"))

    # ---- 5 lock-up: brick veneer with the window gap, window
    P.append(box(4230, 4340, 120, 3060, Z0, WZ[0], 5, "brick"))
    P.append(box(4230, 4340, 120, 3060, WZ[1], Z1, 5, "brick"))
    P.append(box(4230, 4340, 120, 1500, WZ[0], WZ[1], 5, "brick"))
    P.append(box(4230, 4340, 2500, 3060, WZ[0], WZ[1], 5, "brick"))
    P.append(box(4195, 4225, 1500, 2500, WZ[0], WZ[1], 5, "glass"))
    P.append(box(150, 4340, 120, 3060, Z0 - 150, Z0 - 40, 5, "brick"))                   # far side wall bricks

    # ---- 7 the new beam in the old frame and the steel lintel under the bricks
    P.append(box(-90, 0, 2700, 3200, ZO - 150, Z1, 7, "timber"))
    P.append(box(40, 150, 2700, 2760, ZO - 150, Z1, 7, "steel"))

    # ---- 8 the floor joined through the opening, ceiling lining
    P.append(box(-90, 150, 580, 600, ZO, Z1, 8, "board"))
    P.append(box(150, 4100, 2975, 3000, Z0, Z1, 8, "board"))
    P.append(box(150, 4100, 645, 2955, Z0 + 105, Z0 + 120, 8, "board"))                  # far wall lining

    cfg = {"target": (0, 1700, 0), "yaw": 28, "pitch": 18, "dist": 30000, "scale": 2.3,
           "cy_hook": 1080, "cy_result": 830, "cy_cover": 985, "cover_scale": 0.85}
    return P, cfg
