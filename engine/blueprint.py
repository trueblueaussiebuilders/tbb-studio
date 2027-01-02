"""True Blue Builds blueprint engine: drawing helpers + shared frame chrome.

A video spec module provides META, NARRATION, CAPTION and draw_section(ctx, t, tl).
Everything here is shared so each new video only defines its own section drawing.
"""
import math, os, random, re
import cairo

W, H, FPS = 1080, 1920, 30
# Dark-mode theme: white linework on near-black, electric blue brand accents, orange for "what's happening now"
BG = (0.035, 0.04, 0.05)
WHITE = (0.95, 0.96, 0.98)
BLUE = (0.25, 0.58, 1.0)
ORANGE = (1.0, 0.55, 0.12)
YEL = ORANGE                      # legacy name: active-step highlight
FONT = "DejaVu Sans Mono"
HANDLE = "@TRUEBLUEAUSSIEBUILDERS"
SERIES = "TRUE BLUE AUSSIE BUILDERS"

# Layout bands (keep key info out of the bottom ~20% and the right edge: Reels UI)
DRAW_TOP, DRAW_BOTTOM = 400, 1210   # section drawing area
PANEL_Y = 1298                      # step panel: number, title, then body text (was 1305)
BODY_SIZE, BODY_GAP = 36, 50        # step body text px / line pitch (was 32 / 46: about 11.5pt on a phone, now 13pt)
DRIFT = 0.045                       # slow camera on the 2D section: zooms in over odd steps, back out over even ones
DRIFT_FOCUS = (540, (DRAW_TOP + DRAW_BOTTOM) / 2)
DRIFT_CLIP = (54, 395, 1026, 1234)  # zoomed drawing stays inside the frame border, under the section label, above the ticks


# ---------------------------------------------------------------- maths
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def mix(a, b, k): return tuple(a[i] + (b[i] - a[i]) * k for i in range(3))
def prog(t, t0, d): return ease((t - t0) / d) if d > 0 else (1.0 if t >= t0 else 0.0)


# ---------------------------------------------------------------- timeline
class Timeline:
    """Scene timing: hook, N steps, result, end card. Durations come from the voiceover."""
    def __init__(self, tim):
        self.tim = tim
        self.n = len(tim["steps"])
        self.hook = tim["hook"]
        self.res0 = self.step_start(self.n + 1)
        self.end0 = self.res0 + tim["result"]
        self.duration = self.end0 + tim["end"]
        self.scenes = [(0, self.hook)] + [(self.step_start(i), self.step_end(i)) for i in range(1, self.n + 1)] \
            + [(self.res0, self.end0), (self.end0, self.duration)]

    def step_start(self, i): return self.hook + sum(self.tim["steps"][:i - 1])   # i = 1..N+1
    def step_end(self, i): return self.step_start(i) + self.tim["steps"][i - 1]
    def s(self, i): return self.step_start(i)

    def col(self, step, t):
        """Newest step's linework glows yellow, then settles to white."""
        if step is None: return WHITE
        return mix(YEL, WHITE, clamp((t - self.step_end(step)) / 0.6))


# ---------------------------------------------------------------- drawing helpers
def font(ctx, size, bold=False):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)


TEXT_NEW_PATH = True


def text(ctx, s, x, y, size, col, alpha=1.0, bold=False, anchor="l", spacing=0.0, chars=None):
    font(ctx, size, bold)
    if chars is not None: s = s[:chars]
    if spacing:
        widths = [ctx.text_extents(c).x_advance + spacing for c in s]
        total = sum(widths) - spacing if s else 0
    else:
        total = ctx.text_extents(s).x_advance
    if anchor == "c": x -= total / 2
    elif anchor == "r": x -= total
    ctx.set_source_rgba(*col, alpha)
    if spacing:
        for c, w in zip(s, widths):
            ctx.move_to(x, y); ctx.show_text(c); x += w
    else:
        ctx.move_to(x, y); ctx.show_text(s)
    # show_text leaves a current point at the end of the text, so a spec's next arc() / line_to() after a label
    # used to join it with a stray line (008's wedge, 030's diagonal). Clear it here (TEXT_NEW_PATH = False: old way).
    if TEXT_NEW_PATH: ctx.new_path()


def wrap(ctx, s, size, maxw, bold=False):
    font(ctx, size, bold)
    lines, cur = [], ""
    for w in s.split():
        trial = (cur + " " + w).strip()
        if ctx.text_extents(trial).x_advance > maxw and cur:
            lines.append(cur); cur = w
        else:
            cur = trial
    if cur: lines.append(cur)
    return lines


def polyline(ctx, pts, p, col, width=3.0, alpha=1.0, dash=None):
    """Draw a polyline progressively: p=0 nothing, p=1 complete."""
    if p <= 0: return
    segs = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    target = sum(segs) * p
    ctx.set_source_rgba(*col, alpha); ctx.set_line_width(width)
    ctx.set_dash(dash or [])
    ctx.set_line_cap(cairo.LINE_CAP_SQUARE); ctx.set_line_join(cairo.LINE_JOIN_MITER)
    ctx.move_to(*pts[0]); acc = 0
    for i, L in enumerate(segs):
        if acc + L >= target:
            k = (target - acc) / L if L else 1
            ctx.line_to(pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k)
            break
        ctx.line_to(*pts[i + 1]); acc += L
    ctx.stroke(); ctx.set_dash([])


def rect_pts(x1, y1, x2, y2): return [(x1, y1), (x2, y1), (x2, y2), (x1, y2), (x1, y1)]


def clip_rect(ctx, x1, y1, x2, y2):
    """ctx.save() + clip. Caller must ctx.restore()."""
    ctx.save(); ctx.rectangle(x1, y1, x2 - x1, y2 - y1); ctx.clip()


def dot(ctx, x, y, r, col, alpha=1.0):
    # new_path: text() leaves a current point, and arc() would otherwise join it into the dot as a filled wedge
    ctx.set_source_rgba(*col, alpha); ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()


def leader(ctx, p, col, tip, elbow, label, size=24, anchor="l"):
    """Leader line from tip to elbow, then label types on."""
    polyline(ctx, [tip, elbow], clamp(p * 2), col, 2)
    if p > 0: dot(ctx, tip[0], tip[1], 5, col, clamp(p * 4))
    n = int(len(label) * clamp(p * 2 - 1))
    dx = 10 if anchor == "l" else -10
    text(ctx, label, elbow[0] + dx, elbow[1] + 8, size, col, bold=True, anchor=anchor, chars=n)


LABEL_SIZE = 28      # leader labels: 28px bold (was 24px, about 9pt on a phone); plates scale with it


def label(ctx, p, col, tip, elbow, txt, anchor="l", a=1.0, size=None):
    """Shared leader label: leader from `tip` to `elbow`, then the text types on beside the elbow on a dark
    plate (so linework never strikes through it). p = 0..1 draw-on progress, a = overall fade (0..1),
    anchor "l" puts the text right of the elbow, "r" left of it. Specs used to copy their own 24px version;
    new specs should use this one (older specs that define their own keep working unchanged)."""
    if p <= 0 or a <= 0: return
    size = size or LABEL_SIZE
    if a < 1: ctx.push_group()
    polyline(ctx, [tip, elbow], clamp(p * 2), col, 2)
    dot(ctx, tip[0], tip[1], 5, col, clamp(p * 4))
    n = int(len(txt) * clamp(p * 2 - 1))
    if n > 0:
        font(ctx, size, True)
        w = ctx.text_extents(txt[:n]).x_advance
        x = elbow[0] + 10 if anchor == "l" else elbow[0] - 10 - w
        ph = round(size * 1.2)
        ctx.set_source_rgba(*BG, 0.92); ctx.rectangle(x - 6, elbow[1] - ph / 2, w + 12, ph); ctx.fill()
        text(ctx, txt, x, elbow[1] + round(size * 0.36), size, col, bold=True, chars=n)
    if a < 1: ctx.pop_group_to_source(); ctx.paint_with_alpha(a)


def gone(t, t0, d=0.5):
    """1 until t0, then fades to 0 over d seconds (for labels that are no longer relevant)."""
    return 1 - clamp((t - t0) / d)


# Animated dimension callouts (dim_v / dim_h). The dimension line grows out from its centre to both ends, the end
# ticks snap on as it arrives, and the label comes up on a dark plate (like leader labels) at 26px; a whole-number
# label ("600", "2400 TYP", "1200 mm") counts up from zero as it appears, so the drawing visibly "measures".
# Used to be a line drawn from one end with a 24px label straight on the linework (hard to read over hatching).
# DIM_ANIM = False restores the old look engine-wide.
DIM_ANIM = True
DIM_SIZE = 26          # was 24 with no plate; the plate stays ~5px clear of the line and of a part ~40px away
DIM_GROW = 0.55          # fraction of p spent growing the line out from the centre
_DIM_NUM = re.compile(r"^(\d{2,5})(\s.*)?$")


def dim_text(label, k):
    """The label as shown at count-up progress k (0..1): a whole-number label counts up from 0 (padded with leading
    spaces to the final width, so the monospace label never jitters); anything else is returned unchanged."""
    m = _DIM_NUM.match(label or "")
    if not m or k >= 1: return label
    n = m.group(1); v = int(n)
    cur = int(round(v * ease(k)))
    if v >= 200: cur = int(round(cur / 10.0)) * 10 if k < 0.999 else v     # count in tens: reads as measuring
    return str(min(cur, v)).rjust(len(n)) + (m.group(2) or "")


def _dim_label(ctx, label, x, y, p, col):
    """Plate + label centred on (x, y) (baseline at y) in the current (possibly rotated) user space."""
    a = clamp((p - DIM_GROW + 0.1) / 0.25)
    if a <= 0 or not (label or "").strip(): return
    k = clamp((p - DIM_GROW + 0.1) / (1.0 - DIM_GROW))
    font(ctx, DIM_SIZE, True)
    w = ctx.text_extents(label).x_advance
    ph = round(DIM_SIZE * 1.2)
    ctx.set_source_rgba(*BG, 0.92 * a); ctx.new_path()
    ctx.rectangle(x - w / 2 - 6, y - round(DIM_SIZE * 0.36) - ph / 2, w + 12, ph); ctx.fill()
    text(ctx, dim_text(label, k), x - w / 2, y, DIM_SIZE, col, alpha=a, bold=True)
    ctx.new_path()


def _dim_line(ctx, a, b, p, col):
    """Dimension line a -> b growing out from its midpoint, with extension ticks and oblique slashes at the ends."""
    g = ease(clamp(p / DIM_GROW))
    if g <= 0: return
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    pa = (mx + (a[0] - mx) * g, my + (a[1] - my) * g)
    pb = (mx + (b[0] - mx) * g, my + (b[1] - my) * g)
    polyline(ctx, [(mx, my), pa], 1, col, 2); polyline(ctx, [(mx, my), pb], 1, col, 2)
    tk = ease(clamp((p - DIM_GROW * 0.8) / 0.25))           # ticks snap on as the line reaches the ends
    if tk <= 0: return
    vert = abs(b[0] - a[0]) < abs(b[1] - a[1])
    for x, y in (a, b):
        e = 14 * tk
        polyline(ctx, [(x - e, y), (x + e, y)] if vert else [(x, y - e), (x, y + e)], 1, col, 2)
        s = 9 * tk
        polyline(ctx, [(x - s, y + s), (x + s, y - s)], 1, col, 3)


def dim_v(ctx, x, y1, y2, label, p, col=BLUE):
    if not DIM_ANIM:
        polyline(ctx, [(x, y1), (x, y2)], p, col, 2)
        for y in (y1, y2):
            polyline(ctx, [(x - 14, y), (x + 14, y)], p, col, 2)
            polyline(ctx, [(x - 9, y + 9), (x + 9, y - 9)], p, col, 3)
        ctx.save(); ctx.translate(x - 14, (y1 + y2) / 2); ctx.rotate(-math.pi / 2)
        text(ctx, label, 0, 0, 24, col, alpha=clamp(p * 2 - 1), bold=True, anchor="c"); ctx.restore()
        return
    if p <= 0: return
    _dim_line(ctx, (x, y1), (x, y2), p, col)
    ctx.save(); ctx.translate(x - 11, (y1 + y2) / 2); ctx.rotate(-math.pi / 2)
    _dim_label(ctx, label, 0, 0, p, col); ctx.restore()


def dim_h(ctx, y, x1, x2, label, p, col=BLUE):
    if not DIM_ANIM:
        polyline(ctx, [(x1, y), (x2, y)], p, col, 2)
        for x in (x1, x2):
            polyline(ctx, [(x, y - 14), (x, y + 14)], p, col, 2)
            polyline(ctx, [(x - 9, y + 9), (x + 9, y - 9)], p, col, 3)
        text(ctx, label, (x1 + x2) / 2, y - 14, 24, col, alpha=clamp(p * 2 - 1), bold=True, anchor="c")
        return
    if p <= 0: return
    _dim_line(ctx, (x1, y), (x2, y), p, col)
    _dim_label(ctx, label, (x1 + x2) / 2, y - 11, p, col)


def earth_hatch(ctx, x1, y1, x2, y2, col, alpha=0.35, reveal=1.0):
    clip_rect(ctx, x1, y1, x1 + (x2 - x1) * reveal, y2)
    ctx.set_source_rgba(*col, alpha); ctx.set_line_width(2)
    h = y2 - y1
    for k in range(int(-h) - 40, int(x2 - x1) + 40, 36):
        for j in range(3):
            ctx.move_to(x1 + k + j * 8, y2); ctx.line_to(x1 + k + j * 8 + h, y1)
    ctx.stroke(); ctx.restore()


def gravel(seed, x1, y1, x2, y2, n):
    rng = random.Random(seed)
    return [(rng.uniform(x1, x2), rng.uniform(y1, y2), rng.uniform(2, 4.5)) for _ in range(n)]


def draw_gravel(ctx, pts, col, alpha=0.55):
    ctx.set_source_rgba(*col, alpha); ctx.set_line_width(1.6)
    for x, y, r in pts:
        ctx.new_sub_path(); ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.stroke()


def concrete_points(seed, x1, y1, x2, y2, n, inside=lambda x, y: True):
    rng = random.Random(seed)
    pts = [(rng.uniform(x1, x2), rng.uniform(y1, y2), rng.random()) for _ in range(n)]
    return [p for p in pts if inside(p[0], p[1])]


def draw_concrete(ctx, pts, col, alpha=0.75):
    """Standard concrete section symbol: stipple + aggregate triangles."""
    for x, y, r in pts:
        ctx.set_source_rgba(*col, alpha)
        if r < 0.7:
            ctx.arc(x, y, 1.8, 0, 2 * math.pi); ctx.fill()
        else:
            ctx.move_to(x, y - 5); ctx.line_to(x + 5, y + 4); ctx.line_to(x - 5, y + 4); ctx.close_path()
            ctx.set_line_width(1.5); ctx.stroke()


def stamp(ctx, label, x, y, p, col, fade=0.0, angle=-0.12):
    if p <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(angle)
    sc = 1.4 - 0.4 * p; ctx.scale(sc, sc)
    a = p * (1 - 0.65 * fade)
    ctx.set_source_rgba(*col, a); ctx.set_line_width(4)
    ctx.rectangle(-150, -42, 300, 84); ctx.stroke()
    ctx.set_line_width(2); ctx.rectangle(-140, -32, 280, 64); ctx.stroke()
    text(ctx, label, 0, 13, 40, col, alpha=a, bold=True, anchor="c", spacing=3)
    ctx.restore()


# ---------------------------------------------------------------- detail callout (a zoomed box in the top band)
DETAIL_START = 0.12      # the box starts this fraction of its size, centred on the source marker, and grows out of it
DETAIL_LINK_A = 0.55     # connector lines (marker -> box corners) alpha


def _detail_rect(box, src, g):
    """Current (x0, y0, x1, y1) and content scale of a detail box that is `g` (0..1) of the way out of `src`."""
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    if src is None:
        return box, 1.0
    s = DETAIL_START + (1 - DETAIL_START) * g
    cx = src[0] + ((x0 + x1) / 2 - src[0]) * g
    cy = src[1] + ((y0 + y1) / 2 - src[1]) * g
    return (cx - bw * s / 2, cy - bh * s / 2, cx + bw * s / 2, cy + bh * s / 2), s


def _detail_corners(rect, src):
    """The two corners of `rect` that bound it as seen from `src` (the outermost lines of sight)."""
    x0, y0, x1, y1 = rect
    cs = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    base = math.atan2(my - src[1], mx - src[0])
    ang = [(math.atan2(y - src[1], x - src[0]) - base + math.pi) % (2 * math.pi) - math.pi for x, y in cs]
    return cs[ang.index(min(ang))], cs[ang.index(max(ang))]


def detail_open(ctx, k, box, src=None, title="DETAIL A", tag=None, col=BLUE):
    """Start drawing a zoomed detail box (call detail_close(ctx) when its contents are drawn).

    k: 0..1 visibility, from the spec's own fade (e.g. prog(t, s3, 0.6) * gone(t, s6, 0.4)). While k rises the box
    grows out of the source marker on the drawing (and shrinks back into it as k falls), with connector lines from the
    marker to the box, so the viewer sees where the zoom comes from.
    box: final (x0, y0, x1, y1) of the box (usually in the top band, 440-720). Draw the contents in these coordinates;
    they are scaled and clipped with the box.
    src: (x, y, r) of the part being zoomed on the drawing: a dashed circle marks it, labelled with `tag` (default: the
    title's last word, e.g. "A"). None: no marker, no connectors, the box just fades in (an inset, not a zoom).
    Returns the box's alpha (0 and draws nothing while k <= 0); pass it to detail_close(ctx, a) when it's > 0:

        a = detail_open(ctx, k, (330, 440, 990, 640), src=(318, 850, 32))
        if a:
            ...draw the contents in box coordinates...
            detail_close(ctx, a)
    """
    if k <= 0: return 0.0
    g = ease(clamp(k))
    a = clamp(k * 2.5)
    rect, s = _detail_rect(box, src, g)
    x0, y0, x1, y1 = rect
    ctx.push_group()
    if src is not None:
        sx, sy, sr = src
        ctx.set_source_rgba(*col, 1); ctx.set_line_width(2.5); ctx.set_dash([7, 5]); ctx.new_path()
        ctx.arc(sx, sy, sr, 0, 2 * math.pi); ctx.stroke(); ctx.set_dash([])
        tg = tag if tag is not None else title.split()[-1]
        if tg:
            font(ctx, 26, True)
            tw = ctx.text_extents(tg).x_advance
            tx, ty = sx + sr * 0.75 + 6, sy - sr * 0.75 - 4
            ctx.set_source_rgba(*BG, 0.9); ctx.rectangle(tx - 4, ty - 22, tw + 8, 28); ctx.fill()
            text(ctx, tg, tx, ty, 26, col, bold=True)
        for cx_, cy_ in _detail_corners(rect, (sx, sy)):
            d = math.hypot(cx_ - sx, cy_ - sy)
            if d > sr + 4:
                ux, uy = (cx_ - sx) / d, (cy_ - sy) / d
                polyline(ctx, [(sx + ux * sr, sy + uy * sr), (cx_, cy_)], 1, col, 2, alpha=DETAIL_LINK_A)
    ctx.set_source_rgba(*BG, 0.95); ctx.new_path(); ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.fill()
    polyline(ctx, rect_pts(x0, y0, x1, y1), 1, WHITE, 2, alpha=0.75)
    ctx.save()
    ctx.new_path(); ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.clip()
    bx0, by0 = box[0], box[1]
    ctx.translate(x0, y0); ctx.scale(s, s); ctx.translate(-bx0, -by0)
    if title:
        text(ctx, title, box[2] - 16, by0 + 28, 22, col, bold=True, anchor="r", spacing=1)
    return a


def detail_close(ctx, a=1.0):
    """Finish a detail box started with detail_open() (a = the alpha it returned)."""
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(clamp(a))


# ---------------------------------------------------------------- caption
QUESTION_FIRST = True    # the caption question opens the caption (was: after the first line)


# Instagram caps a Reel's caption at five hashtags (announced 2025-12-18, rolled out gradually); every spec up to 046
# ends with 7-8. caption() keeps the account tag plus the first four others in the spec's order (specs list the most
# specific topic tags first and the generic ones, #construction #australia, last), so older specs need no edit.
# A caption Instagram has to trim, or may one day refuse, is also a caption publish/instagram.py's recovery lookup
# (_find_published compares captions exactly) can't match. HASHTAG_MAX = None turns the cap off.
HASHTAG_MAX = 5
BRAND_TAG = "#trueblueaussiebuilders"
_TAG = re.compile(r"#\w+")


def cap_hashtags(text, n=None):
    """Trim the caption's trailing hashtag line(s) so the whole caption carries at most n hashtags (default
    HASHTAG_MAX): the account tag always stays, then the earliest others; duplicates go first."""
    n = HASHTAG_MAX if n is None else n
    if not n: return text
    lines = text.rstrip("\n").split("\n")
    k = len(lines)
    while k > 0 and lines[k - 1].strip() and not _TAG.sub("", lines[k - 1]).strip():
        k -= 1                                            # lines[k:] hold only hashtags
    body, tags = lines[:k], [t for l in lines[k:] for t in _TAG.findall(l)]
    if not tags: return text
    seen, uniq = set(), []
    for t_ in tags:
        if t_.lower() not in seen: seen.add(t_.lower()); uniq.append(t_)
    room = max(0, n - len(_TAG.findall("\n".join(body))))
    brand = [t_ for t_ in uniq if t_.lower() == BRAND_TAG]
    others = [t_ for t_ in uniq if t_.lower() != BRAND_TAG][:max(0, room - len(brand[:1]))]
    keep = set(others) | set(brand[:1] if room else [])
    out = [t_ for t_ in uniq if t_ in keep]
    return "\n".join(body + ([" ".join(out)] if out else [])).rstrip("\n")


def caption(spec):
    """The Instagram caption. If META["question"] is set (one short, easy-to-answer question), it now opens the
    caption: Reels show only the caption's first line over the video (cut off before "... more"), so a question in
    the second paragraph was never seen by most viewers (0 comments on 017-021 with it there).
    META["question_at"] = "second" puts it back after the first line. Specs without a question are unchanged.
    The trailing hashtags are capped at HASHTAG_MAX (see cap_hashtags)."""
    cap = cap_hashtags(spec.CAPTION.strip("\n"))
    q = spec.META.get("question", "").strip()
    if not q: return cap
    if QUESTION_FIRST and spec.META.get("question_at", "first") == "first":
        return q + "\n\n" + cap
    first, sep, rest = cap.partition("\n")
    return first + "\n\n" + q + ("\n" + rest if sep else "")


# ---------------------------------------------------------------- background
_BG = None
def background():
    global _BG
    if _BG is not None: return _BG
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
    c.set_source_rgb(*BG); c.paint()
    g = cairo.RadialGradient(W / 2, H * 0.42, 100, W / 2, H * 0.42, 1100)
    g.add_color_stop_rgba(0, *BLUE, 0.10); g.add_color_stop_rgba(1, *BLUE, 0.0)
    c.set_source(g); c.paint()
    for i in range(0, max(W, H), 30):
        major = i % 150 == 0
        c.set_source_rgba(*BLUE, 0.13 if major else 0.055); c.set_line_width(1.5 if major else 1)
        if i <= W: c.move_to(i + .5, 0); c.line_to(i + .5, H); c.stroke()
        c.move_to(0, i + .5); c.line_to(W, i + .5); c.stroke()
    c.set_source_rgba(*WHITE, 0.35); c.set_line_width(3); c.rectangle(40, 60, W - 80, H - 120); c.stroke()
    c.set_line_width(1.5); c.rectangle(52, 72, W - 104, H - 144); c.stroke()
    _BG = s
    return s


# ---------------------------------------------------------------- full frame
_MODEL_CACHE = {}
def _model(spec):
    """(parts, cfg) of the finished model: parts marked removed() (taken out during the build) are left out."""
    if not hasattr(spec, "model3d"): return None
    # cached on the spec module itself (an id(spec) key could be reused by a later spec in the same process)
    if getattr(spec, "_model3d_cache", None) is None:
        parts, cfg = spec.model3d()
        spec._model3d_full = list(parts)
        spec._model3d_cache = ([p for p in parts if getattr(p, "until", None) is None], cfg)
    return spec._model3d_cache


REMOVED_PARTS = True     # engine-wide switch: False draws removed() parts nowhere (as if the spec hadn't made them)


def _model_full(spec):
    """Every part the spec made, the ones taken out during the build (three_d.removed()) included."""
    m = _model(spec)
    if not m: return None
    return spec._model3d_full if REMOVED_PARTS else m[0]


def has_removed(spec):
    m = _model(spec)
    return bool(m) and REMOVED_PARTS and len(_model_full(spec)) != len(m[0])


def model_at(spec, upto):
    """The parts standing at build stage `upto` (an x-ray's "built so far"): the finished model plus the removed()
    parts that haven't come out yet (their `until` is above `upto`). Later orders are in it too (drawn as ghosts).
    Same list object for the same stage, so part indices (tag layouts) stay valid."""
    m = _model(spec)
    if not m: return None
    if not has_removed(spec): return m[0]
    c = getattr(spec, "_model_at_cache", None)
    if c is None or c[0] is not m: c = spec._model_at_cache = (m, {})
    if upto not in c[1]:
        c[1][upto] = [p for p in _model_full(spec) if getattr(p, "until", None) is None or p.until > upto]
    return c[1][upto]


def xray_hl(xc):
    """highlight(part) for an x-ray: its `hot` build orders, and with "removed" in `hot`, the parts still standing
    that come out later (e.g. "hot": ["removed"] lights up the old wall before it's cut out)."""
    hot = set(xc.get("hot", []))
    rem = "removed" in hot
    return lambda p: not p.base and (p.order in hot or (rem and getattr(p, "until", None) is not None))


def _draw3d(ctx, spec, cy, yaw, alpha=1.0, appear=None, pitch=None, scale_mul=1.0, highlight=None, ghost=None,
            hot_mix=1.0, hot_fill=0.0, parts=None):
    from engine import three_d as td
    model, cfg = _model(spec)
    parts = model if parts is None else parts
    cam = td.Camera(cfg["target"], yaw, cfg.get("pitch", 18) if pitch is None else pitch, cfg["dist"],
                    cfg["scale"] * scale_mul, 540, cy)
    td.render(ctx, parts, cam, alpha=alpha, appear=appear, highlight=highlight, ghost=ghost, hot_mix=hot_mix,
              hot_fill=hot_fill, shadow=spec.META.get("shadow", True))


# ---------------------------------------------------------------- hook callout on the 3D model
HOT_FILL = 0.42          # how strongly the hook's parts are tinted orange (faces); edges go fully orange
HOT_POP = 0.35           # extra tint in the flash that lands with the orange punchline


def hook_hot(spec):
    """highlight(part) for the parts the hook is about (META["hook_hot"]), or None.
    Entries are build orders (ints) or part kinds (strings), e.g. [2] or ["steel"] or [4, 5, 6, 7, 8].
    Those parts are tinted orange in the hook, on the cover and as the end card loops back to the hook, so the
    first frame shows exactly what the claim is about."""
    hot = spec.META.get("hook_hot")
    if not hot or not _model(spec): return None
    orders = {h for h in hot if isinstance(h, int)}
    kinds = {h for h in hot if isinstance(h, str)}
    return lambda p: not p.base and (p.order in orders or p.kind in kinds)


HOOK_SIZE = 84           # hook claim text px (was 64): the biggest text on frame 0, above the 76px title
HOOK_MAXW = 840          # longest hook line must fit this width, else the hook shrinks to fit
HOOK_POPW = 900          # the punchline's pop-in (up to 1.18x) is capped so it never grows wider than this
HOOK_Y0 = 470            # first hook line baseline (videos with a 3D model)
HOOK_SUB_GAP = 82        # hook_sub baseline below the punchline's baseline (keeps it where it was at 64px)


def hook_type(ctx, spec):
    """(size, line pitch) for the hook claim. The claim used to be 64px, smaller than the header title (76px), so on
    a phone the topic name was the loudest text on the autoplay frame. Now it's up to 84px (about 30pt on a phone),
    shrunk only as far as the longest line needs to fit HOOK_MAXW. META["hook_size"] = 64 restores the old size."""
    lines = spec.META["hook"]
    size = spec.META.get("hook_size", HOOK_SIZE)
    font(ctx, size, True)
    w = max(ctx.text_extents(l).x_advance for l in lines) or 1
    size = max(56, min(size, int(size * HOOK_MAXW / w)))
    return size, max(82, round(size * 1.22))


# Full claim on frame 0: every hook line is on screen from the first frame (Reels autoplay starts on frame 0, and a
# sound-off viewer used to read only the first line, e.g. "THIS OFFICE"). The punchline is orange from frame 0 and
# pops (a quick 1 -> 1.04-1.18x -> 1 bump with a bright flash) on the hook's thump sound instead of typing in, so
# the first second still has its beat. HOOK_FULL = False (or META["hook_full"] = False) restores the old reveal,
# where the lines after the first landed over ~0.8s.
HOOK_FULL = True
HOOK_BUMP_UP = 0.10      # s: punchline grows to its pop size ...
HOOK_BUMP_DOWN = 0.35    # ... and settles back over this


def hook_full(spec): return bool(spec.META.get("hook_full", HOOK_FULL))


def hook_thump_t(spec):
    """When the hook's punchline lands (the thump in engine/audio.py's sfx() is placed here)."""
    last = len(spec.META["hook"]) - 1
    return 0.15 + (last - 1) * 0.3 + 0.15


def hook_bump(spec, t):
    """0..1..0 envelope of the full-claim punchline pop (peak HOOK_BUMP_UP s after the thump)."""
    u = t - hook_thump_t(spec)
    if u <= 0 or u >= HOOK_BUMP_UP + HOOK_BUMP_DOWN: return 0.0
    return ease(u / HOOK_BUMP_UP) if u < HOOK_BUMP_UP else 1 - ease((u - HOOK_BUMP_UP) / HOOK_BUMP_DOWN)


def hook_pop(spec, t):
    """Hook callout tint at time t: on from frame 0, with a flash as the orange punchline pops in."""
    last = len(spec.META["hook"]) - 1
    tp = 0.6 + (last - 1) * 0.3                 # when the punchline pops (see draw_frame's hook block)
    if hook_full(spec): tp = hook_thump_t(spec) + HOOK_BUMP_UP - 0.06   # flash with the full-claim bump's peak
    k = clamp((t - tp) / 0.12) * (1 - clamp((t - tp - 0.12) / 0.6))
    return HOT_FILL + HOT_POP * k


HOOK_TAG_SIZE = 32       # hook tag text px (leader labels are 28px)
HOOK_TAG_GAP = 40        # px between the whole model's screen box and the tag plate
HOOK_TAG_BOTTOM = 1520   # the tag plate stays above this (the Reels caption/UI covers the bottom 20%)
HOOK_TAG_X = (90, 930)   # ... and inside these (the Reels buttons sit over the right edge)


def _hot_faces(spec, cam, parts=None, hl=None):
    """Screen points (part index, face index, (x, y)) of the camera-facing faces of the hook's callout parts
    (or of the parts `hl` picks) in `parts` (default the finished model)."""
    from engine import three_d as td
    hl = hl or hook_hot(spec)
    parts = _model(spec)[0] if parts is None else parts
    out = []
    for pi, p in enumerate(parts):
        if not hl(p): continue
        vv = [cam.view(v) for v in p.v]
        if min(v[2] for v in vv) <= 1: continue
        cv = tuple(sum(v[j] for v in vv) / 8 for j in range(3))
        for fi, f in enumerate(td.FACES):
            vf = [vv[i] for i in f]
            fc = tuple(sum(v[j] for v in vf) / 4 for j in range(3))
            n = td._norm(td._cross(td._sub(vf[1], vf[0]), td._sub(vf[3], vf[0])))
            if td._dot(n, td._sub(fc, cv)) < 0: n = (-n[0], -n[1], -n[2])
            if td._dot(n, fc) >= 0: continue                         # faces away from the camera
            out.append((pi, fi, cam.proj(fc)))
    return out


def _tag_cam(spec, cy, yaw, z=1.0):
    from engine import three_d as td
    cfg = _model(spec)[1]
    return td.Camera(cfg["target"], yaw, cfg.get("pitch", 18), cfg["dist"], cfg["scale"] * z, 540, cy)


# Hook push-in: the hook's model used to only turn 14 degrees over ~3s, so frames 0-3s looked almost the same (049
# review). Now the camera also pushes in slowly over the hook, HOOK_PUSH (10%) in all, eased out so it moves from
# frame 0, with the lens and the tag tracking it. As much of the move as fits goes past the spec's framing (scale
# 1 -> 1 + push, capped so the pushed-in model stays inside the safe area: x 60-1000, above the Reels UI, under the
# hook text, and the tag still finds clear space); the rest starts a touch wider on frame 0 (scale 1 - pull), so a
# model that already fills its band still gets the full move. The end card eases back to frame 0's scale, so the
# loop stays seamless. META["hook_push"] = 0.05 sets the move per video (0 or False: off), HOOK_PUSH = 0 engine-wide.
HOOK_PUSH = 0.10
HOOK_PUSH_MIN = 0.025        # below this the move isn't worth having: no push
HOOK_SAFE_X = (60, 1000)     # the pushed-in model (and its ground plate) stays inside these ...
HOOK_SAFE_BOTTOM = 1530      # ... and above this (the Reels caption/UI covers the bottom 20%)


def hook_push_max(spec, ctx=None):
    """The hook's push-in for this video (0..HOOK_PUSH), worked out once (cached on the spec): the most (up to the
    requested amount) that keeps the finished model, at the hook's last angle, inside the safe area and below the
    hook text."""
    if hasattr(spec, "_hook_push"): return spec._hook_push
    want = spec.META.get("hook_push", HOOK_PUSH)
    want = float(want or 0.0)
    p = 0.0
    m3 = _model(spec)
    if m3 and want > 0:
        import numpy as np
        cfg = m3[1]
        cy, yaw = cfg.get("cy_hook", 1010), cfg["yaw"] + 14
        top = HOOK_Y0 + 40
        if ctx is not None:
            size, gap = hook_type(ctx, spec)
            top = HOOK_Y0 + (len(spec.META["hook"]) - 1) * gap + HOOK_SUB_GAP + 12
        def fits(q):
            if q <= 0: return True
            a = _model_layer(spec, cy, yaw, cam=_tag_cam(spec, cy, yaw, 1 + q))[0]
            ys, xs = np.nonzero(a)
            if not len(xs): return False
            a0 = _model_layer(spec, cy, yaw)[0]                      # don't fail a model that already sits there
            ys0, xs0 = np.nonzero(a0)
            return (xs.min() >= min(HOOK_SAFE_X[0], xs0.min()) and xs.max() <= max(HOOK_SAFE_X[1], xs0.max())
                    and ys.max() <= max(HOOK_SAFE_BOTTOM, ys0.max()) and ys.min() >= min(top, ys0.min()))
        q = want
        while q >= HOOK_PUSH_MIN:
            if fits(q): p = q; break
            q -= 0.01
    spec._hook_push = round(p, 3)
    return spec._hook_push


def hook_zoom_range(spec):
    """(scale on frame 0, scale at the cut) for the hook's model: the move is HOOK_PUSH in all, as much of it as fits
    past the spec's framing (hook_push_max), the rest by starting wider."""
    want = spec.META.get("hook_push", HOOK_PUSH)
    want = float(want or 0.0)
    if want <= 0 or not _model(spec): return 1.0, 1.0
    p = min(hook_push_max(spec), want)
    return 1 - (want - p), 1 + p


def hook_zoom(spec, tl, t):
    """Camera scale multiplier for the hook's model at time t: frame 0's scale, easing out to the cut's."""
    z0, z1 = hook_zoom_range(spec)
    u = clamp(t / max(tl.hook + 0.4, 0.5))
    return z0 + (z1 - z0) * (1 - (1 - u) ** 2)


def _model_layer(spec, cy, yaw, highlight=None, solid_only=False, parts=None, cam=None):
    """The finished model (or `parts`) rendered alone at the hook's camera (or `cam`): (alpha mask HxW,
    RGB HxWx3) as numpy arrays. solid_only leaves out the ground (base parts)."""
    import numpy as np
    import cairo as _cairo                      # the real module (tools/check.py swaps this module's `cairo`)
    from engine import three_d as td
    surf = _cairo.ImageSurface(_cairo.FORMAT_ARGB32, W, H)
    parts = [p for p in (_model(spec)[0] if parts is None else parts) if not (solid_only and p.base)]
    td.render(_cairo.Context(surf), parts, cam or _tag_cam(spec, cy, yaw), highlight=highlight,
              hot_fill=HOT_FILL if highlight else 0.0)
    a = np.frombuffer(surf.get_data(), np.uint8).reshape(H, surf.get_stride() // 4, 4)[:, :W]
    return a[..., 3] > 30, a[..., 2::-1].astype(np.float32)          # BGRA -> RGB (premultiplied)


def hook_tag_layout(spec, ctx):
    """Where the hook tag goes, worked out once (cached on the spec) from the finished model's silhouette over the
    hook's turn (frame-0 angle to +14 degrees): the plate goes in the free space nearest a visible face of the
    callout parts, under the hook text and above the Reels UI, never on the structure (the ground plate is fine); the leader runs from that face's
    centre to the plate. The same face is tracked as the model turns, so the tag never jumps.
    None if the spec has no META["hook_tag"] or there's nowhere free to put it."""
    if hasattr(spec, "_hook_tag_layout"): return spec._hook_tag_layout
    L = None
    tag = spec.META.get("hook_tag", "").strip().upper()
    hl = hook_hot(spec) if tag else None
    if hl:
        import numpy as np
        cfg = _model(spec)[1]
        cy, yaw = cfg.get("cy_hook", 1010), cfg["yaw"]
        rgb = _model_layer(spec, cy, yaw, highlight=hl)[1]
        mask = np.zeros((H, W), bool)                               # the tag may sit on the ground plate, not on the build
        hook_push_max(spec, ctx)                                    # ... over the hook's push-in too
        z0, zp = hook_zoom_range(spec)
        zm = z0 + (zp - z0) * 0.75
        for dy, z in ((0, z0), (0, 1.0), (7, zm), (7, 1.0), (14, 1.0), (14, zp)):
            mask = mask | _model_layer(spec, cy, yaw + dy, solid_only=True, cam=_tag_cam(spec, cy, yaw + dy, z))[0]
        # visible callout faces: the face centre's pixel is orange-tinted (red well above blue), not hidden
        # prefer callout parts that are already built on frame 0 (the hook starts the model hook_start built)
        parts = _model(spec)[0]
        n = max(p.order for p in parts) + 1
        f0 = clamp(spec.META.get("hook_start", 0.5), 0.0, 1.05)
        early = lambda pi: parts[pi].order / n <= f0 - 0.05
        cands = _hot_faces(spec, _tag_cam(spec, cy, yaw))
        if any(early(c[0]) for c in cands): cands = [c for c in cands if early(c[0])]
        faces = []
        for pi, fi, (x, y) in cands:
            xi, yi = int(round(x)), int(round(y))
            if 0 <= xi < W and 0 <= yi < H and rgb[yi, xi, 0] > rgb[yi, xi, 2] + 25:
                faces.append((pi, fi, x, y))
        size, gap = hook_type(ctx, spec)
        sub_y = HOOK_Y0 + (len(spec.META["hook"]) - 1) * gap + HOOK_SUB_GAP
        discs = lens_discs(spec, ctx, cy, (yaw, yaw, yaw + 7, yaw + 14), (z0, 1.0, zm, zp))
        if discs:                                   # hook lens on: the tag keeps clear of it, leader from its ring
            gy, gx = np.ogrid[:H, :W]
            for dx_, dy_, r in discs:
                mask = mask | ((gx - dx_) ** 2 + (gy - dy_) ** 2 < (r + 10) ** 2)
            ll = hook_lens_layout(spec, ctx)
            faces = [(ll["pi"], ll["fi"], discs[0][0], discs[0][1])]
        L = _place_tag(ctx, tag, mask, faces, sub_y + 34, HOOK_TAG_BOTTOM)
        if L is None and zp > 1:                    # no room for the tag past the framing: keep the tag, start wider
            spec._hook_push = 0.0
            return hook_tag_layout(spec, ctx)
    spec._hook_tag_layout = L
    return L


def _place_tag(ctx, tag, mask, faces, ytop, ybot, xr=HOOK_TAG_X):
    """Free spot for a tag plate between ytop/ybot and inside xr, clear of `mask` (the model's silhouette), with
    the shortest leader to one of `faces` [(part index, face index, x, y)]. Layout dict or None."""
    import numpy as np
    font(ctx, HOOK_TAG_SIZE, True)
    pw = ctx.text_extents(tag).x_advance + 32
    ph = round(HOOK_TAG_SIZE * 1.2) + 10
    m = 14                                                         # clear margin around the plate
    ii = np.pad(mask.astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    best = None
    for py in range(int(ytop + ph / 2), int(ybot - ph / 2) + 1, 6):
        y0, y1 = int(py - ph / 2 - m), int(py + ph / 2 + m)
        for px in range(int(xr[0] + pw / 2), int(xr[1] - pw / 2) + 1, 6):
            x0, x1 = int(px - pw / 2 - m), int(px + pw / 2 + m)
            if ii[y1, x1] - ii[y0, x1] - ii[y1, x0] + ii[y0, x0]: continue      # touches the model
            for pi, fi, fx, fy in faces:
                ex = clamp(fx, px - pw / 2, px + pw / 2); ey = clamp(fy, py - ph / 2, py + ph / 2)
                d = math.hypot(fx - ex, fy - ey)
                cost = d + 3 * max(0, 50 - d) + 0.15 * abs(fx - px)  # short leader, not stubby, plate roughly over it
                if best is None or cost < best[0]: best = (cost, pi, fi, px, py)
    if not best: return None
    return {"tag": tag, "pi": best[1], "fi": best[2], "x": best[3], "y": best[4], "pw": pw, "ph": ph}


def draw_hook_tag(ctx, spec, cy, yaw, alpha=1.0, appear=None, pop=0.0, z=1.0):
    """Hook tag: a short orange leader from the part the hook's claim is about to a 2-3 word tag
    (META["hook_tag"], e.g. "SAND SURROUND"), so the claim reads with the sound off. Drawn on frame 0 of the hook
    and faded back in at the end of the end card, so the loop stays seamless. pop (0..1) briefly enlarges the plate
    with the punchline's flash."""
    L = hook_tag_layout(spec, ctx)
    if not L or alpha <= 0: return
    from engine import three_d as td
    part = _model(spec)[0][L["pi"]]
    if appear is not None: alpha *= clamp(appear(part) * 2 - 1)
    if alpha <= 0.01: return
    cam = _tag_cam(spec, cy, yaw, z)
    vv = [cam.view(part.v[i]) for i in td.FACES[L["fi"]]]
    ax, ay = cam.proj(tuple(sum(v[j] for v in vv) / 4 for j in range(3)))
    rim = lens_rim(spec, cy, yaw, (L["x"], L["y"]), z)
    if rim: ax, ay = rim                            # the lens covers the part: the leader starts at its ring
    _draw_tag(ctx, L, ax, ay, alpha, pop)


def _draw_tag(ctx, L, ax, ay, alpha=1.0, pop=0.0):
    """Orange leader from (ax, ay) to the tag plate laid out in L (hook tag / exploded-view tag)."""
    pw, ph, px, py = L["pw"], L["ph"], L["x"], L["y"]
    ex, ey = clamp(ax, px - pw / 2 + 14, px + pw / 2 - 14), clamp(ay, py - ph / 2, py + ph / 2)
    if alpha < 1: ctx.push_group()
    polyline(ctx, [(ax, ay), (ex, ey)], 1, ORANGE, 3)
    dot(ctx, ax, ay, 10, BG, 0.9); dot(ctx, ax, ay, 6.5, ORANGE)
    ctx.save(); ctx.translate(px, py); sc = 1 + 0.12 * clamp(pop); ctx.scale(sc, sc)
    ctx.set_source_rgba(*BG, 0.94); ctx.rectangle(-pw / 2, -ph / 2, pw, ph); ctx.fill()
    ctx.set_source_rgba(*ORANGE, 1); ctx.set_line_width(2.5); ctx.rectangle(-pw / 2, -ph / 2, pw, ph); ctx.stroke()
    text(ctx, L["tag"], 0, round(HOOK_TAG_SIZE * 0.36), HOOK_TAG_SIZE, ORANGE, bold=True, anchor="c")
    ctx.restore()
    if alpha < 1: ctx.pop_group_to_source(); ctx.paint_with_alpha(clamp(alpha))


# ---------------------------------------------------------------- hook lens: a magnifier over small callout parts
LENS = True              # engine-wide switch; per video META["hook_lens"] = False (or True to force it on)
LENS_R = 118             # lens radius px
LENS_MAG = 4.0           # magnification
LENS_AUTO_PX = 2600      # auto: the lens comes on when the callout parts show fewer orange px than this on frame 0
LENS_Y = (None, 1500)    # the lens stays under the hook text (top worked out per video) and above the Reels UI
LENS_X = (70, 1010)


def hook_lens_layout(spec, ctx):
    """Where the hook lens goes, worked out once (cached on the spec), or None.
    The lens sits over the densest cluster of visible callout faces on frame 0 (when those parts are small on screen:
    bolts, gaps, straps), so the claim's parts read at phone size without changing the model's framing. It follows
    that face as the model turns; near an edge it slides inward and keeps a marker + connector on the real spot."""
    if hasattr(spec, "_hook_lens_layout"): return spec._hook_lens_layout
    L = None
    on = spec.META.get("hook_lens", None)
    hl = hook_hot(spec) if (LENS and on is not False) else None
    if hl:
        import numpy as np
        cfg = _model(spec)[1]
        cy, yaw = cfg.get("cy_hook", 1010), cfg["yaw"]
        alpha, rgb = _model_layer(spec, cy, yaw, highlight=hl)
        hot = alpha & (rgb[..., 0] > rgb[..., 2] + 25)
        area = int(hot.sum())
        if area and (on is True or area < LENS_AUTO_PX):
            ys, xs = np.nonzero(hot)
            rr = LENS_R / LENS_MAG                                  # the patch of the model the lens magnifies
            faces = []
            for pi, fi, (x, y) in _hot_faces(spec, _tag_cam(spec, cy, yaw)):
                xi, yi = int(round(x)), int(round(y))
                if not (0 <= xi < W and 0 <= yi < H and hot[yi, xi]): continue
                n = int(((xs - x) ** 2 + (ys - y) ** 2 < rr * rr).sum())
                faces.append((n, -abs(x - 540), pi, fi, x, y))
            if faces:
                n, _, pi, fi, x, y = max(faces)
                size, gap = hook_type(ctx, spec)
                ytop = HOOK_Y0 + (len(spec.META["hook"]) - 1) * gap + HOOK_SUB_GAP + 30
                L = {"pi": pi, "fi": fi, "ytop": ytop, "area": area}
    spec._hook_lens_layout = L
    return L


def _lens_anchor(spec, cy, yaw, z=1.0):
    """(anchor on the model, lens centre) for the current hook camera, or None."""
    L = hook_lens_layout(spec, None) if hasattr(spec, "_hook_lens_layout") else None
    if not L: return None
    from engine import three_d as td
    cam = _tag_cam(spec, cy, yaw, z)
    part = _model(spec)[0][L["pi"]]
    vv = [cam.view(part.v[i]) for i in td.FACES[L["fi"]]]
    ax, ay = cam.proj(tuple(sum(v[j] for v in vv) / 4 for j in range(3)))
    cx = clamp(ax, LENS_X[0] + LENS_R, LENS_X[1] - LENS_R)
    cyl = clamp(ay, L["ytop"] + LENS_R, LENS_Y[1] - LENS_R)
    return (ax, ay), (cx, cyl)


def lens_discs(spec, ctx, cy, yaws, zs=None):
    """Lens circles (cx, cy, r) for the hook tag's placement (the tag keeps clear of the lens)."""
    if not hook_lens_layout(spec, ctx): return []
    zs = zs or [1.0] * len(yaws)
    return [(*_lens_anchor(spec, cy, y, z)[1], LENS_R) for y, z in zip(yaws, zs)]


def draw_hook_lens(ctx, spec, cy, yaw, alpha=1.0, appear=None, hot_mix=1.0, hot_fill=HOT_FILL, pop=0.0, z=1.0):
    """The hook lens: a round magnifier over the claim's small parts (see hook_lens_layout), drawn over the model
    and under the hook tag. pop (0..1) gives the ring a brief pulse with the punchline."""
    L = hook_lens_layout(spec, ctx)
    if not L or alpha <= 0.01: return
    from engine import three_d as td
    model, cfg = _model(spec)
    (ax, ay), (lx, ly) = _lens_anchor(spec, cy, yaw, z)
    M, R = LENS_MAG, LENS_R
    cam = td.Camera(cfg["target"], yaw, cfg.get("pitch", 18), cfg["dist"], cfg["scale"] * z * M,
                    lx - M * (ax - 540), ly - M * (ay - cy))
    ctx.push_group()
    off = math.hypot(lx - ax, ly - ay)
    if off > 6:                                    # the lens had to slide inward: mark the real spot and link it
        r0 = R / M
        ctx.set_source_rgba(*ORANGE, 0.9); ctx.set_line_width(2); ctx.set_dash([6, 5]); ctx.new_path()
        ctx.arc(ax, ay, r0, 0, 2 * math.pi); ctx.stroke(); ctx.set_dash([])
        ux, uy = (lx - ax) / off, (ly - ay) / off
        if off > R + r0:
            polyline(ctx, [(ax + ux * r0, ay + uy * r0), (lx - ux * R, ly - uy * R)], 1, ORANGE, 2, alpha=0.7)
    ctx.new_path(); ctx.arc(lx, ly, R, 0, 2 * math.pi)
    ctx.set_source_rgba(*BG, 0.97); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    td.render(ctx, model, cam, appear=appear, highlight=hook_hot(spec), hot_mix=hot_mix, hot_fill=hot_fill,
              shadow=spec.META.get("shadow", True), clip=(lx - R - 2, ly - R - 2, lx + R + 2, ly + R + 2))
    ctx.restore()
    sc = 1 + 0.06 * clamp(pop)
    ctx.new_path(); ctx.arc(lx, ly, R * sc + 3, 0, 2 * math.pi)
    ctx.set_source_rgba(*BG, 0.9); ctx.set_line_width(7); ctx.stroke()
    ctx.new_path(); ctx.arc(lx, ly, R * sc, 0, 2 * math.pi)
    ctx.set_source_rgba(*ORANGE, 1); ctx.set_line_width(3.5); ctx.stroke()
    a45 = math.radians(40)                          # zoom badge on the ring, lower right
    bx, by = lx + R * sc * math.cos(a45), ly + R * sc * math.sin(a45)
    dot(ctx, bx, by, 21, BG, 1); ctx.new_path(); ctx.arc(bx, by, 21, 0, 2 * math.pi)
    ctx.set_source_rgba(*ORANGE, 1); ctx.set_line_width(2.5); ctx.stroke()
    text(ctx, f"x{M:g}", bx, by + 7, 20, ORANGE, bold=True, anchor="c")
    ctx.pop_group_to_source(); ctx.paint_with_alpha(clamp(alpha))


def lens_rim(spec, cy, yaw, toward, z=1.0):
    """Point on the lens ring facing `toward` (the hook tag's leader starts there when the lens is on), or None."""
    if not getattr(spec, "_hook_lens_layout", None): return None
    (ax, ay), (lx, ly) = _lens_anchor(spec, cy, yaw, z)
    dx, dy = toward[0] - lx, toward[1] - ly
    d = math.hypot(dx, dy) or 1
    return lx + dx / d * (LENS_R + 4), ly + dy / d * (LENS_R + 4)


def section_zoom(spec, tl, t):
    """Scale for the 2D section at time t: a slow push-in over odd steps and pull-back over even ones, so the
    drawing is always gently moving (no jump at the cuts: each step starts where the last one ended).
    Opt out or tune per spec with META["drift"] = 0 / 0.03. Back to 1.0 by the result."""
    amt = spec.META.get("drift", DRIFT)
    if not amt or t < tl.s(1) or t >= tl.res0: return 1.0
    i = 1
    while i < tl.n and t >= tl.step_end(i): i += 1
    u = ease((t - tl.step_start(i)) / max(tl.tim["steps"][i - 1], 0.1))
    z = u if i % 2 else 1 - u
    if i == tl.n and i % 2: z = 1 - u if u > 0.5 else u           # odd step count: come back by the result
    return 1 + amt * z


# ---------------------------------------------------------------- focus camera on the 2D section
FOCUS_MAX = 1.2           # most the camera pushes in on a step's work (labels 28px -> up to ~34px on screen)
FOCUS_MIN = 1.06          # below this the step's work already fills the drawing: keep the plain drift instead
FOCUS_MARGIN = 36         # px kept around the step's work (and its labels) when framing it
FOCUS_ARRIVE = 0.7        # s to glide onto (or off) the step's work: done before most labels start typing
FOCUS_CREEP = 0.02        # extra slow push-in while holding, so the frame never sits still
FOCUS_BACK = 0.8          # s into the result to ease back to the full drawing


def _work_box(spec, tl, i):
    """Box (x0, y0, x1, y1) the camera must keep in view for step i: the step's orange (newest) linework and labels
    near the end of the step, plus every piece of text the section shows during the step (labels of any colour,
    so pushing in never hides one). None if the step has no orange work to frame."""
    import numpy as np
    import cairo as _cairo                      # the real module (tools/check.py swaps this module's `cairo`)
    boxes = []

    def rec_text(ctx, s_, x, y, size, col, alpha=1.0, bold=False, anchor="l", spacing=0.0, chars=None):
        orig(ctx, s_, x, y, size, col, alpha, bold, anchor, spacing, chars)
        shown = s_[:chars] if chars is not None else s_
        if alpha < 0.3 or not shown.strip(): return
        font(ctx, size, bold)
        w = ctx.text_extents(shown).x_advance + spacing * len(shown)
        x0 = x - w / 2 if anchor == "c" else x - w if anchor == "r" else x
        pts = [ctx.user_to_device(px, py) for px in (x0 - 6, x0 + w + 6) for py in (y - 0.8 * size, y + 0.3 * size)]
        boxes.append((min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)))

    g = globals(); orig = g["text"]
    had = "text" in vars(spec); spec_orig = vars(spec).get("text")
    g["text"] = rec_text
    if had: spec.text = rec_text
    try:
        t0, t1 = tl.step_start(i), tl.step_end(i)
        for t in sorted({min(t0 + 1.0, t1 - 0.12), (t0 + t1) / 2, t1 - 0.12}):
            s = _cairo.ImageSurface(_cairo.FORMAT_ARGB32, W, H)
            spec.draw_section(_cairo.Context(s), t, tl)
            s.flush()
            if t == t1 - 0.12:
                a = np.frombuffer(s.get_data(), np.uint8).reshape(H, s.get_stride() // 4, 4)[:, :W]
                b, gg, r, al = (a[..., k].astype(np.int16) for k in range(4))      # premultiplied BGRA
                m = (al > 120) & (r > 0.8 * al) & (gg > 0.35 * al) & (gg < 0.75 * al) & (b < 0.35 * al)
                ys, xs = np.nonzero(m)
                if len(xs) < 40: return None
                boxes.append((float(xs.min()), float(ys.min()), float(xs.max()), float(ys.max())))
    finally:
        g["text"] = orig
        if had: spec.text = spec_orig
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))


def _clamp_focus(fx, fy, z):
    """Keep the view inside the drawing area: never pan so far that the edge of the drawing comes into view."""
    cx, cy = DRIFT_FOCUS
    x0, y0, x1, y1 = DRIFT_CLIP
    fx = clamp(fx, cx - (cx - x0) / z, cx + (x1 - cx) / z)
    fy = clamp(fy, cy - (cy - y0) / z, cy + (y1 - cy) / z)
    return fx, fy, z


def focus_plan(spec, tl):
    """Per-step camera targets [(fx, fy, z, focused)] for steps 1..N (index 0 = the hook: full drawing).

    Auto focus (default): the camera frames the part each step is about. It finds the step's orange linework and
    labels near the end of the step, and pushes in on that box (up to FOCUS_MAX, keeping FOCUS_MARGIN around it).
    Steps whose work spans the whole drawing keep the plain slow drift (in on odd steps, out on even ones).
    META["focus"] = False turns auto focus off (plain drift only); META["focus"] = {step: (x, y, zoom)} overrides
    single steps by hand (zoom 1.0 = no push-in). META["drift"] = 0 turns the camera off entirely."""
    key = (tl.hook, tuple(tl.tim["steps"]))
    cache = getattr(spec, "_focus_cache", None)
    if cache and cache[0] == key: return cache[1]
    amt = spec.META.get("drift", DRIFT)
    cx, cy = DRIFT_FOCUS
    cfg = spec.META.get("focus", True)
    manual = cfg if isinstance(cfg, dict) else {}
    plan = [(cx, cy, 1.0, False)]
    for i in range(1, tl.n + 1):
        drift = (cx, cy, 1 + amt * (i % 2), False)
        if i in manual:
            x, y, z = manual[i]
            plan.append(_clamp_focus(x, y, max(z, 1.0)) + (z > 1.0,)); continue
        box = _work_box(spec, tl, i) if cfg else None
        if box is None:
            plan.append(drift); continue
        bx0, by0, bx1, by1 = box
        vx0, vy0, vx1, vy1 = DRIFT_CLIP
        z = min(FOCUS_MAX, (vx1 - vx0) / (bx1 - bx0 + 2 * FOCUS_MARGIN), (vy1 - vy0) / (by1 - by0 + 2 * FOCUS_MARGIN))
        if z < FOCUS_MIN:
            plan.append(drift); continue
        plan.append(_clamp_focus((bx0 + bx1) / 2, (by0 + by1) / 2, z) + (True,))
    spec._focus_cache = (key, plan)
    return plan


def section_camera(spec, tl, t):
    """(fx, fy, z): the drawing point shown at the centre of the drawing area, and the zoom, at time t.
    Continuous through every cut: each step starts where the last one ended. Back to the full drawing early in the
    result. Specs with META["drift"] = 0 get no camera."""
    cx, cy = DRIFT_FOCUS
    if not spec.META.get("drift", DRIFT) or t < tl.s(1) or t >= tl.res0 + FOCUS_BACK: return cx, cy, 1.0
    plan = focus_plan(spec, tl)
    # a step glides fast and then holds (with a slow creep) if it goes onto or off a focus; plain drift steps
    # ease over the whole step, as before
    fast = lambda i: i >= 1 and (plan[i][3] or plan[i - 1][3])
    end = lambda i: (plan[i][0], plan[i][1], plan[i][2] * (1 + FOCUS_CREEP)) if fast(i) else plan[i][:3]
    # "up next" reveal: if the next step's pulse would be off screen at a step's end, the camera eases back toward
    # the full drawing over the pulse (only as far as it needs), and the next step glides on from there
    rv = _reveal_plan(spec, tl, end)
    ex = lambda i: tuple(end(i)[k] + ((cx, cy, 1.0)[k] - end(i)[k]) * rv[i] for k in range(3)) if rv.get(i) else end(i)
    if t >= tl.res0:
        a, b, u = end(tl.n), (cx, cy, 1.0), ease((t - tl.res0) / FOCUS_BACK)
    else:
        i = 1
        while i < tl.n and t >= tl.step_end(i): i += 1
        a, b = ex(i - 1), plan[i][:3]
        dur = max(tl.tim["steps"][i - 1], 0.1)
        el = t - tl.step_start(i)
        if i == 1:                                 # blueprint print-in: hold the full drawing until it's printed
            hold = min(ghost_intro_hold(spec, tl), 0.3 * dur)
            el, dur = max(0.0, el - hold), max(dur - hold, 0.1)
        if fast(i):
            u = ease(el / min(FOCUS_ARRIVE, 0.4 * dur))
            b = (b[0], b[1], b[2] * (1 + FOCUS_CREEP * clamp(el / dur)))
        else:
            u = ease(el / dur)
        if rv.get(i):
            w = ease((t - (tl.step_end(i) - NEXT_PULSE_LEAD)) / PULSE_REVEAL_IN)
            if w > 0:
                c = tuple(a[k] + (b[k] - a[k]) * u for k in range(3))
                e = ex(i)
                return tuple(c[k] + (e[k] - c[k]) * w for k in range(3))
    return tuple(a[k] + (b[k] - a[k]) * u for k in range(3))


def _reveal_plan(spec, tl, end):
    """{step i: pull-back 0..1 at the end of step i} for the "up next" reveal (see pulse_reveal). Cached."""
    key = (tl.hook, tuple(tl.tim["steps"]))
    cache = getattr(spec, "_reveal_cache", None)
    if cache and cache[0] == key: return cache[1]
    rv = {}
    for i in range(1, tl.n):
        u = pulse_reveal(spec, tl, i + 1, end(i))
        if u > 0: rv[i] = u
    spec._reveal_cache = (key, rv)
    return rv


# ---------------------------------------------------------------- blueprint ghost (the finished drawing, faint)
GHOST = True             # engine-wide switch; per video META["ghost"] = False
GHOST_ALPHA = 0.18       # how strongly the finished section shows (blue) under the live drawing during the steps
GHOST_IN, GHOST_OUT = 0.5, 0.6   # s to fade in at step 1 / out at the start of the result (the drawing is complete)


def ghost_mask(spec, tl):
    """A8 mask of the finished 2D section (its linework only: no labels, text or stamps), or None.

    Rendered once per video from spec.draw_section just before the result, on black, with the brightness of the
    linework as the mask. Painted in blue under the live drawing during the steps, so the frame right after the hook
    is a full blueprint instead of an empty ground line, and each step visibly fills in part of a whole."""
    if not GHOST or spec.META.get("ghost", True) is False: return None
    key = (tl.hook, tuple(tl.tim["steps"]))
    cache = getattr(spec, "_ghost_cache", None)
    if cache and cache[0] == key: return cache[1]
    import numpy as np
    import cairo as _cairo                      # the real module (tools/check.py swaps this module's `cairo`)
    s = _cairo.ImageSurface(_cairo.FORMAT_RGB24, W, H); ctx = _cairo.Context(s)
    ctx.set_source_rgb(0, 0, 0); ctx.paint()
    noop = lambda *a, **k: None
    names = ("text", "label", "leader", "stamp")
    g, sv = globals(), vars(spec)
    saved_g = {n: g[n] for n in names}
    saved_s = {n: sv[n] for n in names if n in sv}
    mask = None
    try:
        for n in names: g[n] = noop
        for n in saved_s: setattr(spec, n, noop)
        spec.draw_section(ctx, tl.res0 - 0.05, tl)
        s.flush()
        a = np.frombuffer(s.get_data(), np.uint8).reshape(H, s.get_stride() // 4, 4)[:, :W, :3]
        lum = a.max(axis=2).astype(np.float32)                   # white, orange and blue linework all count
        m = np.clip((lum - 24) * 1.15, 0, 255).astype(np.uint8)  # dark fills (BG) don't
        stride = _cairo.ImageSurface.format_stride_for_width(_cairo.FORMAT_A8, W)
        buf = np.zeros((H, stride), np.uint8); buf[:, :W] = m
        mask = (_cairo.ImageSurface.create_for_data(memoryview(buf), _cairo.FORMAT_A8, W, H, stride), buf)
    except Exception as e:                      # a spec that can't be drawn this way just gets no ghost
        print(f"ghost: skipped ({e})")
    finally:
        for n, f in saved_g.items(): g[n] = f
        for n, f in saved_s.items(): setattr(spec, n, f)
    spec._ghost_cache = (key, mask)
    return mask


def ghost_alpha(spec, tl, t):
    if t < tl.s(1) - 0.1 or t >= tl.res0 + GHOST_OUT: return 0.0
    return GHOST_ALPHA * clamp((t - tl.s(1) + 0.1) / GHOST_IN) * (1 - ease((t - tl.res0) / GHOST_OUT))


# Blueprint print-in at the first cut: the hook used to cross-fade into a nearly empty frame (a ground line and the
# ghost at 18%), the riskiest second of a Reel. Now a scan line runs down the drawing band as step 1 starts and
# prints the finished blueprint (the ghost) at full strength behind it, holds it a moment so the viewer sees the
# whole thing about to be built, then settles it to the normal ghost as step 1's own linework goes on. The section
# camera holds the full drawing until the scan is done, then glides onto step 1's work as before.
# META["ghost_intro"] = False turns it off for one video (GHOST_INTRO = False engine-wide; also off with the ghost).
GHOST_INTRO = True
GHOST_INTRO_ALPHA = 0.62     # ghost strength behind the scan line (the normal ghost is GHOST_ALPHA = 0.18)
GHOST_INTRO_T0 = -0.15       # s from step 1's start that the scan line sets off (the hook is fading out)
GHOST_INTRO_SCAN = 0.7       # s for the scan line to cross the drawing band
GHOST_INTRO_HOLD = 0.4       # s the full blueprint holds after the scan
GHOST_INTRO_FADE = 0.8       # s to settle to the normal ghost


def ghost_intro_on(spec):
    M = spec.META
    return GHOST and GHOST_INTRO and M.get("ghost", True) is not False and M.get("ghost_intro", True) is not False


def ghost_intro(spec, tl, t):
    """(scan progress k 0..1, extra ghost alpha above the scan line) for the print-in, or (None, 0.0) outside it."""
    if not ghost_intro_on(spec): return None, 0.0
    t0 = tl.s(1) + GHOST_INTRO_T0
    t1 = t0 + GHOST_INTRO_SCAN
    t2 = t1 + GHOST_INTRO_HOLD
    if t < t0 or t >= t2 + GHOST_INTRO_FADE or t >= tl.step_end(1): return None, 0.0
    k = clamp((t - t0) / GHOST_INTRO_SCAN)
    a = GHOST_INTRO_ALPHA - (GHOST_INTRO_ALPHA - GHOST_ALPHA) * ease((t - t2) / GHOST_INTRO_FADE)
    return k, max(0.0, a - ghost_alpha(spec, tl, t))


def ghost_intro_hold(spec, tl):
    """s into step 1 that the section camera holds the full drawing (while the blueprint prints), else 0."""
    return max(0.0, GHOST_INTRO_T0 + GHOST_INTRO_SCAN) if ghost_intro_on(spec) else 0.0


def _ghost(ctx, spec, tl, t):
    a = ghost_alpha(spec, tl, t)
    k, xa = ghost_intro(spec, tl, t)
    if a <= 0 and xa <= 0: return
    m = ghost_mask(spec, tl)
    if not m: return
    if a > 0:
        ctx.set_source_rgba(*BLUE, a); ctx.mask_surface(m[0], 0, 0)
    if xa > 0:                                  # the print-in: the full blueprint above the scan line
        ctx.save()
        mtx = ctx.get_matrix(); ctx.identity_matrix()
        ctx.new_path(); ctx.rectangle(0, 0, W, wipe_y(k)); ctx.clip()
        ctx.set_matrix(mtx)
        ctx.set_source_rgba(*mix(BLUE, WHITE, 0.15), xa); ctx.mask_surface(m[0], 0, 0)
        ctx.restore()


# "Up next" pulse (ghost, phase 2): in the last moments of each step, the ghost of the part the NEXT step builds
# lights up once (brighter blue, a soft glow), so every step ends on a visual "coming up" cue instead of a still
# frame, and the eye is already on the right spot when the next step starts. Found automatically: the next step's
# orange linework near its end (labels, text, stamps, dimensions and detail boxes left out). Drawn under the live
# drawing, so it only shows where nothing is built yet. META["next_pulse"] = False turns it off for one video,
# NEXT_PULSE = False engine-wide.
NEXT_PULSE = True
NEXT_PULSE_LEAD = 1.0      # s before the step ends that the pulse starts (it peaks halfway, gone as the step ends)
NEXT_PULSE_ALPHA = 0.62    # peak alpha of the lit-up ghost (the ghost itself sits at GHOST_ALPHA = 0.18)
NEXT_PULSE_MIN_STEP = 2.6  # s: steps shorter than this get no pulse (it would crowd the step's own labels)
NEXT_PULSE_MIN_PX = 150    # the next step must have at least this many orange px of linework


def next_mask(spec, tl, i):
    """A8 mask of the linework step i draws (its orange parts near the step's end, no labels, text, stamps, dims or
    detail boxes), slightly thickened; None if there's too little. Cached per video and timeline."""
    key = (tl.hook, tuple(tl.tim["steps"]))
    cache = getattr(spec, "_next_cache", None)
    if not cache or cache[0] != key:
        cache = (key, {}); spec._next_cache = cache
    if i in cache[1]: return cache[1][i]
    ghost_mask(spec, tl)                        # render (and cache) the ghost first, with nothing stubbed but labels
    import numpy as np
    import cairo as _cairo                      # the real module (tools/check.py swaps this module's `cairo`)
    noop = lambda *a, **k: None
    stubs = {n: noop for n in ("text", "label", "leader", "stamp", "dim_v", "dim_h")}
    stubs["detail_open"] = lambda *a, **k: 0.0
    g, sv = globals(), vars(spec)
    saved_g = {n: g[n] for n in stubs}
    saved_s = {n: sv[n] for n in stubs if n in sv}
    mask = None
    try:
        for n, f in stubs.items(): g[n] = f
        for n in saved_s: setattr(spec, n, stubs[n])
        s = _cairo.ImageSurface(_cairo.FORMAT_ARGB32, W, H)
        spec.draw_section(_cairo.Context(s), tl.step_end(i) - 0.12, tl)
        s.flush()
        a = np.frombuffer(s.get_data(), np.uint8).reshape(H, s.get_stride() // 4, 4)[:, :W]
        b, gg, r, al = (a[..., k].astype(np.int16) for k in range(4))          # premultiplied BGRA
        m = (al > 120) & (r > 0.8 * al) & (gg > 0.35 * al) & (gg < 0.75 * al) & (b < 0.35 * al)
        m = _pulse_keep_built(spec, tl, m)
        if int(m.sum()) >= NEXT_PULSE_MIN_PX:
            d = m.copy()                                                       # thicken by 2px: reads as a glow
            for dy, dx in ((-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, 1), (-1, 1), (1, -1)):
                d |= np.roll(np.roll(m, dy, 0), dx, 1)
            stride = _cairo.ImageSurface.format_stride_for_width(_cairo.FORMAT_A8, W)
            buf = np.zeros((H, stride), np.uint8); buf[:, :W] = np.where(d, 255, 0).astype(np.uint8)
            mask = (_cairo.ImageSurface.create_for_data(memoryview(buf), _cairo.FORMAT_A8, W, H, stride), buf)
    except Exception as e:                      # a spec that can't be drawn this way just gets no pulse
        print(f"next pulse: skipped step {i} ({e})")
    finally:
        for n, f in saved_g.items(): g[n] = f
        for n, f in saved_s.items(): setattr(spec, n, f)
    cache[1][i] = mask
    return mask


def _pulse_keep_built(spec, tl, m):
    """Keep only the next step's orange pixels that are also in the finished drawing (the ghost, widened 2px), so a
    tool on screen at the end of the step (040's plate compactor) doesn't light up as if it were part of the build.
    If that would drop most of the step (a part that's removed later, e.g. formwork), the step keeps its full mask."""
    if not PULSE_BUILT_ONLY: return m
    import numpy as np
    g = ghost_mask(spec, tl)
    if not g: return m
    gm = g[1][:, :W] > PULSE_GHOST_MIN
    d = gm.copy()
    for dy in range(-PULSE_GHOST_R, PULSE_GHOST_R + 1):
        for dx in range(-PULSE_GHOST_R, PULSE_GHOST_R + 1):
            if dy * dy + dx * dx <= PULSE_GHOST_R ** 2: d |= np.roll(np.roll(gm, dy, 0), dx, 1)
    k = m & d
    # where a tool crosses the finished drawing's lines, a few pixels survive the cut: drop pieces under
    # PULSE_SPECK px (8-connected) that are under half of the piece of linework they were cut from (a short dash
    # of a dashed line is a whole piece, so it stays)
    if int(m.sum()) <= 60000:
        cm, sizes = _components(m)
        ck, ksz = _components(k)
        for j, n_ in enumerate(ksz):
            if n_ >= PULSE_SPECK: continue
            sel = ck == j + 1
            src = cm[sel].max()
            if n_ < 0.5 * sizes[src - 1]: k[sel] = False
    n, nk = int(m.sum()), int(k.sum())
    return k if nk >= NEXT_PULSE_MIN_PX and nk >= PULSE_BUILT_MIN * n else m


def _components(m):
    """8-connected labels of a boolean mask: (int32 label array, 1-based; list of sizes). Plain Python flood fill,
    fine for the few thousand pixels of a step's linework."""
    import numpy as np
    lab = np.zeros(m.shape, np.int32); sizes = []
    ys, xs = np.nonzero(m)
    pix = set(zip(ys.tolist(), xs.tolist()))
    while pix:
        stack = [pix.pop()]; n = len(sizes) + 1; c = 0
        while stack:
            y, x = stack.pop(); lab[y, x] = n; c += 1
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    q = (y + dy, x + dx)
                    if q in pix: pix.remove(q); stack.append(q)
        sizes.append(c)
    return lab, sizes


PULSE_BUILT_ONLY = True    # the pulse shows only linework that's still there in the finished drawing (no tools)
PULSE_BUILT_MIN = 0.4      # ... unless that keeps under this share of the step's orange linework
PULSE_GHOST_R = 2          # px the finished drawing is widened by for that test
PULSE_GHOST_MIN = 40       # ghost mask level (0-255) that counts as drawn in the finished drawing (fills and dots stay under it)
PULSE_SPECK = 60           # px: pieces left smaller than this (where a tool crosses a line) are dropped
PULSE_REVEAL = True        # the camera eases back at the end of a step if the pulse would be off screen
PULSE_REVEAL_VIS = 0.9     # share of the pulse that must be in view at the step's end
PULSE_REVEAL_IN = 0.6      # s (from the pulse's start) to ease back


def _pulse_on(spec, tl, i):
    """True if step i (2..N) gets an "up next" pulse at the end of step i - 1."""
    return (NEXT_PULSE and spec.META.get("next_pulse", True) is not False and 2 <= i <= tl.n
            and tl.tim["steps"][i - 2] >= NEXT_PULSE_MIN_STEP and bool(ghost_mask(spec, tl))
            and bool(next_mask(spec, tl, i)))


def _view_share(m, cam):
    """Share of the mask's pixels (section coordinates) inside the drawing area with the section camera at cam."""
    import numpy as np
    ys, xs = np.nonzero(m[1][:, :W])
    if not len(xs): return 1.0
    fx, fy, z = cam
    cx, cy = DRIFT_FOCUS
    x0, y0, x1, y1 = DRIFT_CLIP
    sx, sy = (xs - fx) * z + cx, (ys - fy) * z + cy
    return float(((sx >= x0) & (sx <= x1) & (sy >= y0) & (sy <= y1)).mean())


def pulse_reveal(spec, tl, i, cam):
    """How far (0..1) the camera eases from cam back to the full drawing at the end of step i - 1 so that at least
    PULSE_REVEAL_VIS of step i's pulse is in view: the smallest pull-back that does it (0 if it's already in view)."""
    if not PULSE_REVEAL or spec.META.get("pulse_reveal", True) is False or not _pulse_on(spec, tl, i): return 0.0
    m = next_mask(spec, tl, i)
    cx, cy = DRIFT_FOCUS
    for k in range(11):
        u = k / 10
        c = tuple(cam[j] + ((cx, cy, 1.0)[j] - cam[j]) * u for j in range(3))
        if _view_share(m, c) >= PULSE_REVEAL_VIS: return u
    return 1.0


def next_pulse_amount(spec, tl, t):
    """(step about to start, 0..1 strength) of the "up next" pulse at time t, or (None, 0)."""
    if not NEXT_PULSE or spec.META.get("next_pulse", True) is False: return None, 0.0
    if ghost_alpha(spec, tl, t) <= 0: return None, 0.0
    for i in range(1, tl.n):
        e = tl.step_end(i)
        if e - NEXT_PULSE_LEAD <= t < e:
            if tl.tim["steps"][i - 1] < NEXT_PULSE_MIN_STEP: return None, 0.0
            k = (t - (e - NEXT_PULSE_LEAD)) / NEXT_PULSE_LEAD
            return i + 1, math.sin(math.pi * k) ** 1.5
    return None, 0.0


def _next_pulse(ctx, spec, tl, t):
    i, k = next_pulse_amount(spec, tl, t)
    if not i or k <= 0.01: return
    m = next_mask(spec, tl, i)
    if not m: return
    ctx.set_source_rgba(*mix(BLUE, WHITE, 0.3), NEXT_PULSE_ALPHA * k); ctx.mask_surface(m[0], 0, 0)


def _section(ctx, spec, tl, t):
    """spec.draw_section with the camera applied (slow drift + auto focus on each step's work), over the faint
    blueprint ghost of the finished drawing (and the "up next" pulse at the end of each step)."""
    fx, fy, z = section_camera(spec, tl, t)
    if z == 1.0 and (fx, fy) == DRIFT_FOCUS:
        _ghost(ctx, spec, tl, t)
        _next_pulse(ctx, spec, tl, t)
        spec.draw_section(ctx, t, tl); return
    cx, cy = DRIFT_FOCUS
    ctx.save()
    x0, y0, x1, y1 = DRIFT_CLIP
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.clip()
    ctx.translate(cx, cy); ctx.scale(z, z); ctx.translate(-fx, -fy)
    _ghost(ctx, spec, tl, t)
    _next_pulse(ctx, spec, tl, t)
    spec.draw_section(ctx, t, tl)
    ctx.restore()


class XrayWindow(tuple):
    """(t0, t1) of one x-ray interlude, carrying its own META["xray"] dict (.cfg) and its index (.i)."""
    def __new__(cls, t0, t1, cfg, i=0):
        w = super().__new__(cls, (t0, t1)); w.cfg, w.i = cfg, i; return w


XRAY_MULTI = True        # META["xray"] may be a list of interludes (False: only the first one is used)


def xray_cfgs(M):
    """The video's x-ray interludes as a list of dicts (META["xray"] may be one dict or a list of them)."""
    xc = M.get("xray")
    if not xc: return []
    xs = [x for x in (xc if isinstance(xc, (list, tuple)) else [xc]) if x]
    return xs if XRAY_MULTI else xs[:1]


def _xray_one(spec, tl, cfg, i):
    k = cfg["after_step"]
    if not 1 <= k <= tl.n: return None
    dur = tl.tim["steps"][k - 1]
    L = min(cfg.get("secs", 2.6), dur - 1.8)
    if L < 1.4: return None
    t1 = tl.step_end(k)
    return XrayWindow(t1 - L, t1, cfg, i)


def xray_windows(spec, tl):
    """Every x-ray interlude's window, in time order (overlapping or same-step ones after the first are dropped)."""
    if not _model(spec): return []
    out = []
    for i, cfg in enumerate(xray_cfgs(spec.META)):
        w = _xray_one(spec, tl, cfg, i)
        if w and all(w[0] >= o[1] or w[1] <= o[0] for o in out): out.append(w)
    return sorted(out)


def xray_window(spec, tl):
    """Mid-video 3D "x-ray" interlude (opt-in via META["xray"]).

    META["xray"] = {"after_step": 4, "upto": 15, "hot": [8, 9, 10]}
      after_step: the interlude fills the last ~2.6s of this step (its drawing is finished by then)
      upto:       model parts with order <= upto are drawn solid (built so far); later ones are faint ghosts
      hot:        part orders drawn with orange edges (what this part of the video is about)
      secs:       optional length (default 2.6); scale: optional 3D size multiplier (default 0.92)
    META["xray"] can also be a list of these dicts: one interlude each (see xray_windows); this returns the first.
    Returns (t0, t1) or None."""
    ws = xray_windows(spec, tl)
    return ws[0] if ws else None


def _xray_amount(spec, tl, t):
    ws = xray_windows(spec, tl)
    for w in ws:
        if w[0] <= t < w[1]:
            return min(ease((t - w[0]) / 0.3), ease((w[1] - t) / 0.3)), w
    return 0.0, (ws[0] if ws else None)


def _xc(spec, xw):
    return getattr(xw, "cfg", None) or xray_cfgs(spec.META)[0]


XRAY_SWEEP_ALT = True    # the 2nd (4th...) interlude orbits the other way, so a repeat shot doesn't look like a rerun


def xray_view(spec, xw, t):
    """(cy, yaw, pitch, scale_mul) of the x-ray interlude's orbiting camera at time t (window xw)."""
    cfg, xc = _model(spec)[1], _xc(spec, xw)
    u = clamp((t - xw[0]) / (xw[1] - xw[0]))
    if XRAY_SWEEP_ALT and getattr(xw, "i", 0) % 2:
        yaw = cfg["yaw"] - 25 + 40 * ease(u)
    else:
        yaw = cfg["yaw"] + 30 - 45 * ease(u)
    return cfg.get("cy_result", 820), yaw, cfg.get("pitch", 18) + 6, xc.get("scale", 0.92)


def _xray_cam(spec, xw, t):
    from engine import three_d as td
    cfg = _model(spec)[1]
    cy, yaw, pitch, sm = xray_view(spec, xw, t)
    return td.Camera(cfg["target"], yaw, pitch, cfg["dist"], cfg["scale"] * sm, 540, cy)


# X-ray tag: the interlude's orange parts get a leader + tag naming them (e.g. "STEEL TRUSSES"), the same plate as the
# hook tag, so the mid-video 3D shot reads with the sound off. META["xray"]["tag"] sets the words; without it the tag
# is the title of the step the interlude follows; "tag": False drops it. XRAY_TAG = False turns it off engine-wide.
XRAY_TAG = True
XRAY_TAG_IN = 0.4        # s after the interlude opens (the scan line has passed) before the tag comes up
XRAY_TAG_Y = (430, 1214)  # the plate stays under the "3D // BUILT SO FAR" label and above the progress ticks


def xray_tag_text(spec, xc=None): return xray_tag_words(spec.META, xc)


def xray_tag_words(M, xc=None):
    """The x-ray tag's words for a META dict ("" for none); xc picks one interlude (default: the first)."""
    if xc is None:
        xs = xray_cfgs(M)
        xc = xs[0] if xs else {}
    tag = xc.get("tag")
    if not XRAY_TAG or tag is False or not xc.get("hot"): return ""
    if not tag:
        k, steps = xc.get("after_step", 0), M.get("steps", [])
        tag = steps[k - 1][0] if 1 <= k <= len(steps) else ""
    return str(tag).strip().upper()


def xray_tag_layout(spec, tl, ctx, w=None):
    """Where the x-ray tag goes, worked out once per timeline: clear of the model (built parts and ghosts) over the
    whole orbit, with the shortest leader to a visible face of the orange parts. None if there's no tag or no room.
    w: the interlude (default: the first)."""
    if w is None: w = xray_window(spec, tl)
    key = (tuple(w), getattr(w, "i", 0)) if w else None
    c = getattr(spec, "_xray_tag_cache", None)
    if c is None or not isinstance(c, dict): c = spec._xray_tag_cache = {}
    if key in c: return c[key]
    L = None
    tag = xray_tag_text(spec, _xc(spec, w)) if w else ""
    if tag:
        import numpy as np
        xc = _xc(spec, w)
        hl = xray_hl(xc)
        parts = model_at(spec, xc["upto"])
        solid = [p for p in parts if not p.base and p.order <= xc["upto"]]
        ts = list(np.linspace(w[0] + XRAY_TAG_IN, w[1] - 0.3, 5))
        tm = ts[len(ts) // 2]
        cam = _xray_cam(spec, w, tm)
        rgb = _model_layer(spec, 0, 0, highlight=hl, parts=solid, cam=cam)[1]
        faces = []
        for pi, fi, (x, y) in _hot_faces(spec, cam, parts=parts, hl=lambda p: hl(p) and p.order <= xc["upto"]):
            xi, yi = int(round(x)), int(round(y))
            if 0 <= xi < W and 0 <= yi < H and rgb[yi, xi, 0] > rgb[yi, xi, 2] + 25:
                faces.append((pi, fi, x, y))
        for keep in ([p for p in parts if not p.base], solid):      # clear of the ghosts too if there's room
            mask = np.zeros((H, W), bool)
            for t in ts:
                mask = mask | _model_layer(spec, 0, 0, parts=keep, cam=_xray_cam(spec, w, t))[0]
            L = _place_tag(ctx, tag, mask, faces, *XRAY_TAG_Y)
            if L: break
    c[key] = L
    return L


XRAY_HOT_FILL = True     # the interlude's orange parts get the hook's orange face tint, not orange edges only


def xray_hot_fill(spec, xc, xw, t):
    """Face tint for the x-ray's orange (`hot`) parts. With edges alone, parts in shadow or turned from the light
    (047's bays under the footing, 048's layer tops) read as dark boxes with thin outlines on a phone. The tint
    comes up with the scan line (over 0.4s), then flashes once (HOT_POP) as the tag lands, so the parts and their
    name pop together. Off per interlude with "fill": False in its xray dict, per video META["xray_fill"] = False,
    engine-wide XRAY_HOT_FILL = False."""
    if not (XRAY_HOT_FILL and spec.META.get("xray_fill", True) and xc.get("fill", True)): return 0.0
    k = clamp((t - xw[0]) / 0.4)
    pop = math.sin(math.pi * clamp((t - xw[0] - XRAY_TAG_IN) / 0.5)) if t > xw[0] + XRAY_TAG_IN else 0.0
    return HOT_FILL * k + HOT_POP * pop


def draw_xray_tag(ctx, spec, tl, t, xw, alpha=1.0):
    """The x-ray tag: fades up (with a small pop) once the interlude is open, its leader tracking the same face
    of the orange parts as the model orbits."""
    k = clamp((t - xw[0] - XRAY_TAG_IN) / 0.3)
    a = alpha * k
    if a <= 0.01: return
    L = xray_tag_layout(spec, tl, ctx, xw)
    if not L: return
    from engine import three_d as td
    cam = _xray_cam(spec, xw, t)
    part = model_at(spec, _xc(spec, xw)["upto"])[L["pi"]]
    vv = [cam.view(part.v[i]) for i in td.FACES[L["fi"]]]
    ax, ay = cam.proj(tuple(sum(v[j] for v in vv) / 4 for j in range(3)))
    _draw_tag(ctx, L, ax, ay, a, pop=math.sin(math.pi * clamp((t - xw[0] - XRAY_TAG_IN) / 0.5)))


def replay_window(spec, tl):
    """Build replay in the result: the 3D model rebuilds from the ground up in build order (a quick timelapse
    recap of every step), then keeps orbiting finished. Opt out per spec with META["replay"] = False.
    Returns (t0, t1) or None."""
    return result_plan(spec, tl)["replay"]


def result_3d_at(spec, tl):
    """Seconds into the result when the 3D shot starts fading in (over 0.7s) over the 2D drawing."""
    return result_plan(spec, tl)["at"]


# ---------------------------------------------------------------- exploded view (end of the result's 3D shot)
EXPLODE = True           # engine-wide switch; per video META["explode"] = False
EXPLODE_LIFT = 0.5       # the last build order lifts this x the model's height, kept within 35-70% of its plan size
EXPLODE_MIN = 0.9        # s: skip the exploded view if the result leaves less time than this after the replay
EXPLODE_TOP = 418        # the exploded model stays under the "3D // START TO FINISH" label ...
EXPLODE_BOTTOM = 1226    # ... and above the progress ticks (the camera pulls back if it would cross either)
REPLAY_SHORT = (0.24, 1.3, 1.8)   # build replay length when the exploded view follows: share of the result, min, max s
RESULT_3D_AT = 0.45      # the result's 3D shot fades in this share of the way into the result ...
EXPLODE_WANT = 2.0       # s: ... unless the exploded view would get less than this. Then the replay shortens (down to
REPLAY_TIGHT = 1.0       # this many s) and the 3D shot starts earlier (but never before RESULT_2D_MIN s, so the 2D
RESULT_2D_MIN = 1.5      # result line is read first) until the exploded view has EXPLODE_WANT s, or as near as fits.
EXPLODE_OUT, EXPLODE_BACK = 0.30, 0.35   # share of the exploded window spent lifting apart / settling (the rest holds)


def result_plan(spec, tl):
    """Timing of the result's 3D shot: {"at": s into the result the 3D fades in, "replay": (t0, t1) or None,
    "explode": (t0, t1) or None}. Short results used to leave the exploded view (and its callback tag) under a
    second (032: 0.97s); this budget gives it EXPLODE_WANT s where the result allows, taking the time from the build
    replay first, then from the 2D part of the result. Long results are laid out exactly as before."""
    key = (tl.res0, tl.end0)
    c = getattr(spec, "_result_plan_cache", None)
    if c and c[0] == key and c[1] is _model(spec): return c[2]
    D = tl.end0 - tl.res0
    at = RESULT_3D_AT * D
    replay = spec.META.get("replay", True) and _model(spec) is not None
    ex = explode_on(spec)
    if replay:
        share, lo, hi = REPLAY_SHORT if ex else (0.3, 1.4, 2.2)   # shorter when the exploded view follows
        R = clamp(share * D, lo, hi)
    else:
        R = 0.0

    def ex_len(at, R):      # replay starts 0.15s after the 3D fades in; the explode 0.15s after the replay; ends 0.05s early
        return D - 0.05 - ((at + 0.15 + R if replay else at + 0.7) + 0.15)
    if ex and ex_len(at, R) < EXPLODE_WANT:
        short = EXPLODE_WANT - ex_len(at, R)
        if replay and R > REPLAY_TIGHT:
            cut = min(short, R - REPLAY_TIGHT); R -= cut; short -= cut
        if short > 0 and at > RESULT_2D_MIN:
            at -= min(short, at - RESULT_2D_MIN)
    rw = (tl.res0 + at + 0.15, tl.res0 + at + 0.15 + R) if replay else None
    ew = None
    if ex:
        t0 = (rw[1] if rw else tl.res0 + at + 0.7) + 0.15
        t1 = tl.end0 - 0.05
        ew = (t0, t1) if t1 - t0 >= EXPLODE_MIN else None
    plan = {"at": at, "replay": rw, "explode": ew}
    spec._result_plan_cache = (key, _model(spec), plan)
    return plan


def explode_on(spec):
    if not (EXPLODE and spec.META.get("explode", True) and _model(spec)): return False
    return len({p.order for p in _model(spec)[0] if not p.base and p.order > 0}) >= 3


def explode_window(spec, tl):
    """(t0, t1) of the exploded view: after the build replay, the finished model's build orders lift apart
    (each order higher than the one before), hold, and settle back before the end card, so every hidden layer
    shows at once. None if off or there's no time for it."""
    return result_plan(spec, tl)["explode"]


def explode_amount(spec, tl, t):
    """0..1: out over the first 30% of the window, hold, back together over the last 35% (was 35% / 45%, which left
    the hold, the only moment the callback tag is fully readable, at 20%)."""
    w = explode_window(spec, tl)
    if not w or not (w[0] <= t < w[1]): return 0.0
    L = w[1] - w[0]
    return min(ease((t - w[0]) / (EXPLODE_OUT * L)), ease((w[1] - t) / (EXPLODE_BACK * L)))


def _explode_lifts(spec):
    """{order: lift in mm} for the exploded view, cached on the spec."""
    c = getattr(spec, "_explode_cache", None)
    if c is not None and c[0] is _model(spec): return c[1]
    parts = _model(spec)[0]
    solid = [p for p in parts if not p.base]
    ys = [v[1] for p in solid for v in p.v]; xs = [v[0] for p in solid for v in p.v]; zs = [v[2] for p in solid for v in p.v]
    h = max(ys) - min(ys)
    plan = max(max(xs) - min(xs), max(zs) - min(zs))
    total = EXPLODE_LIFT * clamp(h, 0.35 * plan, 0.7 * plan)   # flat models still separate; tall ones don't fly off
    orders = sorted({p.order for p in solid if p.order > 0})
    lifts = {o: total * k / max(len(orders) - 1, 1) for k, o in enumerate(orders)}
    spec._explode_cache = (_model(spec), lifts)
    return lifts


def exploded_parts(spec, e):
    """The model with every build order lifted by e x its exploded lift (e = 0..1). Ground and order 0 stay put."""
    from engine import three_d as td
    lifts = _explode_lifts(spec)
    out = []
    for p in _model(spec)[0]:
        dy = 0.0 if p.base else lifts.get(p.order, 0.0) * e
        if not dy: out.append(p); continue
        q = td.Part([(v[0], v[1] + dy, v[2]) for v in p.v], p.order, p.kind, p.base)
        out.append(q)
    return out


def explode_fit(spec, cy, yaw, parts):
    """Scale multiplier (<= 1) that keeps the exploded model between EXPLODE_TOP and EXPLODE_BOTTOM (the camera
    pulls back about its centre). Models that already cross those lines when finished are held to where they were."""
    from engine import three_d as td
    cfg = _model(spec)[1]
    cam = td.Camera(cfg["target"], yaw, cfg.get("pitch", 18), cfg["dist"], cfg["scale"], 540, cy)

    def box(ps):
        pts = [cam.proj(v) for p in ps for v in (cam.view(u) for u in p.v) if v[2] > 1]
        return min(y for _, y in pts), max(y for _, y in pts)
    f0, f1 = box(_model(spec)[0]); e0, e1 = box(parts)
    top, bot = min(EXPLODE_TOP, f0), max(EXPLODE_BOTTOM, f1)
    k = 1.0
    if e0 < top and e0 < cy: k = min(k, (cy - top) / (cy - e0))
    if e1 > bot and e1 > cy: k = min(k, (bot - cy) / (e1 - cy))
    return k


# ---------------------------------------------------------------- exploded-view callback: the hook's claim again
EXPLODE_HOT = True       # engine-wide switch; per video META["explode_hot"] = False
EXPLODE_TAG_Y = (440, 1214)   # the tag plate stays under the "3D // START TO FINISH" label and above the ticks
EXPLODE_TAG_ON = 0.5     # the tag shows while the model is at least this far apart (it's gone before it settles)


def explode_hot_on(spec):
    return bool(EXPLODE_HOT and spec.META.get("explode_hot", True) and explode_on(spec) and hook_hot(spec))


# ---------------------------------------------------------------- result line carried onto the 3D shot
RESULT_LINE = True       # engine-wide switch; per video it's on when META["result_line"] is set
RESULT_LINE_SIZE = 54    # same size as the panel title it replaces; shrinks to fit RESULT_LINE_MAXW
RESULT_LINE_MAXW = 880
RESULT_LINE_POP = 0.08   # the line grows this much and settles back as the model comes apart (the callback beat)
RESULT_LINE_2D = 1.5     # s into the result the line swaps in when the video has no 3D shot


def result_line_size(ctx, line):
    font(ctx, RESULT_LINE_SIZE, True)
    w = ctx.text_extents(line).x_advance
    return RESULT_LINE_SIZE if w <= RESULT_LINE_MAXW else max(36, int(RESULT_LINE_SIZE * RESULT_LINE_MAXW / w))


def result_line_swap(spec, tl, t, kr):
    """(line, k, pop) for the result panel's title slot, or None. On short results the 3D shot starts ~1.5s in, so
    the spec's own 2D result line ("MADE TO FIT.") was fully on screen for under a second before the model covered
    it. With META["result_line"] set, the panel title "THE RESULT" hands over to that line in orange as the 3D shot
    fades in (k follows the 3D fade), and the line pops once when the exploded view lifts apart, so the payoff words
    and the hook callback land together and stay up until the end card."""
    line = spec.META.get("result_line")
    if not (RESULT_LINE and line) or t < tl.res0: return None
    line = line.upper()
    if _model(spec):
        k = kr
    else:
        k = ease((t - tl.res0 - RESULT_LINE_2D) / 0.5)
    pop = 0.0
    ew = explode_window(spec, tl)
    if ew and t >= ew[0]:
        u = (t - ew[0]) / 0.5
        if u < 1: pop = RESULT_LINE_POP * math.sin(math.pi * clamp(u))
    return line, k, pop


def result_cam(spec, tl, t, e=0.0):
    """(cy, yaw, scale_mul, parts) of the result's 3D shot at time t, with the model e (0..1) exploded."""
    cfg = _model(spec)[1]
    u = (t - tl.res0) / max(tl.end0 - tl.res0, 1)
    cy, yaw = cfg.get("cy_result", 820), cfg["yaw"] - 25 + 50 * u
    if e <= 0: return cy, yaw, 1.0, None
    xp = exploded_parts(spec, e)
    return cy, yaw, explode_fit(spec, cy, yaw, xp), xp


def _result_tag_cam(spec, cy, yaw, scale_mul):
    from engine import three_d as td
    cfg = _model(spec)[1]
    return td.Camera(cfg["target"], yaw, cfg.get("pitch", 18), cfg["dist"], cfg["scale"] * scale_mul, 540, cy)


def explode_tag_layout(spec, tl, ctx):
    """Where the hook tag goes in the exploded view, worked out once per timeline: clear of the lifted model's
    silhouette over the whole hold (the camera keeps turning), between the 3D label and the progress ticks, with
    the shortest leader to a visible face of the callout parts. None if there's no tag, no hold or no free spot."""
    key = (tl.res0, tl.end0)
    c = getattr(spec, "_explode_tag_cache", None)
    if c and c[0] == key: return c[1]
    L = None
    tag = spec.META.get("hook_tag", "").strip().upper()
    w = explode_window(spec, tl) if tag and explode_hot_on(spec) else None
    if w:
        import numpy as np
        hl = hook_hot(spec)
        span = w[1] - w[0]
        ts = [t for t in np.linspace(w[0], w[1], 41) if explode_amount(spec, tl, t) >= EXPLODE_TAG_ON]
        if ts:
            mask = np.zeros((H, W), bool)
            for t in ts[::4] + [ts[-1]]:
                cy, yaw, sm, xp = result_cam(spec, tl, t, explode_amount(spec, tl, t))
                mask = mask | _model_layer(spec, cy, yaw, solid_only=True, parts=xp,
                                           cam=_result_tag_cam(spec, cy, yaw, sm))[0]
            tm = ts[len(ts) // 2]
            cy, yaw, sm, xp = result_cam(spec, tl, tm, explode_amount(spec, tl, tm))
            cam = _result_tag_cam(spec, cy, yaw, sm)
            rgb = _model_layer(spec, cy, yaw, highlight=hl, parts=xp, cam=cam)[1]
            faces = []
            for pi, fi, (x, y) in _hot_faces(spec, cam, parts=xp):
                xi, yi = int(round(x)), int(round(y))
                if 0 <= xi < W and 0 <= yi < H and rgb[yi, xi, 0] > rgb[yi, xi, 2] + 25:
                    faces.append((pi, fi, x, y))
            L = _place_tag(ctx, tag, mask, faces, *EXPLODE_TAG_Y)
    spec._explode_tag_cache = (key, L)
    return L


def draw_explode_tag(ctx, spec, tl, t, e, alpha=1.0):
    """The hook tag again, on the lifted callout parts while the model is apart (the payoff points back at the
    claim). Fades in once the layers are mostly apart and out before they settle."""
    a = alpha * clamp((e - EXPLODE_TAG_ON) / (1 - EXPLODE_TAG_ON) * 1.6)
    if a <= 0.01: return
    L = explode_tag_layout(spec, tl, ctx)
    if not L: return
    from engine import three_d as td
    cy, yaw, sm, xp = result_cam(spec, tl, t, e)
    cam = _result_tag_cam(spec, cy, yaw, sm)
    part = xp[L["pi"]]
    vv = [cam.view(part.v[i]) for i in td.FACES[L["fi"]]]
    ax, ay = cam.proj(tuple(sum(v[j] for v in vv) / 4 for j in range(3)))
    _draw_tag(ctx, L, ax, ay, a)


def replay_slots(spec):
    """Build-order slots in the result's replay: the finished model's last order, or a removed() part's `until` if
    that's later (055's props come out at order 8, after the last part went in at 7), so the lift-out gets a slot of
    its own instead of being squeezed into the replay's last 0.4s. Unchanged for every model without such a part."""
    n = max(p.order for p in _model(spec)[0]) or 1
    if has_removed(spec):
        n = max([n] + [p.until for p in _model_full(spec) if getattr(p, "until", None) is not None])
    return n


def removed_lifts(spec, tl):
    """Times the replay starts lifting removed() parts out: {until: t}. Empty without removed parts or a replay."""
    w = replay_window(spec, tl)
    if not w or not has_removed(spec): return {}
    step = (w[1] - w[0]) / replay_slots(spec)
    return {u: w[0] + (u - 1) * step for u in sorted({p.until for p in _model_full(spec)
                                                      if getattr(p, "until", None) is not None})}


# Removed parts glow orange in the build replay: the tint comes up just before a removed() part starts lifting out
# and stays on as it rises and fades, so the "what came out" beat reads in a ~1s replay (053's old back wall was white
# edges among white edges). META["removed_hot"] = False per video, REMOVED_HOT = False engine-wide.
REMOVED_HOT = True
REMOVED_HOT_LEAD = 0.3   # s before the lift starts that the tint begins (over REMOVED_HOT_IN)
REMOVED_HOT_IN = 0.2


def removed_hot(spec, tl, t):
    """(highlight, hot_mix) for the replay: the removed parts whose lift-out is near, tinted in; (None, 1.0) else."""
    if not REMOVED_HOT or spec.META.get("removed_hot", True) is False: return None, 1.0
    lifts = removed_lifts(spec, tl)
    live = [u for u, tu in lifts.items() if t >= tu - REMOVED_HOT_LEAD]
    if not live: return None, 1.0
    k = clamp((t - (lifts[max(live)] - REMOVED_HOT_LEAD)) / REMOVED_HOT_IN)
    if len(live) > 1: k = 1.0                   # an earlier lift is already lit: keep it lit
    live = set(live)
    return (lambda p: not p.base and getattr(p, "until", None) in live), k


def replay_appear(spec, tl, t):
    """appear(part) for the build replay (None once it's finished, or if the video opts out)."""
    w = replay_window(spec, tl)
    if not w or t >= w[1] + 0.4: return None
    n = replay_slots(spec)
    step = (w[1] - w[0]) / n                    # each build order lands one after another

    def appear(part):
        a = 1.0 if part.base or part.order == 0 else clamp((t - w[0] - (part.order - 1) * step) / 0.4)
        u = getattr(part, "until", None)
        if u is not None:                       # a removed() part lifts out (rises and fades) as order `until` lands
            a = min(a, 1 - clamp((t - w[0] - (u - 1) * step) / 0.4))
        return a
    return appear


def replay_parts(spec, tl, t):
    """Parts for the result's 3D shot: every part during the build replay (removed() ones lift out in it), the
    finished model once it's done."""
    if has_removed(spec) and replay_appear(spec, tl, t) is not None: return _model_full(spec)
    return None


# ---------------------------------------------------------------- scan-line wipe (2D drawing <-> 3D model)
WIPE = True              # engine-wide switch; per video META["wipe"] = False keeps the old cross-fade
WIPE_Y = (395, 1234)     # the scan line runs down the drawing band (under the section label, to the progress ticks)
WIPE_X = (54, 1026)
WIPE_GLOW = 54           # px of soft blue light trailing the line on the 3D side


def wipe_on(spec):
    return WIPE and spec.META.get("wipe", True) is not False and _model(spec) is not None


def wipe_y(k):
    """Scan line height for handover amount k (0 = all drawing, 1 = all 3D): the 3D shows above it."""
    return WIPE_Y[0] + (WIPE_Y[1] - WIPE_Y[0]) * clamp(k)


def draw_wipe_line(ctx, ys, k):
    """The scan line: a bright blue line with a white core and a soft glow trailing it on the 3D side, plus a small
    orange marker at each end (like a scanner head). Strongest mid-wipe, gone at either end of it."""
    a = math.sin(math.pi * clamp(k)) ** 0.6
    if a <= 0.01: return
    x0, x1 = WIPE_X
    g = cairo.LinearGradient(0, ys - WIPE_GLOW, 0, ys)
    g.add_color_stop_rgba(0, *BLUE, 0.0); g.add_color_stop_rgba(1, *BLUE, 0.30 * a)
    ctx.set_source(g); ctx.new_path(); ctx.rectangle(x0, ys - WIPE_GLOW, x1 - x0, WIPE_GLOW); ctx.fill()
    polyline(ctx, [(x0, ys), (x1, ys)], 1, BLUE, 5, alpha=0.9 * a)
    polyline(ctx, [(x0, ys), (x1, ys)], 1, WHITE, 1.5, alpha=a)
    for x, d in ((x0, 1), (x1, -1)):
        ctx.set_source_rgba(*ORANGE, a); ctx.new_path()
        ctx.move_to(x, ys - 11); ctx.line_to(x + 14 * d, ys); ctx.line_to(x, ys + 11); ctx.close_path(); ctx.fill()


END_TEXT_Y = 560                     # end card with the 3D model: text sits where the hook text was


def end_model_on(spec):
    """End card keeps the finished 3D model on screen (opt out with META["end_model"] = False). Old specs with a
    witty sign-off keep the original text-only end card, since their sign-off lines need the middle of the frame."""
    return bool(_model(spec)) and spec.META.get("end_model", not spec.META.get("signoff"))


def end_motion(spec, tl, t):
    """End card camera: the finished model glides from the result shot down to the hook's position and turns back
    to the hook's starting angle, so the Reel's loop back to frame 0 (the same model, half built, same place and
    angle) is nearly seamless. Returns (cy, yaw)."""
    cfg = _model(spec)[1]
    cr, ch = cfg.get("cy_result", 820), cfg.get("cy_hook", 1010)
    u = ease((t - tl.end0) / 0.6)
    w = ease(clamp((t - tl.end0) / max(tl.duration - tl.end0 - 0.15, 0.5)))
    return cr + (ch - cr) * u, cfg["yaw"] + 25 * (1 - w)    # the result orbit ends at yaw + 25


def draw_frame(spec, tl, t):
    M = spec.META
    m3 = _model(spec)
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(s)
    ctx.set_source_surface(background()); ctx.paint()

    # header
    # Instant hook: frame 0 is already a full, readable frame (Reels autoplay starts on it), so the
    # header is on screen from t=0 and only the rule + subtitle animate in.
    series = M.get("series", SERIES)
    text(ctx, series, 90, 150, 30, BLUE, bold=True, spacing=6)
    text(ctx, M["title"], 88, 235, 76 if len(M["title"]) <= 19 else 60, WHITE, bold=True)
    text(ctx, M["subtitle"], 90, 285, 26, WHITE, alpha=0.75 * clamp((t + 0.2) / 0.5))
    polyline(ctx, [(90, 320), (990, 320)], prog(t, 0.0, 0.8), WHITE, 2, 0.6)

    # hook
    if t < tl.hook + 0.4:
        a = 1 - clamp((t - tl.hook + 0.2) / 0.5)
        gk, _ = ghost_intro(spec, tl, t)
        ctx.save()
        if gk is not None and ghost_mask(spec, tl):   # blueprint print-in: the hook only shows below the scan line
            ctx.new_path(); ctx.rectangle(0, wipe_y(gk), W, H); ctx.clip()
        size, gap = hook_type(ctx, spec)
        y0 = HOOK_Y0 if m3 else 760
        last = len(M["hook"]) - 1
        full = hook_full(spec)
        for i, line in enumerate(M["hook"]):
            # full claim (HOOK_FULL): every line on screen at t=0, the punchline bumps on the thump.
            # old reveal: first line fully on screen at t=0; the rest land fast, the punchline last with a pop
            k = 1.0 if (i == 0 or full) else clamp((t - 0.15 - (i - 1) * 0.3 - (0.15 if i == last else 0)) / 0.2)
            col = ORANGE if i == last else WHITE
            if i == last and 0 < k:
                font(ctx, size, True)                          # long punchlines pop less, so they stay on screen
                amp = clamp(HOOK_POPW / max(ctx.text_extents(line).x_advance, 1) - 1, 0.04, 0.18)
                if full:
                    bump = hook_bump(spec, t)
                    pop = 1 + amp * bump
                    col = mix(ORANGE, WHITE, 0.45 * bump)      # a bright flash at the peak, orange either side
                else:
                    pop = 1 + amp * (1 - ease(clamp((t - 0.6 - (last - 1) * 0.3) / 0.25)))
                mid = round(size * 0.34)                       # scale the pop about the line's middle
                ctx.save(); ctx.translate(W / 2, y0 + i * gap - mid); ctx.scale(pop, pop)
                text(ctx, line, 0, mid, size, col, alpha=a * k, bold=True, anchor="c"); ctx.restore()
            else:
                text(ctx, line, W / 2, y0 + i * gap + (1 - ease(k)) * 24, size, col, alpha=a * k, bold=True, anchor="c")
        k = clamp((t - 1.0) / 0.3)
        text(ctx, M["hook_sub"], W / 2, y0 + last * gap + HOOK_SUB_GAP, 32, BLUE, alpha=a * k, bold=True, anchor="c",
             spacing=2)
        if m3:
            parts, cfg = m3
            n = max(p.order for p in parts) + 1
            span = max(tl.hook - 1.0, 1.5)
            # Part-built first frame: frame 0 already shows the first `hook_start` of the build (default half),
            # so the autoplay frame is a recognisable structure, not an empty slab. The rest drops in over the hook.
            # hook_start >= 1: frame 0 shows the finished model (for claims about the last thing built, e.g. 032's
            # tiles, which would otherwise still be dropping in on frame 0); it only turns during the hook.
            f0 = clamp(M.get("hook_start", 0.5), 0.0, 0.95)
            tb = f0 * span + (1 - f0) * t + 0.1
            appear = None if M.get("hook_start", 0.5) >= 1 else \
                (lambda part: 1.0 if part.order == 0 else clamp((tb - span * part.order / n) / 0.45))
            yaw = cfg["yaw"] + 14 * (t / max(tl.hook, 1))
            hl = hook_hot(spec)
            hook_push_max(spec, ctx)                   # how far the push-in can go (worked out once) ...
            if hl: hook_tag_layout(spec, ctx)          # ... and it gives way to the tag if there's no room for both
            z = hook_zoom(spec, tl, t)                 # slow push-in over the hook (HOOK_PUSH)
            _draw3d(ctx, spec, cfg.get("cy_hook", 1010), yaw, alpha=a, appear=appear, highlight=hl,
                    hot_fill=hook_pop(spec, t) if hl else 0.0, scale_mul=z)
            if hl:                                     # a magnifier over small callout parts (bolts, gaps)
                draw_hook_lens(ctx, spec, cfg.get("cy_hook", 1010), yaw, alpha=a, appear=appear,
                               hot_fill=hook_pop(spec, t), pop=(hook_pop(spec, t) - HOT_FILL) / HOT_POP, z=z)
            if hl:                                     # the claim's tag on the model (META["hook_tag"])
                draw_hook_tag(ctx, spec, cfg.get("cy_hook", 1010), yaw, alpha=a, appear=appear,
                              pop=(hook_pop(spec, t) - HOT_FILL) / HOT_POP, z=z)
        ctx.restore()

    # section label + the video's own drawing
    kx, xw = _xray_amount(spec, tl, t)
    kr = 0.0                                   # the 3D result shot (fades in ~45% into the result)
    if m3 and t >= tl.res0:
        kr = ease((t - tl.res0 - result_3d_at(spec, tl)) / 0.7)
    text(ctx, M.get("section_label", "SECTION A-A  (NTS)"), 90, 385, 24, WHITE,
         alpha=0.7 * clamp((t - tl.s(1)) / 0.4) * clamp(1 - 2 * max(kx, kr)), bold=True, spacing=2)
    k3 = max(kr, kx)
    wipe = wipe_on(spec) and 0 < k3 < 1           # 2D <-> 3D handover: a scan line wipes one into the other
    ys = wipe_y(k3) if wipe else None
    if k3 < 1:
        if wipe:                                   # the drawing stays at full strength below the scan line
            ctx.save(); ctx.new_path(); ctx.rectangle(0, ys, W, H - ys); ctx.clip()
            _section(ctx, spec, tl, t); ctx.restore()
        elif k3 > 0:
            ctx.push_group(); _section(ctx, spec, tl, t); ctx.pop_group_to_source(); ctx.paint_with_alpha(1 - k3)
        else:
            _section(ctx, spec, tl, t)
    if wipe:                                       # ... and the 3D model at full strength above it
        ctx.save(); ctx.new_path(); ctx.rectangle(0, 0, W, ys); ctx.clip()
        kx_a, k3_a = (1.0 if kx > 0 else 0.0), 1.0
    else:
        kx_a, k3_a = kx, k3
    if kx > 0:
        # x-ray interlude: the 3D model so far, current work in orange, the rest as faint ghosts, orbiting
        cfg, xc = m3[1], _xc(spec, xw)
        xcy, xyaw, xpitch, xsm = xray_view(spec, xw, t)
        _draw3d(ctx, spec, xcy, xyaw, alpha=kx_a, pitch=xpitch, scale_mul=xsm, highlight=xray_hl(xc),
                ghost=lambda p: not p.base and p.order > xc["upto"], hot_fill=xray_hot_fill(spec, xc, xw, t),
                parts=model_at(spec, xc["upto"]))
        draw_xray_tag(ctx, spec, tl, t, xw, alpha=kx_a)       # names the orange parts (sound-off)
        text(ctx, "3D  //  BUILT SO FAR", 90, 385, 24, BLUE, alpha=0.9 * clamp(2 * kx - 1), bold=True, spacing=2)
    elif k3 > 0 and not (t >= tl.end0 and end_model_on(spec)):   # the end card carries the model on from here
        ke = explode_amount(spec, tl, t)               # exploded view after the replay (every layer at once)
        cy3, yaw3, sm, xp = result_cam(spec, tl, t, ke)
        if ke > 0:
            # callback: the hook's callout parts glow orange again while the model is apart, with the hook tag
            hl = hook_hot(spec) if explode_hot_on(spec) else None
            _draw3d(ctx, spec, cy3, yaw3, alpha=k3_a, appear=replay_appear(spec, tl, t), parts=xp, scale_mul=sm,
                    highlight=hl, hot_mix=ke if hl else 1.0, hot_fill=HOT_FILL if hl else 0.0)
            if hl: draw_explode_tag(ctx, spec, tl, t, ke, alpha=k3_a)
        else:
            rp = replay_parts(spec, tl, t)
            hl, hm = removed_hot(spec, tl, t) if rp is not None else (None, 1.0)
            _draw3d(ctx, spec, cy3, yaw3, alpha=k3_a, appear=replay_appear(spec, tl, t), parts=rp,
                    highlight=hl, hot_mix=hm, hot_fill=HOT_FILL if hl else 0.0)
        text(ctx, "3D  //  START TO FINISH", 90, 385, 24, BLUE, alpha=0.9 * clamp(2 * kr - 1), bold=True, spacing=2)
    if wipe:
        ctx.restore()
        draw_wipe_line(ctx, ys, k3)
    gk, _ = ghost_intro(spec, tl, t)
    if gk is not None and 0 < gk < 1 and ghost_mask(spec, tl):
        draw_wipe_line(ctx, wipe_y(gk), gk)      # the blueprint print-in's scan line

    # step panel
    def panel(num_txt, title, body, t0, t1, last=False, swap=None):
        if not (t0 <= t < t1 + 0.01): return
        a = clamp((t - t0) / 0.25) * (1 if last else 1 - clamp((t - t1 + 0.2) / 0.2))
        if num_txt: text(ctx, num_txt, 90, PANEL_Y, 28, YEL, alpha=a, bold=True, spacing=4)
        if swap and swap[1] > 0:                       # result line takes over the title slot (see result_line_swap)
            line, k, pop = swap
            k_out, k_in = clamp(2 * k), clamp(2 * k - 1)  # hand over (old title out, then the line in): no overlap
            if k_out < 1:
                text(ctx, title, 88, PANEL_Y + 64 - ease(k_out) * 16, 54, WHITE, alpha=a * (1 - k_out), bold=True)
            if k_in > 0:
                size = result_line_size(ctx, line)
                mid = round(size * 0.34)
                ctx.save(); ctx.translate(88, PANEL_Y + 64 - mid + (1 - ease(k_in)) * 16); ctx.scale(1 + pop, 1 + pop)
                text(ctx, line, 0, mid, size, ORANGE, alpha=a * k_in, bold=True); ctx.restore()
        else:
            text(ctx, title, 88, PANEL_Y + 64, 54, WHITE, alpha=a, bold=True)
        for i, ln in enumerate(wrap(ctx, body, BODY_SIZE, 890)):
            k = clamp((t - t0 - 0.2 - i * 0.15) / 0.3)
            text(ctx, ln, 90, PANEL_Y + 116 + i * BODY_GAP, BODY_SIZE, WHITE, alpha=a * k * 0.92)

    for i, (ttl, body) in enumerate(M["steps"], 1):
        panel(f"STEP {i:02d} / {tl.n:02d}", ttl, body, tl.step_start(i), tl.step_end(i))
    panel("", M.get("result_title", "THE RESULT"), M["result"], tl.res0, tl.end0, last=True,
          swap=result_line_swap(spec, tl, t, kr))
    if t >= tl.res0:
        text(ctx, M.get("footnote", "Typical only. Engineer's design governs."), 90, 1580, 24, WHITE,
             alpha=0.6 * clamp((t - tl.res0 - 1.2) / 0.5))

    # progress ticks
    if t >= tl.s(1) - 0.2:
        seg = 900 / tl.n
        for i in range(tl.n):
            x = 90 + i * seg
            done = clamp((t - tl.step_start(i + 1)) / tl.tim["steps"][i])
            ctx.set_source_rgba(*WHITE, 0.25); ctx.rectangle(x, 1240, seg - 12, 6); ctx.fill()
            ctx.set_source_rgba(*YEL, 0.95); ctx.rectangle(x, 1240, (seg - 12) * done, 6); ctx.fill()

    # title block (decorative, sits under Reels caption area)
    tb = 1640
    ctx.set_source_rgba(*WHITE, 0.5); ctx.set_line_width(2)
    ctx.rectangle(90, tb, 900, 110); ctx.stroke()
    for x in (520, 700, 850):
        ctx.move_to(x, tb); ctx.line_to(x, tb + 110); ctx.stroke()
    for (x, lab, val) in ((100, SERIES, M.get("drawing", M["title"])[:22]), (530, "SCALE", "NTS"),
                          (710, "DWG", M.get("dwg", "001")), (860, "REV", "A")):
        text(ctx, lab, x, tb + 32, 18, BLUE, alpha=0.8, bold=True, spacing=2)
        text(ctx, val, x, tb + 78, 28, WHITE, alpha=0.8, bold=True)

    # end card: follow (+ the finished 3D model, turning back to the hook's framing for the loop)
    if t >= tl.end0 and end_model_on(spec):
        k = clamp((t - tl.end0) / 0.4)
        ctx.set_source_rgba(*BG, 0.92 * k); ctx.paint()
        cy, yaw = end_motion(spec, tl, t)
        hl = hook_hot(spec)                              # the hook's callout fades back in for the loop to frame 0
        hm = clamp((t - tl.end0 - 0.6) / max(tl.duration - tl.end0 - 0.9, 0.5)) if hl else 0.0
        if hl: hook_tag_layout(spec, ctx)
        hook_push_max(spec, ctx)
        z0 = hook_zoom_range(spec)[0]                    # ... and frame 0's scale (the hook push-in starts wider)
        ze = 1 + (z0 - 1) * ease(clamp((t - tl.end0) / max(tl.duration - tl.end0 - 0.15, 0.5)))
        _draw3d(ctx, spec, cy, yaw, highlight=hl, hot_mix=hm, hot_fill=HOT_FILL if hl else 0.0,
                scale_mul=ze)                            # same model, spot, angle
        if hl:                                           # the hook lens + tag fade back in for the loop to frame 0
            draw_hook_lens(ctx, spec, cy, yaw, alpha=clamp((t - tl.duration + 1.4) / 0.6), hot_mix=hm, z=ze)
            draw_hook_tag(ctx, spec, cy, yaw, alpha=clamp((t - tl.duration + 1.4) / 0.6), z=ze)
        kt = clamp((t - tl.end0 - 0.2) / 0.4)
        text(ctx, "FOLLOW FOR MORE", W / 2, END_TEXT_Y + (1 - ease(kt)) * 24, 64, WHITE, alpha=kt, bold=True, anchor="c")
        k2 = clamp((t - tl.end0 - 0.6) / 0.4)
        polyline(ctx, [(W / 2 - 300, END_TEXT_Y + 50), (W / 2 + 300, END_TEXT_Y + 50)], k2, ORANGE, 3)
        k3 = clamp((t - tl.end0 - 0.9) / 0.4)
        text(ctx, HANDLE, W / 2, END_TEXT_Y + 115, 30, BLUE, alpha=k3, bold=True, anchor="c", spacing=3)
    elif t >= tl.end0:                                   # text-only end card (no model, or an old sign-off spec)
        k = clamp((t - tl.end0) / 0.4)
        ctx.set_source_rgba(*BG, 0.92 * k); ctx.paint()
        text(ctx, "FOLLOW FOR MORE", W / 2, 840, 64, WHITE, alpha=k, bold=True, anchor="c")
        k2 = clamp((t - tl.end0 - 0.5) / 0.4)
        polyline(ctx, [(W / 2 - 300, 900), (W / 2 + 300, 900)], k2, ORANGE, 3)
        signoff = M.get("signoff", "").upper()          # optional; new videos end on "Follow for more" only
        for i, ln in enumerate(wrap(ctx, signoff, 38, 860, bold=True)):
            text(ctx, ln, W / 2, 965 + i * 52, 38, ORANGE, alpha=k2, bold=True, anchor="c")
        k3 = clamp((t - tl.end0 - 1.0) / 0.4)
        text(ctx, HANDLE, W / 2, 1130, 30, BLUE, alpha=k3, bold=True, anchor="c", spacing=3)
    return s


# ---------------------------------------------------------------- cover / thumbnail
COVER_BAND_X = (70, 1010)         # the cover's model fills this band: left/right ...
COVER_GAP = (54, 1388)             # ... from this far under the headline's last baseline down to just above the strip
COVER_FIT_MAX = 1.45               # never enlarge more than this over the spec's own cover_scale


def _model_box(spec, cy, yaw, scale_mul):
    """Screen box (x0, y0, x1, y1) of the whole finished model (ground included) for the given camera."""
    from engine import three_d as td
    parts, cfg = _model(spec)
    cam = td.Camera(cfg["target"], yaw, cfg.get("pitch", 18), cfg["dist"], cfg["scale"] * scale_mul, 540, cy)
    pts = []
    for p in parts:
        vv = [cam.view(v) for v in p.v]
        if min(v[2] for v in vv) <= 1: continue
        pts += [cam.proj(v) for v in vv]
    if not pts: return None
    return min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)


def cover_fit(spec, cy, yaw, scale_mul, head_base):
    """(cy, scale_mul) that make the cover's 3D model fill the free band between the headline and the title strip.
    Hand-set cover_scale values left many models small at profile-grid size (a tile is ~1/8 of the cover's width on a
    phone), with empty space above and below. The model is scaled about the camera's centre column (x = 540), so the
    fit respects its own left/right extents, and is centred vertically in the band. Never shrinks a model that fits,
    never enlarges past COVER_FIT_MAX x the spec's cover_scale. Opt out per spec with META["cover_fit"] = False."""
    b = _model_box(spec, cy, yaw, scale_mul)
    if not b: return cy, scale_mul
    x0, y0, x1, y1 = b
    top, bot = head_base + COVER_GAP[0], COVER_GAP[1]
    lim = [COVER_FIT_MAX, (bot - top) / max(y1 - y0, 1)]
    if x0 < 540: lim.append((540 - COVER_BAND_X[0]) / (540 - x0))
    if x1 > 540: lim.append((COVER_BAND_X[1] - 540) / (x1 - 540))
    k = min(lim)
    if k < 1 and y0 >= top and y1 <= bot and x0 >= COVER_BAND_X[0] and x1 <= COVER_BAND_X[1]: k = 1.0
    # screen y about the camera centre scales by k: y' = cy' + (y - cy) * k; centre the box in the band
    ncy = (top + bot) / 2 - ((y0 + y1) / 2 - cy) * k
    return ncy, scale_mul * k


def draw_cover(spec, tl):
    """Reel cover: big headline + finished drawing + title strip.
    Key content sits inside the centre 1080x1440 so the 3:4 profile-grid crop keeps it."""
    M = spec.META
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(s)
    ctx.set_source_surface(background()); ctx.paint()
    text(ctx, M.get("series", SERIES), W / 2, 300, 30, BLUE, bold=True, anchor="c", spacing=6)
    lines = M.get("cover", M["hook"][:2])
    size = 92 if max(len(l) for l in lines) <= 16 else 74
    for i, line in enumerate(lines):
        text(ctx, line, W / 2, 400 + i * (size + 18), size, ORANGE if i == len(lines) - 1 else WHITE, bold=True, anchor="c")
    # finished drawing (3D hero shot if the video has a model), in the middle band
    if _model(spec):
        cfg = _model(spec)[1]
        hl = hook_hot(spec)
        cy = cfg.get("cy_cover", 1000) + (len(lines) - 2) * 40
        sm = cfg.get("cover_scale", 1.0)
        if M.get("cover_fit", True):
            cy, sm = cover_fit(spec, cy, cfg["yaw"] - 8, sm, 400 + (len(lines) - 1) * (size + 18))
        _draw3d(ctx, spec, cy, cfg["yaw"] - 8, scale_mul=sm, highlight=hl, hot_fill=HOT_FILL if hl else 0.0)
    else:
        ctx.save(); ctx.translate(81, 330 + (len(lines) - 2) * 60); ctx.scale(0.85, 0.85)
        spec.draw_section(ctx, tl.end0 - 0.05, tl)
        ctx.restore()
    # title strip
    y = 1420
    tag = cover_tag(spec)
    if tag:
        draw_cover_strip(ctx, M["title"], tag, y)
        text(ctx, HANDLE, W / 2, y + COVER_STRIP_H + 52, 26, BLUE, bold=True, anchor="c", spacing=3)
        return s
    ctx.set_source_rgba(*ORANGE, 1); ctx.rectangle(90, y, 900, 120); ctx.fill()
    text(ctx, M["title"], W / 2, y + 62, 56 if len(M["title"]) <= 22 else 46, BG, bold=True, anchor="c")
    text(ctx, "HOW IT'S BUILT  //  STEP BY STEP", W / 2, y + 100, 24, BG, bold=True, anchor="c", spacing=2)
    text(ctx, HANDLE, W / 2, y + 175, 26, BLUE, bold=True, anchor="c", spacing=3)
    return s


# ---------------------------------------------------------------- cover category tag
# The strip's old second line ("HOW IT'S BUILT // STEP BY STEP", 24px) shrank to ~8px on the profile grid and said the
# same thing on every cover. It's now the video's category on a dark chip (40px, orange on near-black), so the grid
# reads as a series mix (STRUCTURAL / RENO / CIVIL ...) and the word stays legible at tile size.
COVER_TAG = True         # engine-wide switch; per video META["cover_tag"] = False keeps the old line, or a string overrides
COVER_STRIP_H = 156      # strip height with the tag (was 120); it still ends above the 3:4 grid crop (y 1680)
COVER_TAG_SIZE = 40


def cover_tag(spec):
    """The word on the cover chip (the category, upper case), or None for the old strip."""
    M = spec.META
    v = M.get("cover_tag", None)
    if v is False or (v is None and not COVER_TAG): return None
    if isinstance(v, str) and v.strip(): return v.strip().upper()
    return str(M.get("category", "")).strip().upper() or None


def draw_cover_strip(ctx, title, tag, y):
    ctx.set_source_rgba(*ORANGE, 1); ctx.rectangle(90, y, 900, COVER_STRIP_H); ctx.fill()
    text(ctx, title, W / 2, y + 62, 56 if len(title) <= 22 else 46, BG, bold=True, anchor="c")
    font(ctx, COVER_TAG_SIZE, True)
    sp = 6
    tw = ctx.text_extents(tag).x_advance + sp * (len(tag) - 1)
    cw, ch = tw + 44, 58
    x0, y0 = W / 2 - cw / 2, y + 84
    ctx.set_source_rgba(*BG, 1); ctx.new_path(); ctx.rectangle(x0, y0, cw, ch); ctx.fill()
    text(ctx, tag, W / 2, y0 + ch / 2 + round(COVER_TAG_SIZE * 0.36), COVER_TAG_SIZE, ORANGE, bold=True,
         anchor="c", spacing=sp)
