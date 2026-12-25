"""045 Tiled roof: fascia + gutter, sarking, battens, tiles loaded, first row, row by row, clips, ridge capping (residential)."""
import math
from engine.blueprint import *

META = {
    "category": "residential",
    "title": "TILED ROOF",
    "subtitle": "RESIDENTIAL  //  TYPICAL AU METHOD",
    "dwg": "045",
    "drawing": "CONCRETE TILE ROOF",
    "section_label": "SECTION THROUGH THE ROOF  (NTS)",
    "hook": ["THESE ROOF", "TILES HANG ON", "LITTLE LUGS."],
    "hook_sub": "HOW A TILED ROOF GOES ON",
    "cover": ["THESE ROOF", "TILES HANG ON", "LITTLE LUGS."],
    "question": "Is your roof tiles or steel? Tell us below.",
    "hook_start": 1.0,                 # frame 0: the finished roof corner, top rows left off so the battens show
    "hook_hot": [5, 6],                # hook callout: the tiles
    "hook_tag": "ROOF TILES",
    "xray": [{"after_step": 3, "upto": 3, "hot": [3], "tag": "TILE BATTENS"},
             {"after_step": 6, "upto": 6, "hot": [6], "tag": "LAPPED TILES"}],   # 2nd 3D beat: rows laid
    "focus": {5: (540, 805, 1.0)},     # detail A sits in the top band
    "steps": [
        ("FASCIA + GUTTER", "The fascia is fixed to the truss ends. The gutter hangs off it."),
        ("SARKING", "Foil sarking rolls out over the trusses and laps into the gutter."),
        ("BATTENS", "Tile battens are fixed across the trusses at the gauge set by the tile."),
        ("LOADED", "Tiles are lifted up and spread in stacks so the frame shares the weight."),
        ("FIRST ROW", "The first row starts at the gutter. Lugs on each tile hook over a batten."),
        ("ROW BY ROW", "Each row laps over the one below, so water runs down and off."),
        ("CLIPS", "Clips or screws hold the tiles down against wind uplift."),
        ("RIDGE CAPPING", "Ridge caps are bedded along the top, then pointed to seal them."),
    ],
    "result_line": "HUNG, LAPPED, CLIPPED.",
    "result": "Every tile hangs on a batten. Rain runs from tile to tile and into the gutter.",
}

NARRATION = {
    "hook": "Every tile on this roof is hanging on little lugs.",
    "steps": [
        "First, the fascia is fixed to the truss ends. The gutter hangs off the fascia on brackets.",
        "Foil sarking rolls out over the trusses. Its bottom edge runs into the gutter.",
        "Tile battens are fixed across the trusses. Their spacing is set by the tile.",
        "The tiles are lifted onto the roof and spread out in stacks. That shares the weight across the frame.",
        "The first row starts at the gutter. Each tile has lugs on its back that hook over a batten.",
        "Row by row, the tiles go up the roof. Each row laps over the one below, so water runs off.",
        "Clips or screws hold the tiles down against the wind. How many depends on the wind rating.",
        "Finally, ridge caps are bedded along the top. Then they're pointed to seal them.",
    ],
    "result": "Every tile hangs on a batten. Rain runs from tile to tile, and down into the gutter.",
    "end": "Follow for more.",
}

CAPTION = """These roof tiles hang on little lugs 👇 How a tiled roof goes on.

Typical: many Australian houses have concrete or terracotta tile roofs on timber or steel trusses. The fascia goes on the truss ends first, and the gutter hangs off it on brackets. Sarking, usually a reflective foil laminate, is rolled across the trusses from the gutter up, lapped at each run, with its bottom edge running into the gutter so any water that gets under the tiles drains out. Tile battens are fixed across the trusses at the gauge set by the tile maker. The tiles are loaded onto the roof and spread in stacks so the weight is shared across the frame. Laying starts at the gutter. Each tile has lugs, or nibs, on its back that hook over a batten, and each row laps over the row below, with side interlocks between tiles. Tiles are mechanically fixed with clips, nails or screws in the pattern needed for the wind rating. Ridge and hip caps are bedded and pointed, commonly with a flexible pointing compound, and mechanically fixed where required.
Tile installation in Australia is covered by AS 2050. Batten size and gauge, fixing patterns and the minimum roof pitch come from the tile maker, the wind rating and the design.
Typical only. Your engineer's design governs.

#rooftiles #tiledroof #roofing #newhome #housebuild #construction #australia #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS): half a gable roof, eaves left
TH = math.radians(30)                  # drawn pitch (exaggerated so the roof fills the drawing)
CS, SN = math.cos(TH), math.sin(TH)
O = (160, 1070)                        # top of the truss top chord at its plumb-cut end
RX = 920                               # ridge line (the far slope is the same drawing mirrored about it)
RA = (RX - O[0]) / CS                  # slope length from the truss end to the ridge
CH = 30                                # top chord depth
BW, BH = 22, 18                        # batten width (along the slope) / height
TL_, TT = 128, 12                      # tile length (along the slope) / thickness
LUG = 8                                # lug: hangs down behind the batten
BAT = [34 + 104 * i for i in range(8)] + [836]   # batten positions along the slope (top course closer)
NB = len(BAT)
YB = 1022                              # bottom chord top
WALL = (300, 345)                      # wall frame (top plates + stud)
FAS = (132, 160, 1040, 1125)           # fascia x0, x1, top, bottom
GUT = (78, 132, 1052, 1100)            # gutter box
SOFFIT = 1118
STACKS = (2, 4, 6)                     # battens that get a stack of tiles in step 4


def P(a, h):
    """Point `a` px along the slope from the truss end, `h` px above the top chord's top face."""
    return (O[0] + a * CS - h * SN, O[1] - a * SN - h * CS)


def fill_poly(ctx, pts, col, alpha):
    ctx.set_source_rgba(*col, alpha); ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.fill()


def shape(ctx, pts, col, a, fill=0.15, w=2.2):
    if a <= 0: return
    fill_poly(ctx, pts, mix(BG, col, fill), 0.95 * a)
    polyline(ctx, pts + [pts[0]], 1, col, w, alpha=a)


def box_(ctx, x0, y0, x1, y1, col, a=1.0, fill=0.12, w=2.2):
    shape(ctx, rect_pts(x0, y0, x1, y1)[:4], col, a, fill, w)


def tile_pts(i, lift=0.0):
    """Tile i in section: top end hooked over batten i, bottom end resting on the tile below (or the fascia)."""
    hi = BAT[i] + BW + LUG
    lo = hi - TL_
    b = BH + TT if i > 0 else BH + 4
    return [P(lo, b + lift), P(hi, BH + lift), P(hi, BH + TT + lift), P(lo, b + TT + lift)], hi, lo


def tile(ctx, i, col, a, lift=0.0):
    if a <= 0: return
    pts, hi, lo = tile_pts(i, lift)
    shape(ctx, pts, col, a, fill=0.3)
    lug = [P(hi - LUG, BH + lift), P(hi, BH + lift), P(hi, BH - 12 + lift), P(hi - LUG, BH - 12 + lift)]
    shape(ctx, lug, col, a, fill=0.5, w=1.6)


def batten(ctx, i, col, a, dy=0.0):
    if a <= 0: return
    pts = [P(BAT[i], 2 + dy), P(BAT[i] + BW, 2 + dy), P(BAT[i] + BW, BH + dy), P(BAT[i], BH + dy)]
    shape(ctx, pts, col, a, fill=0.25, w=2)


def y_top_chord_bottom(x):
    return O[1] + CH / CS - (x - O[0]) * math.tan(TH)


def frame(ctx, a):
    """Existing structure: truss (top chord, bottom chord, webs), wall frame, ceiling, eave lining."""
    col = mix(WHITE, BLUE, 0.45)
    tc = [(O[0], O[1]), P(RA, 0), P(RA, -CH), (O[0], O[1] + CH / CS)]
    shape(ctx, tc, col, a, fill=0.1)
    box_(ctx, WALL[0] - 10, YB, RX, YB + 28, col, a, fill=0.1)                       # bottom chord
    for x0, x1 in ((620, 640), (790, 810)):                                       # webs
        shape(ctx, [(x0, YB), (x1, YB), (x1, y_top_chord_bottom(x1)), (x0, y_top_chord_bottom(x0))], col, a,
              fill=0.08, w=1.8)
    shape(ctx, [(640, YB), (660, YB), (810, y_top_chord_bottom(810) + 30), (790, y_top_chord_bottom(790) + 30)],
          col, a, fill=0.08, w=1.8)
    box_(ctx, WALL[0], YB + 28, WALL[1], YB + 58, col, a, fill=0.15)               # top plates
    box_(ctx, WALL[0] + 4, YB + 58, WALL[1] - 4, 1215, col, a, fill=0.08)          # stud
    box_(ctx, WALL[1], YB + 28, RX, YB + 36, col, a, fill=0.2, w=1.6)              # ceiling lining
    polyline(ctx, [(FAS[1], SOFFIT), (WALL[0], SOFFIT)], 1, col, 2, alpha=a)       # eave lining


def gutter(ctx, col, a, dy=0.0):
    if a <= 0: return
    x0, x1, y0, y1 = GUT
    pts = [(x1, y0 + dy), (x1, y1 + dy), (x0 + 6, y1 + dy), (x0, y0 + 10 + dy), (x0 - 6, y0 + 4 + dy)]
    fill_poly(ctx, pts, mix(BG, col, 0.15), 0.9 * a)
    polyline(ctx, pts, 1, col, 3, alpha=a)
    for bx in (92, 118):                                                          # bracket strap over the top
        polyline(ctx, [(bx, y0 + 2 + dy), (bx, y0 - 6 + dy), (x1 + 4, y0 - 6 + dy)], 1, col, 2, alpha=0.8 * a)


# ---------------------------------------------------------------- detail A: a tile's lug on its batten, close up
def detail_a(ctx, t, tl, k):
    a = detail_open(ctx, k, (90, 430, 560, 760), src=(*P(BAT[0] + BW, BH - 2), 34), title="DETAIL A",
                    tag="")
    if not a: return
    s5 = tl.s(5)
    text(ctx, "LUG ON BATTEN", 110, 462, 22, BLUE, bold=True, spacing=1)
    ctx.save()
    ctx.translate(300, 640); ctx.rotate(-TH)
    sc = 4.2
    col = WHITE
    # top chord + sarking (local x along the slope, y down = into the roof)
    fill_poly(ctx, rect_pts(-260, 8, 220, 60)[:4], mix(BG, mix(WHITE, BLUE, 0.45), 0.1), 0.95)
    polyline(ctx, rect_pts(-260, 8, 220, 60), 1, mix(WHITE, BLUE, 0.45), 2)
    polyline(ctx, [(-260, 4), (220, 4)], 1, mix(WHITE, BLUE, 0.6), 3)
    # batten
    fill_poly(ctx, rect_pts(-46, 4 - BH * sc / 1.6, 46, 4)[:4], mix(BG, col, 0.25), 0.95)
    polyline(ctx, rect_pts(-46, 4 - BH * sc / 1.6, 46, 4), 1, col, 2.5)
    btop = 4 - BH * sc / 1.6
    # tile: sits on the batten, lug hooks down behind (uphill of) it
    kt = prog(t, s5 + 0.9, 0.7)
    if kt > 0:
        dy = -60 * (1 - kt)
        tc = ORANGE
        tile_poly = [(-240, btop - 20 + dy), (80, btop + dy), (80, btop - 40 + dy), (-240, btop - 62 + dy)]
        fill_poly(ctx, tile_poly, mix(BG, tc, 0.3), 0.95 * kt)
        polyline(ctx, tile_poly + [tile_poly[0]], 1, tc, 2.5, alpha=kt)
        lug = [(46, btop + dy), (80, btop + dy), (80, btop + 34 + dy), (46, btop + 34 + dy)]
        fill_poly(ctx, lug, mix(BG, tc, 0.5), 0.95 * kt)
        polyline(ctx, lug + [lug[0]], 1, tc, 2.5, alpha=kt)
    ctx.restore()
    kl = prog(t, s5 + 1.6, 0.5)
    text(ctx, "TILE", 140, 560, 22, ORANGE, alpha=kl, bold=True)
    text(ctx, "LUG", 430, 540, 22, ORANGE, alpha=kl, bold=True)
    kb = prog(t, s5 + 0.6, 0.5)
    polyline(ctx, [(372, 696), (318, 650)], 1, WHITE, 1.5, alpha=kb)
    text(ctx, "BATTEN", 380, 712, 22, WHITE, alpha=kb, bold=True)
    detail_close(ctx, a)


# ---------------------------------------------------------------- drawing
def slope(ctx, t, tl, mirrored=False):
    """Everything that sits on one slope: sarking, battens, stacks, tiles, clips."""
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0
    hot = prog(t, r0 + 0.3, 0.5) * gone(t, tl.end0 - 0.6, 0.5) if t >= r0 else 0.0

    # ---- 2 sarking rolls up the slope (its bottom edge laps into the gutter)
    c2 = tl.col(2, t)
    kb = prog(t, s2 + 0.2, 1.6)
    if kb > 0:
        pts = ([] if mirrored else [(104, 1080), (FAS[0] + 2, FAS[2] + 4)]) + [P(a, 3) for a in (4, RA)]
        if mirrored: pts = [P(RA - 120, 3), P(RA, 3)]
        a_end = RA * kb
        if not mirrored:
            seg = [pts[0], pts[1], P(4, 3), P(max(4, a_end), 3)]
        else:
            seg = [P(RA - 120, 3), P(RA - 120 + 120 * kb, 3)]
        polyline(ctx, seg, 1, c2 if t < s3 else mix(WHITE, BLUE, 0.55), 3.5)

    # ---- 3 battens drop on, eaves to ridge
    c3 = tl.col(3, t)
    for i in range(NB):
        kt = prog(t, s3 + 0.2 + 0.16 * i, 0.4)
        bc = c3 if t < s4 else WHITE
        batten(ctx, i, bc, min(1, kt * 2), dy=30 * (1 - kt))

    # ---- 4 stacks of tiles land on the battens (each goes as the rows reach it)
    c4 = tl.col(4, t)
    for j, bi in enumerate(STACKS):
        ks = prog(t, s4 + 0.3 + 0.35 * j, 0.5)
        if ks <= 0: continue
        ka = gone(t, s6 + 0.3 + 0.32 * (bi - 1), 0.3)
        if ka <= 0: continue
        for m in range(4):
            tile(ctx, bi, c4 if t < s5 else mix(WHITE, BLUE, 0.3), min(1, ks * 2) * ka,
                 lift=TT * m + 90 * (1 - ks))

    # ---- 5 first row, 6 the rest row by row, 7 clips
    c5, c6, c7 = tl.col(5, t), tl.col(6, t), tl.col(7, t)
    for i in range(NB):
        k = prog(t, s5 + 0.5, 0.6) if i == 0 else prog(t, s6 + 0.2 + 0.32 * (i - 1), 0.4)
        if k <= 0: continue
        if i == 0: col = c5 if t < s6 else WHITE
        else: col = c6 if t < s7 else WHITE
        col = mix(col, ORANGE, hot)
        tile(ctx, i, col, min(1, k * 2), lift=50 * (1 - k))
        kc = prog(t, s7 + 0.3 + 0.12 * i, 0.3)
        if kc > 0:                                                            # clip: from the batten, over the tail
            pts, hi, lo = tile_pts(i)
            b = BH + TT if i > 0 else BH + 4
            cc = c7 if t < s8 else mix(WHITE, BLUE, 0.3)
            polyline(ctx, [P(lo + 12, b + TT + 4), P(lo - 3, b + TT + 4), P(lo - 3, b - 2), P(lo + 6, b - 2)],
                     1, cc, 3, alpha=kc)


def ridge(ctx, t, tl):
    s8 = tl.s(8)
    c8 = tl.col(8, t)
    kb = prog(t, s8 + 0.3, 0.6)
    top = P(RA, BH + TT)[1]
    if kb > 0:                                                                # mortar bed
        bed = [(RX - 64, top + 26), (RX, top - 4), (RX + 64, top + 26), (RX + 64, top + 8), (RX - 64, top + 8)]
        bed = [(RX - 62, top + 30), (RX, top), (RX + 62, top + 30), (RX + 46, top - 10), (RX - 46, top - 10)]
        fill_poly(ctx, bed, mix(BG, mix(WHITE, BLUE, 0.3), 0.35), 0.95 * kb)
        draw_concrete(ctx, concrete_points(4511, RX - 40, top - 8, RX + 40, top + 14, 10), BLUE, 0.6 * kb)
    kc = prog(t, s8 + 0.8, 0.6)
    if kc > 0:                                                                # ridge cap drops on
        dy = -70 * (1 - kc)
        cc = c8 if t < tl.res0 else WHITE
        ctx.new_path(); ctx.arc(RX, top + 34 + dy, 82, math.radians(205), math.radians(335))
        ctx.set_source_rgba(*cc, kc); ctx.set_line_width(12); ctx.stroke()
    kp = prog(t, s8 + 1.8, 0.5)
    if kp > 0:                                                                # pointing along the cap's edges
        for sx in (-1, 1):
            ang = math.radians(205 if sx < 0 else 335)
            px, py = RX + 82 * math.cos(ang), top + 34 + 82 * math.sin(ang)
            polyline(ctx, [(px - 10 * sx, py - 4), (px + 8 * sx, py + 10)], kp, c8, 6)


def draw_section(ctx, t, tl):
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0
    k0 = prog(t, s1 - 0.3, 0.5)
    if k0 <= 0: return

    frame(ctx, k0)
    ctx.save(); ctx.translate(2 * RX, 0); ctx.scale(-1, 1)                    # far slope, mirrored
    shape(ctx, [(O[0], O[1]), P(RA, 0), P(RA, -CH), (O[0], O[1] + CH / CS)], mix(WHITE, BLUE, 0.45), k0, fill=0.1)
    ctx.restore()

    # ---- 1 fascia, then the gutter on its brackets
    c1 = tl.col(1, t)
    kf = prog(t, s1 + 0.2, 0.6)
    box_(ctx, FAS[0], FAS[2] - 40 * (1 - kf), FAS[1], FAS[3] - 40 * (1 - kf), c1 if t < s2 else WHITE, kf, fill=0.25)
    kg = prog(t, s1 + 0.9, 0.6)
    gutter(ctx, c1 if t < s2 else WHITE, kg, dy=-50 * (1 - kg))
    label(ctx, clamp((t - s1 - 1.0) / 0.7), c1, (FAS[0] + 14, FAS[2] + 30), (150, 900), "FASCIA", a=gone(t, s2 + 0.2))
    label(ctx, clamp((t - s1 - 1.7) / 0.7), c1, (104, GUT[3] - 4), (150, 1185), "GUTTER", a=gone(t, s2 + 0.2))

    # ---- the two slopes
    slope(ctx, t, tl)
    ctx.save(); ctx.translate(2 * RX, 0); ctx.scale(-1, 1)
    ctx.new_path(); ctx.rectangle(2 * RX - 1030, 380, 1030 - RX, 900); ctx.clip()      # only the far slope's top
    slope(ctx, t, tl, mirrored=True)
    ctx.restore()
    ridge(ctx, t, tl)

    c2 = tl.col(2, t)
    label(ctx, clamp((t - s2 - 1.0) / 0.7), c2, P(300, 3), (150, 700), "FOIL SARKING", a=gone(t, s3 + 0.2))
    label(ctx, clamp((t - s2 - 1.7) / 0.7), c2, (112, 1074), (150, 1185), "INTO THE GUTTER", a=gone(t, s3 + 0.2))

    c3 = tl.col(3, t)
    label(ctx, clamp((t - s3 - 1.0) / 0.7), c3, P(BAT[2] + BW / 2, BH), (150, 700), "TILE BATTENS",
          a=gone(t, s4 + 0.2))
    label(ctx, clamp((t - s3 - 1.8) / 0.7), c3, P(BAT[6] + BW / 2, BH), (930, 560), "GAUGE SET BY THE TILE",
          anchor="r", a=gone(t, s4 + 0.2))

    c4 = tl.col(4, t)
    label(ctx, clamp((t - s4 - 1.2) / 0.7), c4, P(BAT[STACKS[1]] + 10, BH + 4 * TT + 6), (150, 700),
          "SPREAD IN STACKS", a=gone(t, s5 + 0.2))

    c5 = tl.col(5, t)
    detail_a(ctx, t, tl, prog(t, s5 + 0.4, 0.6) * gone(t, s6 - 0.45, 0.45))
    label(ctx, clamp((t - s5 - 1.4) / 0.7), c5, P(-30, BH + 14), (150, 1185), "STARTS AT THE GUTTER",
          a=gone(t, s6 + 0.2))

    c6 = tl.col(6, t)
    lap_a = BAT[3] + BW + LUG - TL_ + 10
    label(ctx, clamp((t - s6 - 1.4) / 0.7), c6, P(lap_a, BH + 2 * TT + 2), (150, 700), "EACH ROW LAPS",
          a=gone(t, s7 + 0.2))
    label(ctx, clamp((t - s6 - 2.2) / 0.7), c6, P(BAT[7] + BW + 4, BH - 6), (930, 560), "LUGS OVER BATTENS",
          anchor="r", a=gone(t, s7 + 0.2))

    # ---- 7 wind uplift arrows, held down by the clips
    c7 = tl.col(7, t)
    for j, aa in enumerate((250, 480, 700)):
        kw = prog(t, s7 + 0.2 + 0.2 * j, 0.5) * gone(t, s8 - 0.2, 0.4)
        if kw <= 0: continue
        x, y = P(aa, BH + 2 * TT + 30)
        L = 110 * kw
        ux, uy = -SN, -CS                                                     # straight up off the roof
        ex, ey = x + L * ux, y + L * uy
        wc = mix(WHITE, BLUE, 0.3)
        polyline(ctx, [(x, y), (ex, ey)], 1, wc, 5, alpha=kw)
        px, py = -uy, ux                                                      # arrow head
        fill_poly(ctx, [(ex + 16 * ux, ey + 16 * uy), (ex + 12 * px, ey + 12 * py), (ex - 12 * px, ey - 12 * py)], wc, kw)
    label(ctx, clamp((t - s7 - 1.0) / 0.7), c7, P(BAT[1] + BW + LUG - TL_ - 3, BH + TT + 10), (150, 700),
          "CLIPS", a=gone(t, s8 + 0.2))
    label(ctx, clamp((t - s7 - 1.6) / 0.7), mix(WHITE, BLUE, 0.3), P(700, BH + 2 * TT + 130), (930, 560),
          "WIND UPLIFT", anchor="r", a=gone(t, s8 + 0.2))

    # ---- 8 ridge labels
    c8 = tl.col(8, t)
    top = P(RA, BH + TT)[1]
    label(ctx, clamp((t - s8 - 1.2) / 0.7), c8, (RX - 30, top - 44), (930, 470), "RIDGE CAP", anchor="r",
          a=gone(t, r0 + 0.1))
    label(ctx, clamp((t - s8 - 2.0) / 0.7), c8, (RX + 56, top + 4), (930, 1185), "BEDDED + POINTED", anchor="r",
          a=gone(t, r0 + 0.1))

    # ---- result
    if t >= r0:
        pt = prog(t, r0 + 0.6, 0.5)
        if pt > 0:
            ctx.set_source_rgba(*BG, 0.9 * pt); ctx.rectangle(290, 560, 500, 54); ctx.fill()
            text(ctx, "HUNG, LAPPED, CLIPPED.", 540, 600, 38, ORANGE, alpha=pt, bold=True, anchor="c")


# ---------------------------------------------------------------- 3D model (mm)
def model3d():
    """A corner of a tiled roof: wall frame, trusses, fascia and gutter, sarking, battens and tiles. The top rows at
    the near end are left off so the battens and sarking show; ridge caps along the top."""
    from engine.three_d import box, member
    P3 = []
    th = math.radians(24)
    c, s = math.cos(th), math.sin(th)
    ZL = 3000                              # length of roof shown (z)
    TOP = 2400                             # top of the wall plates
    RXm = 2600                             # ridge, measured from the wall's outside face (x = 0)
    E = -500                               # eave: truss end
    Y0 = TOP + 220 - (0 - E) * math.tan(th)        # top chord top at the truss end
    def S(a, h):                           # a mm along the slope from the truss end, h mm above the top chord
        return (E + a * c - h * s, Y0 + a * s + h * c)
    RAm = (RXm - E) / c
    g_ = box(-800, RXm + 400, -200, 0, -250, ZL + 250, 0, "concrete"); g_.base = True; P3.append(g_)
    # wall frame (existing): plates and studs
    P3.append(box(0, 90, 0, 45, 0, ZL, 0, "timber"))
    P3.append(box(0, 90, TOP - 90, TOP, 0, ZL, 0, "timber"))
    for z in range(0, ZL + 1, 600):
        zz = min(max(z, 23), ZL - 23)
        P3.append(box(0, 90, 45, TOP - 90, zz - 23, zz + 23, 0, "timber"))
    # trusses (existing): top chord, bottom chord, two webs, at 600 centres
    for z in range(0, ZL + 1, 600):
        zz = min(max(z, 18), ZL - 18)
        P3.append(member(S(0, -45), S(RAm, -45), 90, zz - 18, zz + 18, 0, "timber"))
        P3.append(member((0, TOP + 45), (RXm, TOP + 45), 90, zz - 18, zz + 18, 0, "timber"))
        for xw in (1300, 2000):
            yt = S((xw - E) / c, -90)[1]
            P3.append(member((xw, TOP + 90), (xw, yt), 70, zz - 18, zz + 18, 0, "timber"))
    # 1 fascia + gutter
    fx = E
    P3.append(box(fx - 25, fx, Y0 - 230, Y0 + 30, -100, ZL + 100, 1, "steel"))
    P3.append(box(fx - 160, fx - 25, Y0 - 170, Y0 - 150, -100, ZL + 100, 1, "steel"))          # gutter sole
    P3.append(box(fx - 175, fx - 155, Y0 - 170, Y0 - 40, -100, ZL + 100, 1, "steel"))          # gutter front
    # 2 sarking (a thin skin on the top chords)
    P3.append(member(S(0, 3), S(RAm, 3), 6, -100, ZL + 100, 2, "membrane"))
    # 3 battens across the trusses
    G = 340
    bats = [120 + G * i for i in range(int((RAm - 300) / G) + 1)]
    for a in bats:
        P3.append(member(S(a, 25), S(a + 50, 25), 38, -100, ZL + 100, 3, "timber"))
    # 5/6 tiles: each hangs from its batten, laps the one below; top rows left off at the near end
    TLm, TW = 420, 300                     # tile length, cover width
    for i, a in enumerate(bats):
        hi = a + 50 + 15
        lo = hi - TLm
        for j in range(ZL // TW):
            z0 = j * TW
            if i >= len(bats) - 4 and j >= (ZL // TW) - 2 * (i - (len(bats) - 5)): continue   # cut-away steps
            P3.append(member(S(lo, 44 + 30 + 12), S(hi, 44 + 15), 28, z0 + 4, z0 + TW - 4,
                             5 if i == 0 else 6, "precast"))
    # the far slope's top (mirrored about the ridge): top chords, sarking, two battens and two rows of tiles
    def F(a, h):
        x, y = S(a, h); return (2 * RXm - x, y)
    a_f = RAm - 700
    for z in range(0, ZL + 1, 600):
        zz = min(max(z, 18), ZL - 18)
        P3.append(member(F(a_f, -45), F(RAm, -45), 90, zz - 18, zz + 18, 0, "timber"))
    P3.append(member(F(a_f, 3), F(RAm, 3), 6, -100, ZL + 100, 2, "membrane"))
    for a in bats[-2:]:
        P3.append(member(F(a, 25), F(a + 50, 25), 38, -100, ZL + 100, 3, "timber"))
        hi = a + 65
        for j in range(ZL // TW):
            P3.append(member(F(hi - TLm, 86), F(hi, 59), 28, j * TW + 4, j * TW + TW - 4, 6, "precast"))
    # 8 ridge caps
    yr = S(RAm, 0)[1]
    for j in range(0, ZL, 450):
        P3.append(box(RXm - 160, RXm + 160, yr + 60, yr + 160, j + 5, j + 445, 8, "precast"))
    cfg = {"target": (1000, 2400, ZL / 2), "yaw": 30, "pitch": 32, "dist": 14000, "scale": 1.75,
           "cy_hook": 1080, "cy_result": 830, "cy_cover": 985, "cover_scale": 0.85}
    return P3, cfg
