"""028 Bridge expansion joint: why a road bridge has a gap at its end, and how the joint over it is built (infrastructure)."""
import math
from engine.blueprint import *

META = {
    "category": "infrastructure",
    "title": "EXPANSION JOINT",
    "subtitle": "INFRASTRUCTURE  //  TYPICAL AU METHOD",
    "dwg": "028",
    "drawing": "BRIDGE EXPANSION JOINT",
    "section_label": "SECTION AT ABUTMENT  (NTS)",
    "hook": ["THIS BRIDGE", "GROWS IN", "SUMMER."],
    "hook_sub": "WHY BRIDGES HAVE A GAP AT THE END",
    "cover": ["THIS BRIDGE", "GROWS IN", "SUMMER."],
    "question": "Ever felt the bump driving onto a bridge? Yes or no below.",
    "hook_start": 0.8,                 # frame 0: abutment, bearings and the deck already in (the deck is the claim)
    "hook_hot": [4, 5],                # hook callout: the girders + deck slab (the part that grows)
    "hook_tag": "BRIDGE DECK",        # hook tag: names the callout parts on the model
    "xray": {"after_step": 3, "upto": 5, "hot": [4, 5]},   # deck on its bearings; approach slab and joint to come
    # camera by hand from step 3: auto focus chases the small joint and crops detail A
    "focus": {3: (600, 720, 1.05), 4: (620, 700, 1.08), 5: (470, 740, 1.1), 6: (720, 600, 1.15),
              7: (720, 600, 1.15), 8: (540, 640, 1.08)},
    "steps": [
        ("ABUTMENT", "The abutment is built at the bridge end. Its top wall holds back the road fill."),
        ("RUBBER BEARINGS", "Rubber bearings sit on the ledge. They let the deck move a little."),
        ("DECK + GAP", "The deck is set on the bearings. A gap is left at its end."),
        ("HOT AND COLD", "In the heat the deck grows and the gap closes. In the cold it opens again."),
        ("APPROACH SLAB", "A concrete slab carries the road over the fill, so it doesn't dip at the bridge."),
        ("STEEL RAILS", "Steel edge rails are set in recesses on both sides of the gap, then concreted in."),
        ("RUBBER SEAL", "A rubber seal clips between the rails. It keeps water and grit off the bearings."),
        ("ROAD SURFACE", "The road surface goes on, up to the rails. Tyres roll straight over the gap."),
    ],
    "result": "The deck grows and shrinks with the weather. The joint lets it move.",
}

NARRATION = {
    "hook": "This bridge grows in summer. The gap at its end makes room.",
    "steps": [
        "First, the abutment is built at the end of the bridge. The wall on top holds back the road fill behind it.",
        "Rubber bearings sit on the ledge. They let the deck move a little.",
        "The deck is set down on the bearings. A gap is left between its end and the wall.",
        "In the summer heat, the deck grows, and the gap closes up. In the cold, it shrinks, and the gap opens again.",
        "Behind the wall, a concrete approach slab carries the road over the fill. That stops the road dipping at the bridge.",
        "Steel edge rails are set into recesses on both sides of the gap. Then they're concreted in.",
        "A rubber seal clips in between the rails. It keeps water and grit off the bearings below.",
        "Finally, the road surface goes on, up to the rails. Tyres roll straight over the gap.",
    ],
    "result": "Every bridge deck grows and shrinks with the weather. The joint lets it move, without breaking the road.",
    "end": "Follow for more.",
}

CAPTION = """This bridge grows in summer 👇 Why road bridges have a gap at the end.

Typical: a concrete or steel bridge deck expands in hot weather and contracts in cold weather, and concrete decks also shrink and creep over time. On a long deck that movement can add up to tens of millimetres, so many bridges leave a gap at the abutment (and sometimes at piers) and bridge it with an expansion joint. The deck sits on bearings, often laminated rubber (elastomeric) pads, which let it move and rotate a little. A common joint on Australian road bridges is the strip seal: steel edge rails are set to the road level in recesses (blockouts) on both sides of the gap and anchored in with concrete, then a rubber seal is clipped between them. The seal stretches and squeezes as the gap opens and closes, and keeps water, grit and debris off the bearings and the abutment. Behind the abutment, an approach slab spans the fill so the road doesn't settle into a bump at the bridge end.
Joint types vary: small bridges may use asphaltic plug or compression seal joints, big ones modular or finger joints, and some bridges are built without joints at all (integral bridges). The joint type, gap size and setting depend on the deck length, the temperature range and the engineer's design.
Typical only. Your engineer's design governs.

#bridge #bridgeconstruction #civilengineering #infrastructure #construction #engineering #australia #trueblueaussiebuilders"""

# ---------------------------------------------------------------- geometry (px, NTS): road fill on the left, bridge on the right
RL = 600                              # top of the road surface
CT = 616                              # top of the concrete (deck slab, approach slab, ballast wall)
SEAT = 790                            # bearing ledge on the abutment
AB = (380, 520)                       # abutment stem: back face, front face
BW = 430                              # ballast wall front face (the abutment side of the gap)
DX = 455                              # deck end (the bridge side of the gap) at rest
GB = 668                              # deck slab underside / girder top
GT = 772                              # girder underside (on the bearing)
BR = (468, 508)                       # bearing x
FT = (300, 610, 1110, 1180)           # footing x0, x1, top, underside
GL2 = 1060                            # ground under the bridge
XR = 1010                             # right edge of the drawing (the deck carries on)
AP = (80, 378, CT, 650)               # approach slab x0, x1, top, underside
MOVE_HOT, MOVE_COLD = -16, 14         # deck end shift in step 4 (exaggerated)

# detail A: the joint at about 3x, in the top band
BX = (560, 410, 1010, 584)            # box x0, y0, x1, y1
DCX = 785                             # gap centre in the box
DG = 60                               # gap width in the box at rest
DRT, DDT = 470, 488                   # road top / concrete top in the box
DBO = 540                             # blockout floor
DBW = 86                              # blockout width
DK = 2.4                              # box movement per px of deck movement

ABUT = [(AB[0], CT), (BW, CT), (BW, SEAT), (AB[1], SEAT), (AB[1], FT[2]), (AB[0], FT[2])]
ABUT_CONC = concrete_points(281, AB[0], CT, AB[1], FT[2], 90,
                            inside=lambda x, y: x > AB[0] + 5 and x < AB[1] - 5 and y < FT[2] - 5
                                                and (x < BW - 5 or y > SEAT + 5) and y > CT + 5)
FOOT_CONC = concrete_points(282, FT[0], FT[2], FT[1], FT[3], 40,
                            inside=lambda x, y: FT[0] + 5 < x < FT[1] - 5 and FT[2] + 5 < y < FT[3] - 5)
DECK_CONC = concrete_points(283, DX - 30, CT, XR + 30, GT, 170,
                            inside=lambda x, y: CT + 5 < y < GT - 5 and abs(y - GB) > 5)
APP_CONC = concrete_points(284, AP[0], AP[2], AP[1], AP[3], 40,
                           inside=lambda x, y: AP[0] + 5 < x < AP[1] - 5 and AP[2] + 5 < y < AP[3] - 5)
BOX_CONC_L = concrete_points(285, BX[0], DDT, DCX, BX[3], 40,
                             inside=lambda x, y: BX[0] + 5 < x < DCX - DG / 2 - 5 and y > DDT + 5 and y < BX[3] - 5
                                                 and not (x > DCX - DG / 2 - DBW - 5 and y < DBO + 5))
BOX_CONC_R = concrete_points(286, DCX, DDT, BX[2] + 40, BX[3], 44,
                             inside=lambda x, y: x > DCX + DG / 2 + 5 and y > DDT + 5 and y < BX[3] - 5
                                                 and not (x < DCX + DG / 2 + DBW + 5 and y < DBO + 5))
BLOCK_CONC = concrete_points(287, DCX - DG / 2 - DBW, DRT, DCX + DG / 2 + DBW + 40, DBO, 46,
                             inside=lambda x, y: DRT + 5 < y < DBO - 5)


def fill_poly(ctx, pts, col, alpha):
    ctx.set_source_rgba(*col, alpha); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.fill()


def arrow(ctx, x0, y0, x1, y1, col, a=1.0, width=4, head=16):
    if a <= 0: return
    polyline(ctx, [(x0, y0), (x1, y1)], 1, col, width, alpha=a)
    ang = math.atan2(y1 - y0, x1 - x0)
    for s in (-1, 1):
        polyline(ctx, [(x1, y1), (x1 - head * math.cos(ang + s * 0.5), y1 - head * math.sin(ang + s * 0.5))],
                 1, col, width, alpha=a)


def deck_shift(t, tl):
    """How far the deck end has moved (px, negative = towards the abutment: hot)."""
    s4, d4 = tl.s(4), tl.s(5) - tl.s(4)
    if s4 <= t < tl.s(5):
        hot = prog(t, s4 + 0.12 * d4, 0.22 * d4) * (1 - prog(t, s4 + 0.48 * d4, 0.12 * d4))
        cold = prog(t, s4 + 0.48 * d4, 0.22 * d4) * (1 - prog(t, s4 + 0.84 * d4, 0.13 * d4))
        return MOVE_HOT * hot + MOVE_COLD * cold
    r0 = tl.res0
    if t >= r0 + 0.7:                                             # the result: the deck breathes
        return 11 * math.sin(2 * math.pi * (t - r0 - 0.7) / 2.6) * prog(t, r0 + 0.7, 0.6)
    return 0.0


def seal(ctx, x0, x1, ytop, col, a=1.0, width=4, sc=1.0):
    """V-shaped rubber seal between two rail faces: deeper when the gap is squeezed."""
    g = max(x1 - x0, 6)
    depth = sc * clamp(34 * (DG * sc / g) ** 0.6, 18, 50)
    m = (x0 + x1) / 2
    polyline(ctx, [(x0, ytop), (m - g * 0.18, ytop + depth * 0.8), (m, ytop + depth),
                   (m + g * 0.18, ytop + depth * 0.8), (x1, ytop)], 1, col, width, alpha=a)


def draw_section(ctx, t, tl):
    s1, s2, s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(1, 9)]
    r0 = tl.res0
    d4 = s5 - s4
    dx = deck_shift(t, tl)

    # ---- ground: road fill behind the abutment, natural ground under the bridge
    kg = prog(t, s1 - 0.2, 0.6)
    if kg > 0:
        earth_hatch(ctx, 70, AP[3], AB[0], 1190, BLUE, 0.3, reveal=kg)
        earth_hatch(ctx, AB[1], GL2, XR, 1190, BLUE, 0.3, reveal=kg)
        polyline(ctx, [(AB[1], GL2), (XR, GL2)], kg, WHITE, 2, alpha=0.8)

    # ---- 1 footing, abutment stem and the ballast wall on top
    c1 = tl.col(1, t)
    kf = prog(t, s1 + 0.1, 0.5)
    if kf > 0:
        fp = rect_pts(FT[0], FT[2], FT[1], FT[3])
        fill_poly(ctx, fp[:4], BG, kf)
        draw_concrete(ctx, FOOT_CONC, WHITE, 0.5 * kf)
        polyline(ctx, fp, kf, c1, 3)
    ka = prog(t, s1 + 0.5, 1.2)
    if ka > 0:
        ytop = FT[2] - (FT[2] - CT) * ka
        clip_rect(ctx, AB[0] - 10, ytop, AB[1] + 10, FT[2] + 2)
        fill_poly(ctx, ABUT, BG, 1)
        draw_concrete(ctx, ABUT_CONC, WHITE, 0.5)
        polyline(ctx, ABUT + [ABUT[0]], 1, c1, 3)
        ctx.restore()
    kn = prog(t, s1 + 1.6, 0.4)                                    # nib for the approach slab
    if kn > 0:
        polyline(ctx, [(AB[0], AP[3]), (AB[0] - 28, AP[3]), (AB[0] - 28, AP[3] + 22), (AB[0], AP[3] + 30)],
                 kn, c1, 3)
    label(ctx, clamp((t - s1 - 1.0) / 0.7), c1, (AB[1], 960), (620, 960), "ABUTMENT", a=gone(t, s3 + 0.2))
    label(ctx, clamp((t - s1 - 1.7) / 0.7), c1, (BW - 6, 700), (250, 560), "BALLAST WALL", anchor="r",
          a=gone(t, s3 + 0.2))
    label(ctx, clamp((t - s1 - 2.3) / 0.7), c1, (240, 880), (330, 1010), "ROAD FILL", anchor="r",
          a=gone(t, s2 + 0.3))

    # ---- 2 rubber bearing on the ledge (shears with the deck in step 4 and the result)
    c2 = tl.col(2, t)
    kb = prog(t, s2 + 0.2, 0.5)
    if kb > 0:
        sh = 0.6 * dx
        bt = SEAT - 18 * kb
        bp_ = [(BR[0], SEAT), (BR[1], SEAT), (BR[1] + sh, bt), (BR[0] + sh, bt)]
        fill_poly(ctx, bp_, BG, 1)
        polyline(ctx, bp_ + [bp_[0]], 1, c2, 3)
        for f in (0.33, 0.66):                                     # laminations
            y = SEAT - 18 * kb * f
            polyline(ctx, [(BR[0] + sh * f, y), (BR[1] + sh * f, y)], 1, c2, 1.5, alpha=0.7)
    label(ctx, clamp((t - s2 - 0.7) / 0.7), c2, (BR[1], SEAT - 9), (620, 860), "RUBBER BEARING",
          a=gone(t, s3 + 0.3))

    # ---- 3 the deck comes in from the right and sits on the bearing; the gap at its end
    c3 = tl.col(3, t)
    kd = prog(t, s3 + 0.1, 1.0)
    if kd > 0:
        lift = 46 * (1 - kd)
        x0 = DX + dx
        ctx.save(); ctx.translate(0, -lift)
        clip_rect(ctx, x0 - 6, CT - 10, XR, GT + 10)
        fill_poly(ctx, rect_pts(x0, CT, XR + 20, GT)[:4], BG, 1)
        ctx.save(); ctx.translate(dx, 0); draw_concrete(ctx, DECK_CONC, WHITE, 0.45); ctx.restore()
        polyline(ctx, [(XR + 20, CT), (x0, CT), (x0, GT), (XR + 20, GT)], 1, c3, 3)
        polyline(ctx, [(x0, GB), (XR + 20, GB)], 1, c3, 2, alpha=0.7)
        polyline(ctx, [(x0 + 34, GB), (x0 + 34, GT)], 1, c3, 2, alpha=0.6)        # end diaphragm
        ctx.restore()
        polyline(ctx, [(XR, CT - 6), (XR, GT + 6)], 1, c3, 2, alpha=0.6, dash=[8, 6])  # deck carries on
        ctx.restore()
    label(ctx, clamp((t - s3 - 1.0) / 0.7), c3, (780, 720), (700, 880), "BRIDGE DECK", a=gone(t, s4 + 0.2))
    label(ctx, clamp((t - s3 - 1.7) / 0.7), ORANGE, ((BW + DX + dx) / 2, 720), (300, 720), "GAP", anchor="r",
          a=gone(t, s4 + 0.3))

    # ---- 4 hot and cold: the deck grows and shrinks, the gap closes and opens (movement exaggerated)
    hot = prog(t, s4 + 0.12 * d4, 0.15 * d4) * gone(t, s4 + 0.5 * d4, 0.12 * d4)
    cold = prog(t, s4 + 0.5 * d4, 0.15 * d4) * gone(t, s4 + 0.86 * d4, 0.12 * d4)
    if hot > 0:
        text(ctx, "HOT: DECK GROWS", 765, 900, 32, ORANGE, alpha=hot, bold=True, anchor="c")
        arrow(ctx, 860, 830, 680, 830, ORANGE, a=hot)
    if cold > 0:
        text(ctx, "COLD: DECK SHRINKS", 765, 900, 32, BLUE, alpha=cold, bold=True, anchor="c")
        arrow(ctx, 680, 830, 860, 830, BLUE, a=cold)
    kx = max(hot, cold)
    if kx > 0:
        text(ctx, "MOVEMENT EXAGGERATED", 765, 945, 20, WHITE, alpha=0.6 * kx, bold=True, anchor="c")

    # ---- 5 approach slab over the fill, sitting on the nib
    c5 = tl.col(5, t)
    kp = prog(t, s5 + 0.2, 0.9)
    if kp > 0:
        x1 = AP[0] + (AP[1] - AP[0]) * kp
        fill_poly(ctx, rect_pts(AP[0], AP[2], x1, AP[3])[:4], BG, 1)
        clip_rect(ctx, AP[0], AP[2], x1, AP[3]); draw_concrete(ctx, APP_CONC, WHITE, 0.45); ctx.restore()
        polyline(ctx, [(x1, AP[2]), (AP[0], AP[2]), (AP[0], AP[3]), (x1, AP[3])], 1, c5, 3)
        if kp >= 1: polyline(ctx, [(AP[1], AP[2]), (AP[1], AP[3])], 1, c5, 3)
        polyline(ctx, [(AP[0], AP[2]), (AP[0], AP[3])], 1, c5, 2, alpha=0.6, dash=[8, 6])
    label(ctx, clamp((t - s5 - 1.0) / 0.7), c5, (230, AP[2] + 16), (180, 515), "APPROACH SLAB",
          a=gone(t, s6 - 0.4))

    # ---- detail A: the joint at about 3x (opens in step 3, stays to the end)
    kbox = prog(t, s3 + 1.2, 0.6)
    if kbox > 0:
        polyline(ctx, [(BW + 12, CT - 6), (BX[0], BX[3])], kbox, BLUE, 2, alpha=0.8, dash=[6, 6])
        ctx.set_source_rgba(*BLUE, 0.9 * kbox); ctx.set_line_width(2.5)
        ctx.arc((BW + DX) / 2 + dx / 2, CT - 6, 30, 0, 2 * math.pi); ctx.stroke()
        draw_detail(ctx, t, tl, kbox, dx)

    # ---- 6 rails in the blockouts (main drawing: small)
    c6 = tl.col(6, t)
    kr = prog(t, s6 + 0.9, 0.5)
    if kr > 0:
        drop = 24 * (1 - kr)
        for xa, xb in ((BW - 7, BW), (DX + dx, DX + dx + 7)):
            polyline(ctx, rect_pts(xa, RL + 2 - drop, xb, CT + 16 - drop), 1, c6, 2.5)
    label(ctx, clamp((t - s6 - 1.0) / 0.7), c6, (DCX - DG / 2 - 6, 505), (530, 455), "STEEL RAILS",
          anchor="r", a=gone(t, s7 + 0.1))
    label(ctx, clamp((t - s6 - 0.7) / 0.7), c6, (DCX - DG / 2 - DBW + 20, 530), (530, 530), "BLOCKOUT",
          anchor="r", a=gone(t, s7 + 0.1))

    # ---- 7 seal (main drawing: small)
    c7 = tl.col(7, t)
    ks = prog(t, s7 + 0.4, 0.5)
    if ks > 0:
        seal(ctx, BW, DX + dx, RL + 4, c7, a=ks, width=2.5, sc=0.42)
    label(ctx, clamp((t - s7 - 1.0) / 0.7), c7, (DCX + DK * dx / 2, 515), (530, 455), "RUBBER SEAL",
          anchor="r", a=gone(t, s8 + 0.2))

    # ---- 8 road surface up to the rails, then a tyre rolls over the joint
    c8 = tl.col(8, t)
    kw = prog(t, s8 + 0.1, 0.9)
    if kw > 0:
        for xa, xb in ((70, BW - 7), (DX + dx + 7, XR)):
            xe = xa + (xb - xa) * kw
            fill_poly(ctx, rect_pts(xa, RL, xe, CT)[:4], c8, 0.22)
            polyline(ctx, [(xa, RL), (xe, RL)], 1, c8, 3)
    label(ctx, clamp((t - s8 - 0.7) / 0.7), c8, (250, RL + 8), (180, 515), "ROAD SURFACE", a=gone(t, s8 + 2.2))
    kt = prog(t, s8 + 1.3, 2.0)
    at = prog(t, s8 + 1.2, 0.3) * gone(t, min(s8 + 3.4, r0 - 0.6), 0.4)
    if at > 0 and t < r0 - 0.1:
        x = 140 + (520 - 140) * kt
        bump = 4 * max(0.0, 1 - abs(x - (BW + DX) / 2) / 26)
        cy = RL - 30 - bump
        ctx.set_source_rgba(*WHITE, at); ctx.set_line_width(5)
        ctx.arc(x, cy, 30, 0, 2 * math.pi); ctx.stroke()
        ctx.set_line_width(2.5); ctx.arc(x, cy, 12, 0, 2 * math.pi); ctx.stroke()
        a_ = (x - 140) / 30
        polyline(ctx, [(x + 12 * math.cos(a_), cy + 12 * math.sin(a_)), (x + 28 * math.cos(a_), cy + 28 * math.sin(a_))],
                 1, WHITE, 2, alpha=at)

    # ---- result: the deck breathes, arrows both ways, the claim
    pr = prog(t, r0 + 0.4, 0.5)
    if pr > 0:
        arrow(ctx, 765, 830, 860, 830, ORANGE, a=pr)
        arrow(ctx, 765, 830, 670, 830, ORANGE, a=pr)
        text(ctx, "THE JOINT LETS IT MOVE.", 765, 905, 30, ORANGE, alpha=pr, bold=True, anchor="c")


def draw_detail(ctx, t, tl, k, dx):
    """Detail A: the joint, bigger. Concrete edges, then blockouts, rails, seal and road surface."""
    s3, s4, s5, s6, s7, s8 = [tl.s(i) for i in range(3, 9)]
    x0, y0, x1, y1 = BX
    mv = DK * dx
    gl, gr = DCX - DG / 2, DCX + DG / 2 + mv                     # gap faces (the right side moves with the deck)
    ctx.push_group()
    fill_poly(ctx, rect_pts(x0, y0, x1, y1)[:4], BG, 0.96)
    clip_rect(ctx, x0, y0, x1, y1)
    kb = prog(t, s6 + 0.2, 0.6)                                   # blockouts appear as recesses from step 6
    bo = DBO if kb > 0 else DDT
    left = [(x0, DDT), (gl - DBW * kb, DDT), (gl - DBW * kb, bo if kb > 0 else DDT), (gl, bo), (gl, y1), (x0, y1)]
    right = [(gr, bo), (gr + DBW * kb, bo if kb > 0 else DDT), (gr + DBW * kb, DDT), (x1, DDT), (x1, y1), (gr, y1)]
    for poly, pts, off in ((left, BOX_CONC_L, 0), (right, BOX_CONC_R, mv)):
        ctx.save(); ctx.translate(off, 0)
        draw_concrete(ctx, [p for p in pts if (p[1] > DBO + 5 or (off == 0 and p[0] < gl - DBW * kb - 5)
                                               or (off != 0 and p[0] - off > DCX + DG / 2 + DBW * kb + 5))],
                      WHITE, 0.45)
        ctx.restore()
        polyline(ctx, [poly[-1]] + poly, 1, WHITE, 2.5)
    if kb > 0 and t < s6 + 1.0:
        for xa, xb in ((gl - DBW, gl), (gr, gr + DBW)):
            polyline(ctx, rect_pts(xa, DDT, xb, DBO), 1, ORANGE, 3, alpha=kb * gone(t, s6 + 0.9, 0.3), dash=[6, 5])
    # blockouts are filled with concrete to the road level, the rails (dropped in first) stay on top
    c6 = tl.col(6, t)
    kc = prog(t, s6 + 1.8, 0.8)
    if kc > 0:
        ytop = DBO - (DBO - DRT) * kc
        for xa, xb, off in ((gl - DBW, gl - 12, 0), (gr + 12, gr + DBW, mv)):
            clip_rect(ctx, xa, ytop, xb, DBO)
            fill_poly(ctx, rect_pts(xa, DRT, xb, DBO)[:4], BG, 0.6)
            ctx.save(); ctx.translate(off, 0)
            draw_concrete(ctx, [p for p in BLOCK_CONC if xa - off < p[0] < xb - off], WHITE, 0.55)
            ctx.restore(); ctx.restore()
            polyline(ctx, [(xa, ytop), (xb, ytop)], 1, c6, 2.5)
    # rails drop in with their anchor loops
    kr = prog(t, s6 + 0.9, 0.6)
    if kr > 0:
        drop = 50 * (1 - kr)
        for side, xf in ((-1, gl), (1, gr)):
            xw = xf + side * 12                                         # side: -1 left rail, +1 right (away from the gap)
            prof = [(xf, DRT - drop), (xf + side * 28, DRT - drop), (xf + side * 28, DRT + 9 - drop),
                    (xw, DRT + 9 - drop), (xw, DRT + 48 - drop), (xf, DRT + 48 - drop), (xf, DRT - drop)]
            fill_poly(ctx, prof[:6], BG, 1)
            polyline(ctx, prof, 1, c6, 3)
            for yy in (DRT + 18, DRT + 38):                            # anchor loops into the blockout
                polyline(ctx, [(xw, yy - drop), (xw + side * 40, yy - drop), (xw + side * 52, yy + 10 - drop)],
                         1, c6, 2, alpha=0.85)
    # seal
    c7 = tl.col(7, t)
    ks = prog(t, s7 + 0.3, 0.6)
    if ks > 0:
        seal(ctx, gl, gr, DRT + 12, c7, a=ks, width=4)
        for j in range(3):                                        # water drops stop on the seal
            ph = (t - s7 - 1.2 - 0.45 * j)
            if 0 < ph and t < s8:
                yy = min(y0 + 30 + 160 * ph, DRT + 24)
                dot(ctx, DCX + mv / 2 - 10 + 10 * j, yy, 5, BLUE, 0.9 * gone(t, s8 - 0.3, 0.3))
    # road surface up to the rails
    c8 = tl.col(8, t)
    kw = prog(t, s8 + 0.1, 0.9)
    if kw > 0:
        for xa, xb in ((x0, gl - DBW), (gr + DBW, x1)):
            fill_poly(ctx, rect_pts(xa, DRT, xb, DDT)[:4], c8, 0.22 * kw)
            polyline(ctx, [(xa, DRT), (xb, DRT)], kw, c8, 3)
    # gap dimension (follows the deck)
    kd = prog(t, s3 + 1.6, 0.5)
    if kd > 0:
        dim_h(ctx, 448, gl, gr, "GAP", kd, col=ORANGE if (s4 <= t < s5) else BLUE)
    ctx.restore()
    text(ctx, "DETAIL A", x0 + 14, y0 + 30, 22, BLUE, bold=True)
    polyline(ctx, rect_pts(x0, y0, x1, y1), 1, BLUE, 2.5)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(k)


# ---------------------------------------------------------------- 3D model (mm): one end of a two-lane road bridge
def model3d():
    from engine.three_d import box
    P = []
    W = 9000                               # deck width (z)
    g_ = box(-7000, 15500, -300, 0, -2500, W + 2500, 0, "ground"); g_.base = True; P.append(g_)

    P.append(box(-2200, 700, 0, 500, -300, W + 300, 1, "concrete"))           # 1 abutment footing
    P.append(box(12600, 13600, 0, 400, 1000, W - 1000, 1, "concrete"))        #   pier footing
    P.append(box(-1200, 0, 500, 4000, -300, W + 300, 2, "concrete"))          # 2 abutment stem
    P.append(box(-1200, -800, 4000, 5250, -300, W + 300, 2, "concrete"))      #   ballast wall
    P.append(box(-5000, -1200, 0, 4750, 0, W, 2, "ground"))                   #   road fill behind it
    for z in (2200, W - 2200):                                                 #   pier columns + headstock
        P.append(box(12800, 13400, 400, 3500, z - 450, z + 450, 2, "concrete"))
    P.append(box(12500, 13700, 3500, 4000, 300, W - 300, 2, "concrete"))

    GW, GG = 1300, 200                                                         # girders: width, gap between
    zs = [100 + i * (GW + GG) for i in range(6)]
    for z0 in zs:                                                              # 3 bearings (abutment + pier)
        P.append(box(-330, -30, 4000, 4100, z0 + 350, z0 + GW - 350, 3, "board"))
        P.append(box(12950, 13250, 4000, 4100, z0 + 350, z0 + GW - 350, 3, "board"))
    for z0 in zs:                                                              # 4 precast girders
        P.append(box(-400, 15500, 4100, 5000, z0, z0 + GW, 4, "precast"))
    P.append(box(-400, 15500, 5000, 5250, 0, W, 5, "concrete"))               # 5 deck slab

    P.append(box(-5000, -1200, 4750, 5000, 0, W, 6, "concrete"))              # 6 approach slab

    P.append(box(-860, -800, 5050, 5250, 0, W, 7, "steel"))                   # 7 joint edge rails (gap 400)
    P.append(box(-400, -340, 5050, 5250, 0, W, 7, "steel"))

    for z0, z1 in ((0, 400), (W - 400, W)):                                    # 8 traffic barriers
        P.append(box(-400, 15500, 5250, 6050, z0, z1, 8, "precast"))
        P.append(box(-5000, -800, 5000, 6050, z0, z1, 8, "precast"))
    cfg = {"target": (3500, 3000, W / 2), "yaw": 34, "pitch": 24, "dist": 36000, "scale": 1.4,
           "cy_hook": 1110, "cy_result": 830, "cy_cover": 985, "cover_scale": 0.85}
    return P, cfg
