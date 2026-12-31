"""Tiny 3D renderer for blueprint-style models: dark solid faces, white edges, z-buffered.

Units are mm. Y is up, X along the main run, Z towards the viewer.
A model is a list of Part(verts8, order, kind). Use box() / member() to build them.

Occlusion is a per-pixel depth test (z-buffer), so overlapping members never bleed
through each other. Everything is rasterised into a supersampled numpy layer and then
composited onto the cairo context, so the look (solid faces + white edges) is unchanged.
"""
import math
import numpy as np
import cairo
from engine.blueprint import BG, BLUE, WHITE, ORANGE, mix, clamp, ease, W, H

# vertex order: 0-3 one end (or bottom), 4-7 the other
FACES = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]


class Part:
    def __init__(self, verts, order=0, kind="timber", base=False):
        self.v, self.order, self.kind, self.base = verts, order, kind, base
        self.c = tuple(sum(p[i] for p in verts) / 8 for i in range(3))
        self.until = None          # build order at which the part comes out again (see removed()); None: it stays


def removed(parts, at):
    """Mark part(s) as taken out when build order `at` goes in: an old wall cut out for an opening, old stumps,
    tiles stripped for a re-roof. They are in every x-ray whose `upto` is below `at` (so the 3D "built so far" shows
    them still standing), the result's build replay lifts them out as order `at` lands, and they are left out of every
    view of the finished model (hook, cover, end card, exploded view). Takes one Part or a list (e.g. cyl()'s
    wedges) and returns it, so it wraps a part where it's made: P.append(removed(box(...), 7))."""
    for p in (parts if isinstance(parts, (list, tuple)) else [parts]):
        p.until = at
    return parts


def box(x0, x1, y0, y1, z0, z1, order=0, kind="timber"):
    return Part([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                 (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], order, kind)


def member(p0, p1, depth, z0, z1, order=0, kind="timber"):
    """Straight member in the XY plane from p0 to p1 (centreline), `depth` wide, spanning z0..z1."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L * depth / 2, dx / L * depth / 2
    a = (p0[0] + nx, p0[1] + ny); b = (p1[0] + nx, p1[1] + ny)
    c = (p1[0] - nx, p1[1] - ny); d = (p0[0] - nx, p0[1] - ny)
    return Part([(d[0], d[1], z0), (c[0], c[1], z0), (b[0], b[1], z0), (a[0], a[1], z0),
                 (d[0], d[1], z1), (c[0], c[1], z1), (b[0], b[1], z1), (a[0], a[1], z1)], order, kind)


def member3d(p0, p1, w, h, order=0, kind="steel"):
    """Straight member between two 3D points with a w x h rectangular section."""
    d = _norm(_sub(p1, p0))
    up = (0, 1, 0) if abs(d[1]) < 0.9 else (1, 0, 0)
    u = _norm(_cross(d, up)); v = _norm(_cross(u, d))
    def ring(p):
        return [tuple(p[i] + s1 * u[i] * w / 2 + s2 * v[i] * h / 2 for i in range(3))
                for s1, s2 in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return Part(ring(p0) + ring(p1), order, kind)


def cyl(cx, cz, r, y0, y1, order=0, kind="concrete", sides=12, ri=0.0, a0=0.0, a1=2 * math.pi):
    """A round prism standing on the ground plan at (cx, cz), from y0 up to y1, as `sides` wedges: columns, piles,
    tanks, pits. ri > 0 makes it a ring (a pipe or tube wall seen standing up); a0..a1 keeps only part of it, e.g.
    a0=math.pi, a1=2 * math.pi for the half behind a section cut at z = cz. (043 and 046 used to build these by hand.)"""
    out = []
    for k in range(sides):
        b0, b1 = a0 + (a1 - a0) * k / sides, a0 + (a1 - a0) * (k + 1) / sides
        p = lambda a, rr, y: (cx + rr * math.cos(a), y, cz + rr * math.sin(a))
        out.append(Part([p(b0, ri, y0), p(b0, r, y0), p(b1, r, y0), p(b1, ri, y0),
                         p(b0, ri, y1), p(b0, r, y1), p(b1, r, y1), p(b1, ri, y1)], order, kind))
    return out


def pipe(p0, p1, r, order=0, kind="pipe", sides=10, ri=0.0):
    """A round member between two 3D points (radius r, as `sides` slats or, with ri > 0, a hollow tube): pipes,
    ducts, round bars, culverts, lying piles. Same vertex order as member3d, so it renders and explodes like one."""
    d = _norm(_sub(p1, p0))
    up = (0, 1, 0) if abs(d[1]) < 0.9 else (1, 0, 0)
    u = _norm(_cross(d, up)); v = _norm(_cross(u, d))
    def at(p, a, rr): return tuple(p[i] + rr * (math.cos(a) * u[i] + math.sin(a) * v[i]) for i in range(3))
    out = []
    for k in range(sides):
        b0, b1 = 2 * math.pi * k / sides, 2 * math.pi * (k + 1) / sides
        out.append(Part([at(p0, b0, ri), at(p0, b0, r), at(p0, b1, r), at(p0, b1, ri),
                         at(p1, b0, ri), at(p1, b0, r), at(p1, b1, r), at(p1, b1, ri)], order, kind))
    return out


class Camera:
    def __init__(self, target, yaw, pitch, dist, scale, cx, cy, fov=900.0):
        self.t, self.dist, self.scale, self.cx, self.cy, self.f = target, dist, scale, cx, cy, fov
        self.cy_, self.sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        self.cp, self.sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))

    def view(self, p):
        x, y, z = p[0] - self.t[0], p[1] - self.t[1], p[2] - self.t[2]
        x, z = x * self.cy_ + z * self.sy, -x * self.sy + z * self.cy_          # yaw about Y
        y, z = y * self.cp - z * self.sp, y * self.sp + z * self.cp              # pitch about X
        return x, y, self.dist - z                                             # camera looks down -z

    def world_dir(self, d):
        """A view-space direction (x right, y up, depth away) as a world-space direction (undoes pitch, then yaw)."""
        x, y, z = d[0], d[1], -d[2]
        y, z = y * self.cp + z * self.sp, -y * self.sp + z * self.cp
        x, z = x * self.cy_ - z * self.sy, x * self.sy + z * self.cy_
        return x, y, z

    def proj(self, v):
        k = self.f / max(v[2], 1e-3) * self.scale
        return self.cx + v[0] * k, self.cy - v[1] * k


def _sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def _cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def _dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def _norm(a):
    l = math.sqrt(_dot(a, a)) or 1
    return (a[0] / l, a[1] / l, a[2] / l)


LIGHT_V = _norm((-0.4, 0.8, -0.5))   # in view space (depth axis points away)
FILL = {"timber": 0.10, "concrete": 0.05, "steel": 0.16, "ground": 0.03, "eps": 0.22, "brick": 0.12, "glass": 0.30, "precast": 0.17, "membrane": 0.45, "board": 0.34, "sand": 0.26, "pipe": 0.20}


FOG = True                           # depth cue on (see render)
FOG_FACE = 0.5                       # faces at the far end of the model move 50% towards the background
FOG_EDGE = (1.15, 0.4)               # edge brightness x1.15 at the near end of the model, x0.4 at the far end

SHADOW = True                        # soft contact shadow under the model on the ground plate (see _contact_shadow)
SHADOW_A = 0.55                      # darkest the ground gets right under a part that sits on it
SHADOW_FALL = 2000.0                 # mm: a part this far above the ground casts a shadow half as dark (and so on)
SHADOW_SLANT = 0.6                   # the shadow leans away from the light (LIGHT_V) by this x the part's height
SHADOW_DOWN = 4                      # the shadow mask is drawn at 1/4 of the layer's resolution and blurred up (soft)

SS = 2                               # supersample factor for the 3D layer (anti-aliasing)
_TRIS = [(0, 1, 2), (0, 2, 3)]       # split each quad face into two triangles
_EDGES = sorted({tuple(sorted((f[k], f[(k + 1) % 4]))) for f in FACES for k in range(4)})  # 12 unique box edges


def _tri(pcol, acov, zb, P, D, color, sa):
    """Rasterise one triangle (premultiplied over-composite) with a per-pixel depth test.
    P = 3 screen points, D = 3 view depths (smaller = nearer), sa = source alpha."""
    (x0, y0), (x1, y1), (x2, y2) = P
    Hd, Wd = zb.shape
    ix0 = max(0, int(math.floor(min(x0, x1, x2)))); ix1 = min(Wd, int(math.ceil(max(x0, x1, x2))) + 1)
    iy0 = max(0, int(math.floor(min(y0, y1, y2)))); iy1 = min(Hd, int(math.ceil(max(y0, y1, y2))) + 1)
    if ix1 <= ix0 or iy1 <= iy0: return
    denom = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
    if abs(denom) < 1e-6: return
    gx = (np.arange(ix0, ix1) + 0.5)[None, :]; gy = (np.arange(iy0, iy1) + 0.5)[:, None]
    l0 = ((y1 - y2) * (gx - x2) + (x2 - x1) * (gy - y2)) / denom
    l1 = ((y2 - y0) * (gx - x2) + (x0 - x2) * (gy - y2)) / denom
    l2 = 1.0 - l0 - l1
    # perspective-correct depth: 1/z is linear in screen space (z itself is not, so big faces used to read
    # too far away in the middle and let parts behind them show through)
    depth = 1.0 / (l0 / D[0] + l1 / D[1] + l2 / D[2])
    zbs = zb[iy0:iy1, ix0:ix1]
    mask = (l0 >= 0) & (l1 >= 0) & (l2 >= 0) & (depth < zbs)
    if not mask.any(): return
    np.copyto(zbs, depth, where=mask)
    saf = np.where(mask, sa, 0.0).astype(np.float32)
    sub = pcol[iy0:iy1, ix0:ix1]; asb = acov[iy0:iy1, ix0:ix1]
    om = (1.0 - saf)[..., None]
    sub *= om; sub += np.asarray(color, np.float32) * saf[..., None]
    asb *= (1.0 - saf); asb += saf


def _seg(pcol, acov, zb, A, B, dA, dB, color, pa, hw):
    """Draw an anti-aliased, depth-tested line segment (hidden-line removal) over the fills."""
    Hd, Wd = zb.shape
    ax, ay = A; bx, by = B
    ix0 = max(0, int(math.floor(min(ax, bx) - hw - 1))); ix1 = min(Wd, int(math.ceil(max(ax, bx) + hw + 1)))
    iy0 = max(0, int(math.floor(min(ay, by) - hw - 1))); iy1 = min(Hd, int(math.ceil(max(ay, by) + hw + 1)))
    if ix1 <= ix0 or iy1 <= iy0: return
    gx = (np.arange(ix0, ix1) + 0.5)[None, :]; gy = (np.arange(iy0, iy1) + 0.5)[:, None]
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    t = ((gx - ax) * dx + (gy - ay) * dy) / L2 if L2 > 1e-6 else np.zeros_like(gx)
    t = np.clip(t, 0.0, 1.0)
    cx = ax + t * dx; cy = ay + t * dy
    dist = np.hypot(gx - cx, gy - cy)
    cov = np.clip(hw + 0.5 - dist, 0.0, 1.0)
    depth = 1.0 / ((1.0 - t) / dA + t / dB)        # perspective-correct, as in _tri
    zbs = zb[iy0:iy1, ix0:ix1]
    vis = (cov > 0) & (depth <= zbs + (0.0025 * depth + 2.0))
    saf = np.where(vis, pa * cov, 0.0).astype(np.float32)
    sub = pcol[iy0:iy1, ix0:ix1]; asb = acov[iy0:iy1, ix0:ix1]
    om = (1.0 - saf)[..., None]
    sub *= om; sub += np.asarray(color, np.float32) * saf[..., None]
    asb *= (1.0 - saf); asb += saf


def _hull(pts):
    """Convex hull (monotone chain) of 2D points, counter-clockwise."""
    pts = sorted(set(pts))
    if len(pts) <= 2: return pts
    def cross(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0: hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


def _blur(a, n=2):
    """Separable 3-tap box blur, n passes (edges clamped)."""
    for _ in range(n):
        p = np.pad(a, 1, mode="edge")
        a = (p[:-2, 1:-1] + p[1:-1, 1:-1] + p[2:, 1:-1]) / 3.0
        p = np.pad(a, 1, mode="edge")
        a = (p[1:-1, :-2] + p[1:-1, 1:-1] + p[1:-1, 2:]) / 3.0
    return a


def _upsample(a, Hd, Wd, f):
    """Bilinear upsample of a coarse grid (cell size f, cell centres at (i + 0.5) * f) to Hd x Wd."""
    ys = (np.arange(Hd) + 0.5) / f - 0.5; xs = (np.arange(Wd) + 0.5) / f - 0.5
    y0 = np.clip(np.floor(ys).astype(int), 0, a.shape[0] - 1); y1 = np.clip(y0 + 1, 0, a.shape[0] - 1)
    x0 = np.clip(np.floor(xs).astype(int), 0, a.shape[1] - 1); x1 = np.clip(x0 + 1, 0, a.shape[1] - 1)
    wy = np.clip(ys - np.floor(ys), 0, 1)[:, None].astype(np.float32)
    wx = np.clip(xs - np.floor(xs), 0, 1)[None, :].astype(np.float32)
    top = a[y0][:, x0] * (1 - wx) + a[y0][:, x1] * wx
    bot = a[y1][:, x0] * (1 - wx) + a[y1][:, x1] * wx
    return top * (1 - wy) + bot * wy


def _contact_shadow(parts_drawn, base_parts, cam, bx0, by0, Hd, Wd):
    """Soft shadow mask (0..1, layer resolution) of the model's parts on the ground plate.

    Each part that sits on (or above) the top of the ground drops its footprint onto it: the convex hull of its corners
    projected to ground level, leaning a little away from the light (SHADOW_SLANT x their height), darkest when the part touches the ground and fading as it rises
    (SHADOW_FALL), so dropping-in parts and the exploded view's lifted layers cast lighter shadows. Parts whose bottom
    is below the ground top (piles, pipes in a trench, footings) cast none. The mask is drawn coarse and blurred, so
    the shadow is soft at phone size without the cost of a full-resolution blur."""
    gy = max(p[1] for b in base_parts for p in b.v)
    lx, ly, lz = cam.world_dir(LIGHT_V)                # towards the light; the shadow leans the other way
    hs = math.hypot(lx, lz) or 1.0
    sx, sz = -lx / hs * SHADOW_SLANT, -lz / hs * SHADOW_SLANT
    f = SHADOW_DOWN
    h, w = Hd // f + 2, Wd // f + 2
    surf = cairo.ImageSurface(cairo.FORMAT_A8, w, h)
    c = cairo.Context(surf)
    c.scale(SS / f, SS / f); c.translate(-bx0, -by0)
    any_ = False
    for part, drop, a in parts_drawn:
        bottom = min(p[1] for p in part.v) + drop
        if bottom < gy - 30: continue
        k = SHADOW_A * a / (1.0 + max(0.0, bottom - gy) / SHADOW_FALL)
        if k < 0.02: continue
        pts = []
        for p in part.v:
            hgt = max(0.0, p[1] + drop - gy)
            v = cam.view((p[0] + sx * hgt, gy, p[2] + sz * hgt))
            if v[2] <= 1: break
            pts.append(cam.proj(v))
        else:
            hull = _hull(pts)
            if len(hull) < 3: continue
            c.new_path(); c.move_to(*hull[0])
            for q in hull[1:]: c.line_to(*q)
            c.close_path(); c.set_source_rgba(0, 0, 0, k); c.fill(); any_ = True
    if not any_: return None
    surf.flush()
    st = surf.get_stride()
    m = np.frombuffer(surf.get_data(), np.uint8).reshape(h, st)[:, :w].astype(np.float32) / 255.0
    return _upsample(_blur(m, 2), Hd, Wd, f / 1.0)


def render(ctx, parts, cam, alpha=1.0, highlight=None, appear=None, ghost=None, hot_mix=1.0, hot_fill=0.0, clip=None,
           shadow=True):
    """Draw parts into a z-buffered layer, then composite onto ctx with `alpha`.
    appear(part) -> 0..1 controls build-up (drop-in + fade). highlight(part) -> True paints edges orange
    (hot_mix 0..1 blends them in from white; hot_fill > 0 also tints their faces orange, for the hook callout).
    ghost(part) -> True draws that part as faint blue edges only (no faces), hidden behind solid parts:
    the "x-ray" look for parts that aren't built yet. clip=(x0, y0, x1, y1) rasterises only that screen box
    (the hook lens renders a magnified model and only needs the lens). shadow: soft contact shadow of the parts on
    the ground plate (needs a base part; SHADOW = False turns it off engine-wide)."""
    # gather visible parts; composite far -> near so build-up fades blend correctly
    vis_parts = []
    for part in parts:
        a = 1.0 if appear is None else appear(part)
        if a <= 0: continue
        drop = (1 - ease(a)) * 400                                   # members drop into place
        vv = [cam.view((p[0], p[1] + drop, p[2])) for p in part.v]  # view space: x, y, depth (+ = away)
        if min(v[2] for v in vv) <= 1: continue
        sp = [cam.proj(v) for v in vv]                               # screen coords (1x)
        cz = sum(v[2] for v in vv) / 8
        vis_parts.append((cz, part, vv, sp, clamp(a), drop))
    if not vis_parts: return
    vis_parts.sort(key=lambda p: (not p[1].base, -p[0]))             # ground first, then far to near
    casters = [(p[1], p[5], p[4]) for p in vis_parts if not p[1].base and not (ghost and ghost(p[1]))]
    vis_parts = [p[:5] for p in vis_parts]

    # only rasterise the model's screen bounding box (the layer is mostly empty otherwise)
    allx = [x for _, _, _, sp, _ in vis_parts for x, y in sp]
    ally = [y for _, _, _, sp, _ in vis_parts for x, y in sp]
    bx0 = max(0, int(math.floor(min(allx))) - 2); bx1 = min(W, int(math.ceil(max(allx))) + 2)
    by0 = max(0, int(math.floor(min(ally))) - 2); by1 = min(H, int(math.ceil(max(ally))) + 2)
    if clip:
        bx0, by0 = max(bx0, int(clip[0])), max(by0, int(clip[1]))
        bx1, by1 = min(bx1, int(math.ceil(clip[2]))), min(by1, int(math.ceil(clip[3])))
    bw, bh = bx1 - bx0, by1 - by0
    if bw <= 0 or bh <= 0: return
    Hd, Wd = bh * SS, bw * SS
    pcol = np.zeros((Hd, Wd, 3), np.float32)      # premultiplied colour
    acov = np.zeros((Hd, Wd), np.float32)         # coverage / alpha
    zb = np.full((Hd, Wd), np.inf, np.float32)    # depth buffer (smaller = nearer)
    vis_parts = [(cz, part, vv, [((x - bx0) * SS, (y - by0) * SS) for x, y in sp], a)
                 for cz, part, vv, sp, a in vis_parts]

    # depth cue: parts further from the camera fade towards the background (faces) and get fainter edges, so the
    # model reads as 3D at phone size. The range comes from the whole model (not just what's built yet), so it
    # doesn't jump as parts drop in. The ground (base parts) is left as it was.
    dz = [cam.view(p)[2] for part in parts if not part.base for p in part.v]
    z_near, z_far = (min(dz), max(dz)) if dz else (0.0, 1.0)
    fog = lambda z: clamp((z - z_near) / max(z_far - z_near, 1.0)) if FOG else 0.0

    ghosts = [g for g in vis_parts if ghost and ghost(g[1])]
    vis_parts = [g for g in vis_parts if not (ghost and ghost(g[1]))]
    bases = [g[1] for g in vis_parts if g[1].base]
    shade_pending = bool(SHADOW and shadow and bases and casters)
    for cz, part, vv, sp, a in vis_parts:
        if shade_pending and not part.base:           # ground drawn: darken it under the parts, then draw them
            shade_pending = False
            sm = _contact_shadow(casters, bases, cam, bx0, by0, Hd, Wd)
            if sm is not None:
                pcol *= (1.0 - sm)[..., None]
        cv = tuple(sum(v[j] for v in vv) / 8 for j in range(3))
        for f in FACES:
            vf = [vv[i] for i in f]
            fc = tuple(sum(v[j] for v in vf) / 4 for j in range(3))
            n = _norm(_cross(_sub(vf[1], vf[0]), _sub(vf[3], vf[0])))
            if _dot(n, _sub(fc, cv)) < 0: n = (-n[0], -n[1], -n[2])   # outward
            if _dot(n, fc) >= 0: continue                              # faces away from the camera
            shade = 0.35 + 0.65 * max(0.0, _dot(n, LIGHT_V))           # light from upper-left-front
            col = mix(BG, BLUE, FILL.get(part.kind, 0.1) + 0.25 * shade)
            if not part.base:                   # callout parts fade out of the fog as their tint fades in
                hotk = clamp(hot_mix) if (hot_fill and highlight and highlight(part)) else 0.0
                if hotk < 1: col = mix(col, BG, FOG_FACE * fog(fc[2]) * (1 - hotk))
            if hot_fill and highlight and highlight(part):
                col = mix(col, ORANGE, clamp(hot_fill * hot_mix) * (0.55 + 0.45 * shade))
            P = [sp[i] for i in f]; D = [vv[i][2] for i in f]
            for i0, i1, i2 in _TRIS:
                _tri(pcol, acov, zb, [P[i0], P[i1], P[i2]], [D[i0], D[i1], D[i2]], col, a)

    # edges (hidden-line removed against the completed depth buffer), on top of the fills.
    # Every box edge is drawn and the per-pixel depth test hides the ones behind a surface.
    for cz, part, vv, sp, a in vis_parts:
        hot = bool(highlight and highlight(part)) and hot_mix > 0
        edge = mix(WHITE, ORANGE, hot_mix) if hot else WHITE
        ea = a * (0.8 + 0.15 * hot_mix if hot else 0.8)
        ew = (1.6 if part.kind != "ground" else 1.0) * (1 + 0.4 * hot_mix * bool(hot_fill) if hot else 1) * SS / 2.0
        for i, j in _EDGES:
            ef = 1.0 if part.base else FOG_EDGE[0] + (FOG_EDGE[1] - FOG_EDGE[0]) * fog((vv[i][2] + vv[j][2]) / 2)
            if hot: ef += (1.0 - ef) * clamp(hot_mix)                  # hot_mix 1 (hook, x-ray): no fog, as before
            _seg(pcol, acov, zb, sp[i], sp[j], vv[i][2], vv[j][2], edge, ea * ef, ew)

    for cz, part, vv, sp, a in ghosts:                               # x-ray: not built yet
        for i, j in _EDGES:
            _seg(pcol, acov, zb, sp[i], sp[j], vv[i][2], vv[j][2], BLUE, a * 0.45, 1.1 * SS / 2.0)

    # downsample SS -> 1x (box filter) and composite the bounding box onto the cairo context
    pcol = pcol.reshape(bh, SS, bw, SS, 3).mean((1, 3))
    acov = acov.reshape(bh, SS, bw, SS).mean((1, 3))
    buf = np.empty((bh, bw, 4), np.uint8)
    buf[..., 0] = np.clip(pcol[..., 2] * 255, 0, 255)   # B (cairo ARGB32 is premultiplied BGRA, little-endian)
    buf[..., 1] = np.clip(pcol[..., 1] * 255, 0, 255)   # G
    buf[..., 2] = np.clip(pcol[..., 0] * 255, 0, 255)   # R
    buf[..., 3] = np.clip(acov * 255, 0, 255)           # A
    buf = np.ascontiguousarray(buf)
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, bw)
    surf = cairo.ImageSurface.create_for_data(memoryview(buf), cairo.FORMAT_ARGB32, bw, bh, stride)
    ctx.save()
    ctx.set_source_surface(surf, bx0, by0)
    ctx.paint_with_alpha(clamp(alpha))
    ctx.restore()
    surf.finish()


def orbit_camera(model_cfg, yaw, pitch=None):
    m = model_cfg
    return Camera(m["target"], yaw, m.get("pitch", 20) if pitch is None else pitch, m["dist"], m["scale"], m.get("cx", 540), m["cy"])
