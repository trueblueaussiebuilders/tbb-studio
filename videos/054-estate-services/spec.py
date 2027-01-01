"""054 New estate services: topsoil stripped and the road box cut, the sewer main first (deepest) with a branch into
the block, the stormwater drain with its own connection, the water main with a service to the front of the block,
kerb and channel and crushed rock, power and NBN in a shared trench up to a pillar, asphalt and footpath, then every
connection capped and marked at the empty block (civil)."""
import math
from engine.blueprint import *

META = {
    "category": "civil",
    "title": "NEW ESTATE BLOCK",
    "subtitle": "CIVIL  //  TYPICAL AU METHOD",
    "dwg": "054",
    "drawing": "NEW ESTATE SERVICES",
    "section_label": "SECTION ACROSS THE STREET AND BLOCK  (NTS)",
    "hook": ["THIS EMPTY BLOCK", "IS ALREADY", "PLUMBED IN."],
    "hook_sub": "WHAT GOES IN BEFORE THE HOUSE",
    "cover": ["THIS EMPTY BLOCK", "IS ALREADY", "PLUMBED IN."],
    "question": "Bought a block in a new estate? Tell us below.",
    "hook_start": 1.0,                 # frame 0: the finished street, the pipes into the block glowing
    "hook_hot": [2, 3, 4],             # hook callout: the sewer, stormwater and water pipes
    "hook_tag": "PIPES WAITING",
    "xray": {"after_step": 4, "upto": 4, "hot": [2, 3, 4], "tag": "PIPES FIRST", "secs": 2.2},    # step 4 is short: its work is done by 1.6s,
    "steps": [
        ("STRIPPED", "Topsoil is stripped and the street is cut down to level."),
        ("SEWER FIRST", "The sewer main goes in first. It's the deepest, with a branch to each block."),
        ("STORMWATER", "The stormwater drain goes in, with its own connection to each block."),
        ("WATER", "The water main goes in, with a service pipe to the front of each block."),
        ("KERB + BASE", "Kerb and channel are poured. Crushed rock goes down for the road."),
        ("POWER + NBN", "Power and NBN conduits share one trench in the nature strip."),
        ("SEALED", "The road is sealed with asphalt and the footpath is poured."),
        ("READY", "Every connection is capped at the block and marked."),
    ],
    "result_line": "READY TO CONNECT.",
    "result": "The services were in before the house was even designed.",
}

# sound cues (engine audio.spec_cues): the sewer main and the stormwater pipe laid, the marker post going in;
# the "LOT READY" stamp gets its thud from the engine
SFX_CUES = [(2, 0.6, "clack"), (3, 0.4, "clack"), (8, 0.8, "clack")]

NARRATION = {
    "hook": "This empty block is already plumbed in. The pipes came before the house.",
    "steps": [
        "First, the topsoil is stripped, and the street is cut down to level.",
        "The sewer main usually goes in first. It's the deepest pipe, with a branch into every block.",
        "Next comes the stormwater drain, with its own connection into each block.",
        "Then the water main, with a service pipe to the front of each block.",
        "The kerb and channel are poured. Then crushed rock goes down for the road.",
        "Power and NBN conduits share one trench, in the nature strip.",
        "The road is sealed with asphalt, and the footpath is poured.",
        "Every connection is capped at the block, and marked.",
    ],
    "result": "The pipes were there before the house was even designed. The builder just connects to what's waiting.",
    "end": "Follow for more.",
}

CAPTION = """This empty block is already plumbed in 👇 What goes in under a new estate street before anyone builds.

Typical: in a new Australian housing estate the developer's civil contractor builds the streets and services before the blocks are titled and sold. The topsoil is stripped and the road and blocks are cut and filled to the design levels. The deepest services usually go in first: the sewer main, with a property connection branch run into each block and capped, then the stormwater drains and pits, often with a connection for each block as its legal point of discharge. The water main goes in next with a service to the front of each block, and many Melbourne growth areas add a second, purple recycled water main. Kerb and channel are poured, the road is built up in compacted crushed rock and sealed with asphalt, and footpaths go in. Power and NBN conduits usually share one trench in the nature strip, with pillars and pits along the frontages. Each connection is capped and marked, so the house builder connects to what's already there. The water authority, council, power distributor and NBN each set their own standards, and the layout varies from estate to estate.
Typical only. Your engineer's design governs.

#landdevelopment #civilconstruction #newestate #plumbing #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS): section across street + block
GL = 740                               # finished surface of the block and the nature strip (kerb top)
TOP0 = 716                             # natural surface before the topsoil is stripped
RS = 766                               # road surface (asphalt top) and channel
SUB = 850                              # road subgrade (bottom of the road box)
BND = 330                              # title boundary: the block on the left, the street on the right
KERB = [(650, GL), (688, GL), (697, RS), (760, RS), (760, GL + 48), (650, GL + 48)]
FP = (450, 560)                        # footpath
SWR = (880, 1130, 22)                  # sewer main (x, y, r): the deepest
SW_RISER = 200                         # sewer branch riser in the block
STM = (730, 960, 26)                  # stormwater drain under the channel
STM_END = (260, 870)                   # stormwater connection's capped end in the block
WTR = (605, 800, 12)                   # water main
WTR_END = 310                          # water service at the front of the block
TR = (372, 412, 846)                   # shared trench (x0, x1, bottom)
DUCTS = ((383, 824), (401, 824))       # power and NBN conduits
PIL = (338, 366, 680)                  # electrical pillar (x0, x1, top)
POST = 264                             # marker post beside the sewer riser
DIM = mix(WHITE, BLUE, 0.45)

FP_PTS = concrete_points(5401, FP[0], GL, FP[1], GL + 16, 14)
KERB_PTS = concrete_points(5402, 650, GL, 760, GL + 48, 30,
                           inside=lambda x, y: y > GL + (x - 688) * 2.9 if x > 688 else True)
ROCK_PTS = gravel(5403, 700, RS + 14, 1020, SUB - 4, 70)


def fill_poly(ctx, pts, col, alpha):
    ctx.set_source_rgba(*col, alpha); ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.fill()


def box_(ctx, x0, y0, x1, y1, col, a=1.0, fill=0.12, w=2.2):
    if a <= 0: return
    fill_poly(ctx, rect_pts(x0, y0, x1, y1)[:4], mix(BG, col, fill), 0.95 * a)
    polyline(ctx, rect_pts(x0, y0, x1, y1), 1, col, w, alpha=a)


def pipe_end(ctx, x, y, r, col, a=1.0, k=1.0):
    """A pipe cut square by the section: filled ring, grows in with k."""
    if a <= 0 or k <= 0: return
    rr = r * (0.4 + 0.6 * k)
    ctx.set_source_rgba(*mix(BG, col, 0.22), 0.95 * a); ctx.new_path(); ctx.arc(x, y, rr, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(2.5); ctx.new_path(); ctx.arc(x, y, rr, 0, 2 * math.pi)
    ctx.stroke()
    ctx.set_line_width(1.4); ctx.new_path(); ctx.arc(x, y, rr * 0.72, 0, 2 * math.pi); ctx.stroke()
    ctx.new_path()


def pipe_run(ctx, p0, p1, w, col, a=1.0, k=1.0):
    """A pipe seen along its length (two lines w px apart, filled), drawn from p0 towards p1 as k goes 0 -> 1."""
    if a <= 0 or k <= 0: return
    x0, y0 = p0; x1 = p0[0] + (p1[0] - p0[0]) * k; y1 = p0[1] + (p1[1] - p0[1]) * k
    L = math.hypot(x1 - x0, y1 - y0) or 1
    nx, ny = -(y1 - y0) / L * w / 2, (x1 - x0) / L * w / 2
    pts = [(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)]
    fill_poly(ctx, pts, mix(BG, col, 0.22), 0.95 * a)
    polyline(ctx, [pts[0], pts[1]], 1, col, 2.2, alpha=a)
    polyline(ctx, [pts[3], pts[2]], 1, col, 2.2, alpha=a)


def cap(ctx, x, y, w, col, a=1.0, vertical=True):
    """A pipe's end cap: a short thick bar across the pipe."""
    if a <= 0: return
    if vertical: polyline(ctx, [(x - w / 2 - 3, y), (x + w / 2 + 3, y)], 1, col, 5, alpha=a)
    else: polyline(ctx, [(x, y - w / 2 - 3), (x, y + w / 2 + 3)], 1, col, 5, alpha=a)


def trench(ctx, x0, x1, y0, y1, col, dig, fill):
    """A trench dug (dashed outline, cleared ground) as dig goes 0 -> 1, then backfilled as fill goes 0 -> 1."""
    if dig <= 0 or fill >= 1: return
    yb = y0 + (y1 - y0) * dig
    fill_poly(ctx, rect_pts(x0, y0 + 1, x1, yb)[:4], BG, 0.9 * (1 - fill))
    polyline(ctx, [(x0, y0), (x0, yb), (x1, yb), (x1, y0)], 1, col, 2, alpha=1 - fill, dash=[8, 6])


# ---------------------------------------------------------------- drawing
def draw_section(ctx, t, tl):
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0
    k0 = prog(t, s1 - 0.3, 0.5)
    if k0 <= 0: return
    c1, c2, c3, c4 = tl.col(1, t), tl.col(2, t), tl.col(3, t), tl.col(4, t)
    c5, c6, c7, c8 = tl.col(5, t), tl.col(6, t), tl.col(7, t), tl.col(8, t)
    hot = prog(t, r0 + 0.3, 0.5) * gone(t, tl.end0 - 0.6, 0.5) if t >= r0 else 0.0

    # ---- ground: hatched below the finished levels; step 1 strips the topsoil and cuts the road box out of it
    kts = prog(t, s1 + 0.2, 1.0)                                       # topsoil stripped
    kbox = prog(t, s1 + 1.1, 0.8)                                      # road box cut
    earth_hatch(ctx, 20, GL + 4, 1060, 1420, BLUE, 0.22 * k0)          # runs past the clip: no edge on screen
    if kts < 1:                                                        # the topsoil layer over everything
        fill_poly(ctx, rect_pts(20, TOP0, 1060, GL)[:4], mix(BG, c1, 0.14), 0.95 * k0 * (1 - kts))
        polyline(ctx, [(20, TOP0), (1060, TOP0)], 1, c1 if t >= s1 else DIM, 2.5, alpha=k0 * (1 - kts))
        x = 30
        while x < 1060:                                                # grass tufts on the old surface
            polyline(ctx, [(x, TOP0), (x + 4, TOP0 - 8)], 1, DIM, 1.5, alpha=0.6 * k0 * (1 - kts))
            x += 46
    if kbox > 0:                                                       # the road box, dug down to subgrade
        yb = GL + (SUB - GL) * kbox
        fill_poly(ctx, rect_pts(698, GL + 1, 1060, yb)[:4], BG, 0.97)
        if t < s5:
            polyline(ctx, [(698, GL), (698, yb), (1060, yb)], 1, c1 if t < s2 else DIM, 2, dash=[8, 6])
    polyline(ctx, [(20, GL), (698, GL)], k0 * kts, DIM, 2.5)              # the cut surface
    # the title boundary and the block
    kb = k0 * prog(t, s1 + 0.6, 0.5)
    polyline(ctx, [(BND, GL - 100), (BND, 1200)], kb, DIM, 1.6, alpha=0.7, dash=[14, 6, 3, 6])
    text(ctx, "BOUNDARY", BND, GL - 112, 22, DIM, alpha=0.8 * kb * gone(t, s4 + 1.0, 0.4), bold=True, anchor="c", spacing=2)
    text(ctx, "EMPTY BLOCK", 172, GL - 60, 24, DIM, alpha=0.75 * kb * gone(t, s5 - 0.2, 0.4), bold=True, anchor="c", spacing=2)
    text(ctx, "STREET", 860, GL - 40, 26, DIM, alpha=0.75 * kb * gone(t, s5 + 0.2, 0.4), bold=True, anchor="c",
         spacing=2)
    label(ctx, clamp((t - s1 - 0.9) / 0.7), c1, (380, TOP0 + 12), (420, GL - 150), "TOPSOIL OFF", a=gone(t, s2 + 0.2))
    label(ctx, clamp((t - s1 - 1.9) / 0.7), c1, (760, SUB - 2), (790, GL - 150), "ROAD BOX", anchor="r",
          a=gone(t, s2 + 0.2))

    # ---- 2 the sewer main (deepest) in its own trench, a branch into the block, a riser at the block
    cs = mix(c2 if t < s3 else WHITE, ORANGE, hot)
    trench(ctx, SWR[0] - 34, SWR[0] + 34, SUB, SWR[1] + 34, c2, prog(t, s2 + 0.05, 0.5), prog(t, s3 + 0.1, 0.5))
    pipe_end(ctx, SWR[0], SWR[1], SWR[2], cs, 1.0 if t >= s2 + 0.5 else 0.0, prog(t, s2 + 0.5, 0.3))
    kbr = prog(t, s2 + 1.0, 1.0)
    pipe_run(ctx, (SWR[0] - 18, SWR[1] - 10), (SW_RISER, 990), 12, cs, 1.0, kbr)
    kr = prog(t, s2 + 1.95, 0.4)
    if kr > 0:
        pipe_run(ctx, (SW_RISER, 996), (SW_RISER, GL - 4), 12, cs, 1.0, kr)
    cap(ctx, SW_RISER, GL - 4, 12, mix(cs, ORANGE, prog(t, s8 + 0.3, 0.4) * gone(t, r0, 0.3)),
        prog(t, s2 + 2.3, 0.3))
    dim_v(ctx, 990, RS, SWR[1], "DEEPEST", prog(t, s2 + 2.4, 0.6) * gone(t, s3 + 0.2, 0.4), c2)
    label(ctx, clamp((t - s2 - 0.8) / 0.7), c2, (SWR[0], SWR[1] + SWR[2]), (950, 1172), "SEWER MAIN", anchor="r",
          a=gone(t, s3 + 0.2))
    label(ctx, clamp((t - s2 - 1.7) / 0.7), c2, (440, 1037), (440, 1172), "BRANCH TO BLOCK", a=gone(t, s3 + 0.2))

    # ---- 3 the stormwater drain under the channel, a connection into the block
    cd = mix(c3 if t < s4 else WHITE, ORANGE, hot)
    trench(ctx, STM[0] - 38, STM[0] + 38, SUB if STM[0] > 698 else GL, STM[1] + 38, c3, prog(t, s3 + 0.05, 0.4),
           prog(t, s4 + 0.1, 0.5))
    pipe_end(ctx, STM[0], STM[1], STM[2], cd, 1.0 if t >= s3 + 0.4 else 0.0, prog(t, s3 + 0.4, 0.3))
    kd = prog(t, s3 + 0.9, 1.0)
    pipe_run(ctx, (STM[0] - 24, STM[1] - 6), STM_END, 10, cd, 1.0, kd)
    cap(ctx, STM_END[0], STM_END[1], 10, mix(cd, ORANGE, prog(t, s8 + 0.3, 0.4) * gone(t, r0, 0.3)),
        prog(t, s3 + 1.9, 0.3), vertical=False)
    label(ctx, clamp((t - s3 - 0.7) / 0.7), c3, (STM[0], STM[1] + STM[2]), (700, 1172), "STORMWATER", anchor="r",
          a=gone(t, s4 + 0.2))
    label(ctx, clamp((t - s3 - 1.6) / 0.7), c3, (480, 911), (430, 1172), "DRAIN TO BLOCK", anchor="r",
          a=gone(t, s4 + 0.2))

    # ---- 4 the water main in the nature strip, a service to the front of the block
    cw = mix(c4 if t < s5 else WHITE, ORANGE, hot)
    trench(ctx, WTR[0] - 22, WTR[0] + 22, GL, WTR[1] + 24, c4, prog(t, s4 + 0.05, 0.4), prog(t, s5 + 0.1, 0.5))
    pipe_end(ctx, WTR[0], WTR[1], WTR[2], cw, 1.0 if t >= s4 + 0.2 else 0.0, prog(t, s4 + 0.2, 0.3))
    kws = prog(t, s4 + 0.45, 0.6)
    pipe_run(ctx, (WTR[0] - 12, WTR[1] - 4), (WTR_END, 788), 6, cw, 1.0, kws)
    kwv = prog(t, s4 + 1.05, 0.35)
    if kwv > 0:
        pipe_run(ctx, (WTR_END, 791), (WTR_END, GL - 6), 6, cw, 1.0, kwv)
        box_(ctx, WTR_END - 12, GL - 14, WTR_END + 12, GL,
             mix(cw, ORANGE, prog(t, s8 + 0.3, 0.4) * gone(t, r0, 0.3)), kwv, fill=0.3, w=2)
    label(ctx, clamp((t - s4 - 0.35) / 0.6), c4, (WTR[0], WTR[1] - WTR[2]), (640, GL - 150), "WATER MAIN",
          a=gone(t, s5 + 0.2))
    label(ctx, clamp((t - s4 - 0.95) / 0.6), c4, (WTR_END, GL - 14), (290, GL - 180), "WATER SERVICE",
          a=gone(t, s5 + 0.2))

    # ---- 5 kerb and channel, crushed rock in the road box
    cK = c5 if t < s6 else WHITE
    kk = prog(t, s5 + 0.2, 0.8)
    if kk > 0:
        ctx.save(); ctx.rectangle(640, GL + 48 - 60 * kk, 130, 60 * kk + 2); ctx.clip()
        fill_poly(ctx, KERB, mix(BG, WHITE, 0.07), 0.97)
        ctx.save(); fill_poly(ctx, KERB, BG, 0.0); ctx.new_path(); ctx.move_to(*KERB[0])
        for p in KERB[1:]: ctx.line_to(*p)
        ctx.close_path(); ctx.clip(); draw_concrete(ctx, KERB_PTS, BLUE, 0.5); ctx.restore()
        polyline(ctx, KERB + [KERB[0]], 1, cK, 2.5)
        ctx.restore()
    kc = prog(t, s5 + 1.0, 0.9)                                        # crushed rock, in two layers
    if kc > 0:
        ytop = SUB - (SUB - RS - 12) * kc
        fill_poly(ctx, rect_pts(760, ytop, 1060, SUB)[:4], mix(BG, cK, 0.08), 0.97)
        ctx.save(); ctx.rectangle(760, ytop, 300, SUB - ytop); ctx.clip()
        draw_gravel(ctx, ROCK_PTS, cK, 0.5); ctx.restore()
        polyline(ctx, [(760, ytop), (1060, ytop)], 1, cK, 2.2)
        if kc >= 1: polyline(ctx, [(760, RS + 46), (1060, RS + 46)], 1, cK, 1.4, alpha=0.6, dash=[10, 6])
    label(ctx, clamp((t - s5 - 0.9) / 0.7), c5, (672, GL + 16), (700, GL - 180), "KERB + CHANNEL", a=gone(t, s6 + 0.2))
    label(ctx, clamp((t - s5 - 1.9) / 0.7), c5, (900, RS + 34), (940, GL - 110), "CRUSHED ROCK", anchor="r",
          a=gone(t, s6 + 0.2))

    # ---- 6 the shared trench: power and NBN conduits, up to a pillar; an NBN pit on top
    ce = c6 if t < s7 else WHITE
    trench(ctx, TR[0], TR[1], GL, TR[2], c6, prog(t, s6 + 0.1, 0.5), prog(t, s6 + 1.6, 0.5))
    for i, (x, y) in enumerate(DUCTS):
        pipe_end(ctx, x, y, 8, ce, 1.0 if t >= s6 + 0.7 + 0.2 * i else 0.0, prog(t, s6 + 0.7 + 0.2 * i, 0.3))
    kp = prog(t, s6 + 1.3, 0.6)
    if kp > 0:
        polyline(ctx, [(DUCTS[0][0], DUCTS[0][1] - 8), (DUCTS[0][0], GL + 40), ((PIL[0] + PIL[1]) / 2, GL + 20),
                       ((PIL[0] + PIL[1]) / 2, GL)], kp, ce, 2)
        box_(ctx, PIL[0], GL - (GL - PIL[2]) * kp, PIL[1], GL, ce, 1.0, fill=0.2, w=2.2)
        if kp >= 1:
            polyline(ctx, [(PIL[0] + 5, PIL[2] + 14), (PIL[1] - 5, PIL[2] + 14)], 1, ce, 1.4, alpha=0.7)
    box_(ctx, 392, GL - 2, 436, GL + 12, ce, prog(t, s6 + 1.8, 0.4), fill=0.3, w=2)
    label(ctx, clamp((t - s6 - 0.9) / 0.7), c6, (DUCTS[1][0], DUCTS[1][1] + 8), (440, 1172), "POWER + NBN",
          a=gone(t, s7 + 0.2))
    label(ctx, clamp((t - s6 - 1.8) / 0.7), c6, (PIL[1], PIL[2] + 16), (420, GL - 170), "PILLAR", a=gone(t, s7 + 0.2))

    # ---- 7 asphalt on the road, the footpath, the nature strip grassed
    ca = c7 if t < s8 else WHITE
    ka = prog(t, s7 + 0.2, 0.9)
    if ka > 0:
        x0 = 1060 - (1060 - 760) * ka
        fill_poly(ctx, rect_pts(x0, RS, 1060, RS + 12)[:4], mix(BG, ca, 0.35), 0.97)
        polyline(ctx, [(x0, RS), (1060, RS)], 1, ca, 2.5)
    kf = prog(t, s7 + 1.1, 0.6)
    if kf > 0:
        fill_poly(ctx, rect_pts(FP[0], GL - 2, FP[1], GL + 16)[:4], mix(BG, WHITE, 0.07), 0.97 * kf)
        ctx.save(); ctx.rectangle(FP[0], GL - 2, FP[1] - FP[0], 18); ctx.clip()
        draw_concrete(ctx, FP_PTS, BLUE, 0.5 * kf); ctx.restore()
        polyline(ctx, rect_pts(FP[0], GL - 2, FP[1], GL + 16), 1, ca, 2.2, alpha=kf)
    kg = prog(t, s7 + 1.7, 0.6)
    if kg > 0:
        for xa, xb in ((BND + 4, FP[0]), (FP[1], 650)):
            x = xa + 6
            while x < xb - 4:
                if not (390 < x < 438) and not (PIL[0] - 4 < x < PIL[1] + 4):
                    polyline(ctx, [(x, GL), (x + 4, GL - 8)], 1, mix(ca, BLUE, 0.3), 1.6, alpha=kg)
                x += 16
    label(ctx, clamp((t - s7 - 0.8) / 0.7), c7, (900, RS + 4), (940, GL - 140), "ASPHALT", anchor="r",
          a=gone(t, s8 + 0.2))
    label(ctx, clamp((t - s7 - 1.6) / 0.7), c7, (505, GL + 2), (540, GL - 140), "FOOTPATH", a=gone(t, s8 + 0.2))

    # ---- 8 every connection capped and marked; the marker post; the stamp
    km = prog(t, s8 + 0.7, 0.4)
    if km > 0:
        cm = c8 if t < r0 else WHITE
        box_(ctx, POST - 5, GL - 62 * km, POST + 5, GL, cm, 1.0, fill=0.3, w=2)
        box_(ctx, POST - 5, GL - 62 * km, POST + 5, GL - 62 * km + 14, ORANGE, 1.0, fill=0.8, w=1.5)
    stamp(ctx, "LOT READY", 215, 480, prog(t, s8 + 1.5, 0.35) * gone(t, r0 - 0.2, 0.4), ORANGE, fade=0.0)
    label(ctx, clamp((t - s8 - 0.9) / 0.7), c8, (POST + 5, GL - 36), (300, GL - 180), "CAPPED + MARKED",
          a=gone(t, r0 + 0.1))

    # ---- result: the punchline in the top band
    if t >= r0:
        pt = prog(t, r0 + 0.6, 0.5)
        if pt > 0:
            ctx.set_source_rgba(*BG, 0.9 * pt); ctx.rectangle(380, 508, 440, 54); ctx.fill()
            text(ctx, "READY TO CONNECT.", 600, 548, 38, ORANGE, alpha=pt, bold=True, anchor="c")


# ---------------------------------------------------------------- 3D model (mm)
def model3d():
    """A slice across a new estate street and the front of an empty block, cut square at the front (z = ZF) so the
    cut face reads like the 2D section: the sewer main deepest under the road with its branch rising into the block,
    the stormwater drain under the channel with its connection, the water main and service in the nature strip, the
    power and NBN conduits up to a pillar, kerb and channel, crushed rock and asphalt, the footpath and a marker post.
    The mains run out of the face along the street; the connections run along the face into the block."""
    from engine.three_d import box, pipe, cyl
    P = []
    Z0, ZF = -3200, 2400                   # street length shown; the cut face is at ZF
    XL, XR = -7600, 7600                   # block edge (left), far side of the road (right)
    BN, KB, KX = -2000, 2600, 2900         # boundary, back of kerb, kerb face / start of the road
    ZC = ZF + 260                          # the connections run along the face, just in front of it
    # ---- ground: soil below the finished levels (the road box cut out of it); the block and verge surface
    g = box(XL, XR, -3600, -1100, Z0, ZF, 0, "ground"); g.base = True; P.append(g)
    P.append(box(XL, KB, -1100, 0, Z0, ZF, 0, "ground"))                   # block + nature strip, to the kerb
    P.append(box(KB, XR, -1100, -650, Z0, ZF, 0, "ground"))                # road subgrade
    # ---- 2 the sewer main, deepest, under the road; its branch rises into the block to a capped riser
    P += pipe((5200, -2900, Z0), (5200, -2900, ZF + 900), 300, 2)
    P += pipe((5000, -2800, ZC), (-5200, -1700, ZC), 130, 2, sides=8)
    P += pipe((-5200, -1750, ZC), (-5200, 60, ZC), 130, 2, sides=8)
    # ---- 3 the stormwater drain under the channel; its connection into the block
    P += pipe((3300, -1900, Z0), (3300, -1900, ZF + 700), 380, 3)
    P += pipe((2950, -1850, ZC), (-4200, -1150, ZC), 110, 3, sides=8)
    P.append(box(-4260, -4140, -1290, -1010, ZC - 150, ZC + 150, 3, "pipe"))   # its end cap
    # ---- 4 the water main in the nature strip; the service to the front of the block, up to a box at the surface
    P += pipe((1500, -800, Z0), (1500, -800, ZF + 500), 170, 4)
    P += pipe((1350, -780, ZC + 60), (-2500, -700, ZC + 60), 60, 4, sides=6)
    P += pipe((-2500, -720, ZC + 60), (-2500, -60, ZC + 60), 60, 4, sides=6)
    P.append(box(-2750, -2250, -120, 80, ZC - 200, ZC + 260, 4, "precast"))
    # ---- 5 kerb and channel; crushed rock in the road box
    P.append(box(KB, KX, -450, 150, Z0, ZF, 5, "concrete"))                # kerb
    P.append(box(KX, KX + 700, -450, -120, Z0, ZF, 5, "concrete"))         # channel
    P.append(box(KX + 700, XR, -650, -150, Z0, ZF, 5, "sand"))             # crushed rock
    # ---- 6 power and NBN conduits in a shared trench, a pillar at the boundary, an NBN pit
    for x in (-1450, -1100):
        P += pipe((x, -900, Z0), (x, -900, ZF + 350), 110, 6, sides=8)
    P.append(box(-1900, -1350, 0, 1100, ZF - 700, ZF - 250, 6, "steel"))    # pillar
    P.append(box(-1250, -650, -60, 40, ZF - 900, ZF - 200, 6, "precast"))   # NBN pit lid
    # ---- 7 asphalt, the footpath
    P.append(box(KX + 700, XR, -150, 0, Z0, ZF, 7, "concrete"))            # asphalt (road surface)
    P.append(box(-200, 1100, 0, 120, Z0, ZF, 7, "concrete"))               # footpath
    # ---- 8 the caps and the marker post at the block
    P += cyl(-5200, ZC, 190, 60, 160, 8, "pipe", sides=10)                 # sewer riser cap
    P.append(box(-4700, -4580, 0, 1500, ZC - 60, ZC + 60, 8, "timber"))     # marker post
    cfg = {"target": (0, -900, 0), "yaw": -24, "pitch": 20, "dist": 30000, "scale": 1.9,
           "cy_hook": 1080, "cy_result": 830, "cy_cover": 985, "cover_scale": 0.85}
    return P, cfg
