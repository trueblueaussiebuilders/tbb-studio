"""Music bed + sound effects, synthesised in numpy (no samples, no licensing risk).

mix(voice_track, tim, spec) returns the final narration track with:
  * a soft music bed: warm additive pad chords, a plucked arpeggio, and from step 1 a soft kick on every beat.
    Each category has its own tempo, chord loop and arpeggio (STYLES; all in C major so the effects fit any of them). It's ducked under the voice (about -20 dB when speaking) and fades out over the end card.
  * light sound effects on what the viewer sees change: a thump when the hook punchline pops in, a soft
    whoosh at each new step, a shimmer when the 3D x-ray interlude opens (and a tick as its tag pops up), a soft
    rising "tock" as each build order lands in the result's 3D replay, a two-note chime on the end card.

Opt out per video with META["music"] = False (or META["sfx"] = False for effects only).
Everything is deterministic, so a rebuild sounds the same.
"""
import numpy as np

BPM = 96
BEAT = 60.0 / BPM
BAR = 4 * BEAT
# vi - IV - I - V in C major (MIDI notes): bass, then three chord tones
CHORDS = [(45, 57, 60, 64), (41, 53, 57, 60), (48, 55, 60, 64), (43, 55, 59, 62)]

# Music variety: each category gets its own bed, so a follower doesn't hear the same loop every day and each series
# has a sound of its own. Every bed stays inside C major, so the effects (C major shimmer, pentatonic build-replay
# ticks, the E/C end chime) sit on top of any of them without clashing. Civil keeps the original bed exactly.
# Chord voicings: bass, then three chord tones kept around G3-F4 so the pad moves smoothly from chord to chord.
V = {"C": (48, 55, 60, 64), "Dm": (50, 57, 62, 65), "Em": (40, 55, 59, 64), "F": (41, 53, 57, 60),
     "G": (43, 55, 59, 62), "Am": (45, 57, 60, 64)}
# Arpeggio patterns over one bar of 8th notes: chord tone 1-3, +12 = an octave up.
ARP_A = ((1, 0), (2, 0), (3, 0), (2, 12), (3, 0), (2, 0), (1, 12), (3, 0))     # the original roll
ARP_B = ((1, 0), (3, 0), (2, 0), (3, 0), (1, 12), (3, 0), (2, 0), (3, 0))      # rocking, pop-style
ARP_C = ((1, 0), (2, 0), (3, 0), (1, 12), (2, 12), (1, 12), (3, 0), (2, 0))    # climbing, brighter top
STYLES = {
    "civil":          {"bpm": 96,  "chords": ("Am", "F", "C", "G"),  "arp": ARP_A},   # vi-IV-I-V (original)
    "reno":           {"bpm": 100, "chords": ("C", "G", "Am", "F"),  "arp": ARP_B},   # I-V-vi-IV: upbeat, homely
    "structural":     {"bpm": 92,  "chords": ("Am", "Em", "F", "G"), "arp": ARP_C},   # vi-iii-IV-V: steady, weighty
    "commercial":     {"bpm": 104, "chords": ("F", "G", "Em", "Am"), "arp": ARP_B},   # IV-V-iii-vi: brisk
    "residential":    {"bpm": 94,  "chords": ("C", "Am", "F", "G"),  "arp": ARP_A},   # I-vi-IV-V: warm, familiar
    "infrastructure": {"bpm": 98,  "chords": ("Dm", "G", "C", "Am"), "arp": ARP_C},   # ii-V-I-vi: forward motion
}
MUSIC_VARIETY = True     # False: every video gets the original civil bed (as before 2026-12-23)


def style(spec):
    """The bed for this video: META["music_style"] (a category name) wins, then the video's category."""
    M = getattr(spec, "META", {}) if spec is not None else {}
    key = M.get("music_style") or (M.get("category") if MUSIC_VARIETY else None) or "civil"
    st = STYLES.get(key, STYLES["civil"])
    return st["bpm"], [V[c] for c in st["chords"]], st["arp"]

BED_DB_OPEN = -14.0      # bed level relative to the voice's speaking RMS, between lines
BED_DB_DUCK = -21.0      # ... and while the voice is speaking
SFX_DB = -12.0           # effects relative to the voice RMS


def _hz(m): return 440.0 * 2 ** ((m - 69) / 12.0)


def _db(x): return 10 ** (x / 20.0)


def _env(n, sr, attack, release):
    """Linear attack, hold, linear release over n samples."""
    e = np.ones(n, np.float32)
    a, r = min(int(attack * sr), n // 2), min(int(release * sr), n // 2)
    if a: e[:a] = np.linspace(0, 1, a, dtype=np.float32)
    if r: e[n - r:] = np.linspace(1, 0, r, dtype=np.float32)
    return e


def _add(buf, i0, x):
    if i0 >= len(buf): return
    i0 = max(0, i0)
    x = x[:len(buf) - i0]
    buf[i0:i0 + len(x)] += x


def _pad_note(f, dur, sr):
    """Soft pad voice: a few sine partials, two slightly detuned copies for width."""
    n = int(dur * sr); t = np.arange(n, dtype=np.float32) / sr
    out = np.zeros(n, np.float32)
    for det in (-0.003, 0.003):
        for k, amp in ((1, 1.0), (2, 0.35), (3, 0.12), (4, 0.05)):
            fk = f * k * (1 + det)
            if fk > sr * 0.45: break
            out += amp * np.sin(2 * np.pi * fk * t + k * 0.7)
    return out * _env(n, sr, 0.5, 0.8) * 0.5


def _pluck(f, sr, dur=0.55):
    n = int(dur * sr); t = np.arange(n, dtype=np.float32) / sr
    x = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.08)
    return (x * np.exp(-t / 0.16) * _env(n, sr, 0.004, 0.05)).astype(np.float32)


def _kick(sr, dur=0.3):
    n = int(dur * sr); t = np.arange(n, dtype=np.float32) / sr
    f = 58 + 80 * np.exp(-t / 0.03)
    ph = 2 * np.pi * np.cumsum(f) / sr
    return (np.sin(ph) * np.exp(-t / 0.09) * _env(n, sr, 0.002, 0.03)).astype(np.float32)


def _noise(n, seed):
    return np.random.default_rng(seed).standard_normal(n).astype(np.float32)


def _smooth(x, sr, secs):
    """Moving average (centred) via cumsum: vectorised low-pass for envelopes and noise colour."""
    w = max(1, int(secs * sr))
    c = np.cumsum(np.concatenate([np.zeros(w, np.float32), x, np.zeros(w, np.float32)]))
    y = (c[w:] - c[:-w]) / w
    return y[w // 2: w // 2 + len(x)].astype(np.float32)


def _whoosh(sr, dur=0.45, seed=1):
    n = int(dur * sr); t = np.arange(n, dtype=np.float32) / sr
    x = _noise(n, seed)
    x = x - _smooth(x, sr, 0.0008)                      # high-pass-ish: airy, not rumbly
    x = _smooth(x, sr, 0.00012)                         # take the harsh top off
    e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2
    return (x * e * 0.6).astype(np.float32)


def _thump(sr):
    n = int(0.35 * sr); t = np.arange(n, dtype=np.float32) / sr
    f = 65 + 90 * np.exp(-t / 0.025)
    body = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t / 0.11)
    click = _noise(n, 7) * np.exp(-t / 0.006) * 0.25
    return ((body + click) * _env(n, sr, 0.001, 0.04)).astype(np.float32)


def _shimmer(sr, dur=1.0):
    n = int(dur * sr); t = np.arange(n, dtype=np.float32) / sr
    out = np.zeros(n, np.float32)
    for k, m in enumerate((72, 76, 79, 84)):            # C major arpeggio up, fast
        st = int(k * 0.07 * sr)
        tt = t[:n - st]
        out[st:] += np.sin(2 * np.pi * _hz(m) * tt) * np.exp(-tt / 0.35) * 0.5
    return out * _env(n, sr, 0.005, 0.2)


def _chime(sr):
    n = int(1.6 * sr); t = np.arange(n, dtype=np.float32) / sr
    out = np.zeros(n, np.float32)
    for st, m in ((0.0, 76), (0.18, 84)):
        s = int(st * sr); tt = t[:n - s]
        out[s:] += (np.sin(2 * np.pi * _hz(m) * tt) + 0.2 * np.sin(2 * np.pi * _hz(m) * 3 * tt) * np.exp(-tt / 0.1)) \
            * np.exp(-tt / 0.5)
    return out * _env(n, sr, 0.003, 0.3) * 0.6


def _scan(sr, dur=0.7):
    """Soft rising sweep for the scan-line wipe from the drawing to the 3D model: an airy band of noise whose
    pitch climbs with the line, under a faint sine glide. Quiet, so it reads as texture, not a whoosh."""
    n = int(dur * sr); t = np.arange(n, dtype=np.float32) / sr
    u = np.clip(t / dur, 0, 1)
    f = 500 + 1300 * u ** 1.5
    tone = np.sin(2 * np.pi * np.cumsum(f) / sr) * 0.25
    x = _noise(n, 33)
    x = _smooth(x, sr, 0.00025) - _smooth(x, sr, 0.0015)          # band-pass-ish
    e = np.sin(np.pi * u) ** 1.5
    return ((x * 0.9 + tone) * e * _env(n, sr, 0.01, 0.08)).astype(np.float32)


def _pull(sr, dur=0.42):
    """Soft "pull" for a removed() part lifting out in the build replay: a low sine gliding up under a breathy swell
    of noise, fading as the part rises out of frame. The opposite gesture to the replay's knocks."""
    n = int(dur * sr); t = np.arange(n, dtype=np.float32) / sr
    u = np.clip(t / dur, 0, 1)
    f = 190 + 330 * u ** 1.3
    tone = np.sin(2 * np.pi * np.cumsum(f) / sr) * (1 - u) ** 0.6
    x = _noise(n, 45)
    x = _smooth(x, sr, 0.0003) - _smooth(x, sr, 0.002)          # band-pass-ish: air, not hiss or rumble
    e = np.clip(np.sin(np.pi * np.clip(u * 1.25, 0, 1)), 0, 1) ** 1.2      # clip: sin(pi) is a hair below 0 -> NaN
    return ((tone * 0.55 + x * 0.6) * e * _env(n, sr, 0.02, 0.1)).astype(np.float32)


REMOVED_SFX = True       # a soft pull as removed() parts lift out in the replay (META["removed_sfx"] = False per video)
PULL_LEVEL = 0.4


def removed_pulls(tl, spec):
    """Times of the replay's lift-outs (engine/blueprint.py removed_lifts: a part starts rising then and is gone
    0.4s later), nudged 0.05s in so the swell peaks as it's visibly moving."""
    from engine import blueprint as bp
    if not REMOVED_SFX or spec.META.get("removed_sfx", True) is False: return []
    if spec.META.get("replay_sfx", True) is False: return []
    return [tu + 0.05 for tu in bp.removed_lifts(spec, tl).values()]


TICK_NOTES = (72, 74, 76, 79, 81, 84, 86, 88, 91, 93, 96)   # C major pentatonic, rising with the build


def _tick(sr, m):
    """Short woody knock for a part landing in the build replay: a quickly decaying tone plus a tiny click."""
    n = int(0.16 * sr); t = np.arange(n, dtype=np.float32) / sr
    f = _hz(m)
    body = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2.01 * f * t) * np.exp(-t / 0.012)) * np.exp(-t / 0.035)
    click = _noise(n, m) * np.exp(-t / 0.002) * 0.3
    return ((body + click) * _env(n, sr, 0.001, 0.02)).astype(np.float32)


def replay_ticks(tl, spec):
    """(time, midi note) for each build order landing in the result's 3D build replay (engine/blueprint.py)."""
    from engine import blueprint as bp
    w = bp.replay_window(spec, tl)
    if not w: return []
    parts = bp._model(spec)[0]
    n = bp.replay_slots(spec)
    step = (w[1] - w[0]) / n
    orders = sorted({p.order for p in parts if not p.base and p.order > 0})
    out, last = [], -1.0
    for k, o in enumerate(orders):
        tk = w[0] + (o - 1) * step + 0.3        # a part drops in over 0.4s; it visibly lands ~0.3s after it starts
        if tk - last < 0.12 and k != len(orders) - 1: continue      # dense models: no faster than ~8 ticks/s
        if out and tk - last < 0.12: out.pop()                     # ... but always tick on the last part
        # pitch climbs through the scale over the whole build, however many orders the model has
        i = round(k * (len(TICK_NOTES) - 1) / max(len(orders) - 1, 1)) if len(orders) > len(TICK_NOTES) else k
        out.append((tk, TICK_NOTES[i])); last = tk
    return out


XRAY_TAG_TICK = True     # a soft tick as the x-ray tag pops (META["xray_tag_sfx"] = False turns it off per video)
XRAY_TAG_NOTE = 88       # E6: sits on top of the x-ray shimmer's C major arpeggio, an octave above its last note


def xray_tag_tick(tl, spec, w=None):
    """Time of the x-ray tag's pop (engine/blueprint.py draw_xray_tag: it fades up over 0.3s from XRAY_TAG_IN after the
    interlude opens, the pop peaking ~0.25s in), or None if the video has no x-ray tag or the engine found no room.
    w: the interlude (default: the first)."""
    from engine import blueprint as bp
    if not XRAY_TAG_TICK or spec.META.get("xray_tag_sfx", True) is False: return None
    if w is None: w = bp.xray_window(spec, tl)
    if not w or not bp.xray_tag_text(spec, bp._xc(spec, w)): return None
    import cairo
    ctx = cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, 8, 8))      # only used to measure the tag's text
    if not bp.xray_tag_layout(spec, tl, ctx, w): return None
    return w[0] + bp.XRAY_TAG_IN + 0.12


LABEL_TICK = True        # a soft tick as each leader label lands in the 2D drawing (META["label_sfx"] = False per video)
LABEL_NOTES = (86, 91)   # D6 / G6, alternating label to label: in the beds' C major, above the voice's main range
LABEL_GAP = 0.5          # s: at most one label tick per this long (two labels typing together get one tick)
LABEL_CUT = 0.45         # s: no label tick this close after a step's cut (the whoosh already marks it)
LABEL_LEVEL = 0.45       # same as the replay's ticks (under the x-ray tag's 0.5): heard over the voice, not a beat
LABEL_FPS = 20          # how finely draw_section is sampled to find when each label starts typing


def label_ticks(tl, spec):
    """(time, midi note) for each leader label in the 2D drawing as its text starts typing on.

    The spec's own draw_section is run on a scratch surface across the steps with its `label` (and the older
    `leader`) swapped for a recorder, so the times follow each spec's own animation, including old specs that define
    their own label. A label counts once, the first time it's both typing (p > 0.5, the text starts at half way) and
    visible (a > 0.35). No tick while the 2D drawing is hidden (x-ray interludes, the result's 3D shot), in the hook,
    right after a step's cut, or closer than LABEL_GAP to the last one. Never raises: on any error, no ticks."""
    from engine import blueprint as bp
    if not LABEL_TICK or spec.META.get("label_sfx", True) is False or not hasattr(spec, "draw_section"): return []
    import cairo
    seen, events, now = set(), [], [0.0]

    def rec(ctx, p, col, tip, elbow, txt, *a, **k):
        alpha = k.get("a", a[1] if len(a) > 1 and isinstance(a[1], (int, float)) else 1.0)
        if p > 0.5 and alpha > 0.35 and txt not in seen:
            seen.add(txt); events.append(now[0])

    saved = {n: getattr(spec, n) for n in ("label", "leader") if hasattr(spec, n)}
    try:
        for n in saved: setattr(spec, n, rec)
        ctx = cairo.Context(cairo.ImageSurface(cairo.FORMAT_A8, 4, 4))
        f0, f1 = int(tl.step_start(1) * LABEL_FPS), int(tl.res0 * LABEL_FPS)
        for f in range(f0, f1):
            now[0] = f / LABEL_FPS
            ctx.save(); spec.draw_section(ctx, now[0], tl); ctx.restore()
    except Exception as e:
        print(f"label ticks skipped ({e.__class__.__name__}: {e})"); return []
    finally:
        for n, v in saved.items(): setattr(spec, n, v)
    hidden = [(w[0], w[1]) for w in bp.xray_windows(spec, tl)] if hasattr(spec, "model3d") else []
    cuts = [tl.step_start(i) for i in range(1, tl.n + 1)]
    out, last = [], -9.0
    for te in sorted(events):
        tk = te + 0.05                                    # the first letters are on screen a frame or two later
        if any(a - 0.1 <= tk <= b + 0.1 for a, b in hidden): continue
        if any(0 <= tk - c < LABEL_CUT for c in cuts): continue
        if tk - last < LABEL_GAP: continue
        out.append((tk, LABEL_NOTES[len(out) % 2])); last = tk
    return out


STAMP_THUD = True        # a soft thud as a rubber stamp (blueprint.stamp: "ROAD CLOSED", "PASS") lands on the drawing
STAMP_LEVEL = 0.5        # under the hook's punchline thump (0.9); META["stamp_sfx"] = False turns it off per video
CUE_LEVEL = {"clack": 0.5, "thud": 0.5, "tick": 0.45}
CUE_CLEAR = 0.2          # s: a label tick this close to a stamp or spec cue is dropped, so the two never flam


def _clack(sr):
    """Short hard knock for a steel or concrete part placed in the drawing (a block dropping into a frame, a gutter
    clipping into its brackets): a low inharmonic body that dies in ~60 ms, plus a bright click. Lower and drier than
    the label tick, so a placing moment doesn't sound like another label."""
    n = int(0.14 * sr); t = np.arange(n, dtype=np.float32) / sr
    body = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d)
               for f, a, d in ((196, 1.0, 0.03), (523, 0.5, 0.018), (1187, 0.3, 0.01)))
    click = _noise(n, 41) * np.exp(-t / 0.003) * 0.45
    return ((body + click) * _env(n, sr, 0.0008, 0.02)).astype(np.float32)


def _cue_sound(sr, kind):
    if kind == "thud": return _thump(sr)
    if kind == "tick": return _tick(sr, 84)
    return _clack(sr)


def stamp_thuds(tl, spec):
    """Times at which each rubber stamp lands in the 2D drawing.

    blueprint.stamp() draws the stamp 1.4x size and shrinks it to 1.0x as p goes 0 -> 1, so it "lands" when p first
    reaches ~1. Like label_ticks(), the spec's draw_section is run on a scratch surface with its `stamp` swapped for a
    recorder, so the times follow each spec's own animation. A stamp counts once (by its text), and none while the 2D
    drawing is hidden (x-ray interludes). Never raises: on any error, no thuds."""
    from engine import blueprint as bp
    if not STAMP_THUD or spec.META.get("stamp_sfx", True) is False or not hasattr(spec, "draw_section"): return []
    if not hasattr(spec, "stamp"): return []
    import cairo
    seen, events, now = set(), [], [0.0]

    def rec(ctx, label, x, y, p, col, fade=0.0, angle=-0.12):
        if p >= 0.97 and fade < 0.5 and label not in seen:
            seen.add(label); events.append(now[0])

    orig = spec.stamp
    try:
        spec.stamp = rec
        ctx = cairo.Context(cairo.ImageSurface(cairo.FORMAT_A8, 4, 4))
        f0, f1 = int(tl.step_start(1) * LABEL_FPS), int(tl.end0 * LABEL_FPS)
        for f in range(f0, f1):
            now[0] = f / LABEL_FPS
            ctx.save(); spec.draw_section(ctx, now[0], tl); ctx.restore()
    except Exception as e:
        print(f"stamp thuds skipped ({e.__class__.__name__}: {e})"); return []
    finally:
        spec.stamp = orig
    hidden = [(w[0], w[1]) for w in bp.xray_windows(spec, tl)] if hasattr(spec, "model3d") else []
    return [te for te in sorted(events) if not any(a - 0.1 <= te <= b + 0.1 for a, b in hidden)]


def spec_cues(tl, spec):
    """(time, kind) for the spec's own placing moments, from a module-level SFX_CUES list in its spec.py:

        SFX_CUES = [(4, 1.15, "clack"), (7, 1.2, "thud")]       # (step, seconds after the step starts, sound)
        SFX_CUES = [(lambda tl: tl.res0 + 0.4, "tick")]          # or (function of the timeline, sound)

    Sounds: "clack" (a part placed: block, bracket, panel), "thud" (something heavy landing), "tick" (light). Cues
    outside the video, inside an x-ray interlude, or for a step the video doesn't have are dropped. Never raises."""
    from engine import blueprint as bp
    out = []
    try:
        cues = list(getattr(spec, "SFX_CUES", []) or [])
        hidden = [(w[0], w[1]) for w in bp.xray_windows(spec, tl)] if hasattr(spec, "model3d") else []
        for c in cues:
            if callable(c[0]): tk, kind = float(c[0](tl)), c[1]
            else:
                if not 1 <= int(c[0]) <= tl.n: continue
                tk, kind = tl.step_start(int(c[0])) + float(c[1]), c[2]
            if not 0 <= tk < tl.duration or any(a - 0.05 <= tk <= b + 0.05 for a, b in hidden): continue
            out.append((tk, kind if kind in CUE_LEVEL else "clack"))
    except Exception as e:
        print(f"sfx cues skipped ({e.__class__.__name__}: {e})"); return []
    return sorted(out)


def _rms(x):
    return float(np.sqrt(np.mean(x.astype(np.float64) ** 2))) if len(x) else 0.0


def bed(n, sr, tim, spec=None):
    """Music bed for a track of n samples. Energy steps up when the build starts (step 1).
    The tempo, chords and arpeggio come from the video's category (see STYLES); spec=None gives the original bed."""
    total = n / sr
    s1 = tim["hook"]
    end0 = total - tim["end"]
    bpm, chords, arp_pat = style(spec)
    beat = 60.0 / bpm
    bar = 4 * beat
    pad = np.zeros(n, np.float32); arp = np.zeros(n, np.float32); kick = np.zeros(n, np.float32)
    bars = int(np.ceil(total / bar)) + 1
    for b in range(bars):
        t0 = b * bar
        ch = chords[b % len(chords)]
        for m in ch[1:]:
            _add(pad, int(t0 * sr), _pad_note(_hz(m), bar + 0.6, sr) * 0.33)
        _add(pad, int(t0 * sr), _pad_note(_hz(ch[0]), bar + 0.6, sr) * 0.45)         # bass
        pattern = [ch[i] + up for i, up in arp_pat]
        for k, m in enumerate(pattern):                                              # 8th-note pluck arpeggio
            tk = t0 + k * beat / 2
            if tk >= total: break
            _add(arp, int(tk * sr), _pluck(_hz(m + 12), sr) * (0.5 if k % 2 else 0.7))
        for k in range(4):                                                           # kick on every beat from step 1
            tk = t0 + k * beat
            if s1 - 0.05 <= tk < end0:
                _add(kick, int(tk * sr), _kick(sr) * (1.0 if k % 2 == 0 else 0.7))
    t = np.arange(n, dtype=np.float32) / sr
    arp_gain = np.clip((t - 0.2) / 1.0, 0, 1) * 0.55                               # arp comes in under the hook
    out = pad * 0.9 + arp * arp_gain + kick * 0.9
    fade = np.clip((total - t) / max(tim["end"], 1.0), 0, 1) ** 1.5                 # fade over the end card
    fade *= np.clip(t / 0.08, 0, 1)
    return (out * fade).astype(np.float32)


def sfx(n, sr, tim, spec):
    """Effects on what changes on screen. Positions match engine/blueprint.py's animation timing."""
    from engine import blueprint as bp
    out = np.zeros(n, np.float32)
    M = spec.META
    _add(out, int(bp.hook_thump_t(spec) * sr), _thump(sr) * 0.9)                      # hook punchline pop
    tl = bp.Timeline(tim)
    for i in range(1, tl.n + 1):                                                       # new step
        _add(out, int((tl.step_start(i) - 0.3) * sr), _whoosh(sr, seed=i) * 0.55)     # peaks on the cut
    stamps, cues = stamp_thuds(tl, spec), spec_cues(tl, spec)
    placed = stamps + [c[0] for c in cues]
    for tk, m in label_ticks(tl, spec):                                                # labels landing in the drawing
        if any(abs(tk - c) < CUE_CLEAR for c in placed): continue                      # (a placing sound wins)
        _add(out, int(tk * sr), _tick(sr, m) * LABEL_LEVEL)
    for tk in stamps:                                                                  # stamps landing
        _add(out, int(tk * sr), _thump(sr) * STAMP_LEVEL)
    for tk, kind in cues:                                                              # the spec's placing moments
        _add(out, int(tk * sr), _cue_sound(sr, kind) * CUE_LEVEL[kind])
    _add(out, int((tl.res0 - 0.4) * sr), _whoosh(sr, 0.6, seed=99) * 0.65)          # the result
    if hasattr(spec, "model3d"):
        for w in bp.xray_windows(spec, tl):                                            # each x-ray interlude
            _add(out, int(w[0] * sr), _shimmer(sr) * 0.5)                               # ... opens
            tx = xray_tag_tick(tl, spec, w)
            if tx is not None: _add(out, int(tx * sr), _tick(sr, XRAY_TAG_NOTE) * 0.5)  # ... its tag pops up
        if bp.wipe_on(spec) and M.get("scan_sfx", True) is not False:                  # result: scan line wipe to 3D
            _add(out, int((tl.res0 + bp.result_3d_at(spec, tl)) * sr), _scan(sr) * 0.35)
        if M.get("replay_sfx", True) is not False:
            for tk, m in replay_ticks(tl, spec):                                        # build replay: each order lands
                _add(out, int(tk * sr), _tick(sr, m) * 0.45)
        for tk in removed_pulls(tl, spec):                                              # ... removed parts lift out
            _add(out, int(tk * sr), _pull(sr) * PULL_LEVEL)
        we = bp.explode_window(spec, tl)
        if we:                                                                          # exploded view: lift, settle
            _add(out, int(max(we[0] - 0.15, 0) * sr), _whoosh(sr, 0.4, seed=71) * 0.4)
            _add(out, int((we[1] - 0.12) * sr), _thump(sr) * 0.3)
    _add(out, int((tl.end0 + 0.45) * sr), _chime(sr) * 0.7)                            # end card
    return out


def duck_gain(voice, sr):
    """0 where the voice is silent, 1 where it's speaking; fast attack, slow release, with lookahead."""
    env = np.sqrt(_smooth(voice.astype(np.float32) ** 2, sr, 0.05))
    thr = max(_rms(voice) * 0.25, 1e-4)
    on = np.clip(env / thr, 0, 1)
    on = np.maximum(on, np.concatenate([on[int(0.08 * sr):], np.zeros(int(0.08 * sr), np.float32)]))  # lookahead
    return _smooth(on, sr, 0.25)


def mix(voice, sr, tim, spec):
    """voice: float32 narration track. Returns voice + ducked bed + sfx, peak-safe."""
    M = getattr(spec, "META", {})
    if M.get("music", True) is False and M.get("sfx", True) is False:
        return voice
    n = len(voice)
    active = voice[np.abs(voice) > 0.01]
    vr = _rms(active) if len(active) else 0.1
    out = voice.astype(np.float32).copy()
    if M.get("music", True) is not False:
        b = bed(n, sr, tim, spec)
        b *= vr / max(_rms(b), 1e-6)                                          # bed RMS == voice RMS ...
        d = duck_gain(voice, sr)
        g = _db(BED_DB_OPEN) + (_db(BED_DB_DUCK) - _db(BED_DB_OPEN)) * d     # ... then ducked to these levels
        out += b * g
    if M.get("sfx", True) is not False:
        s = sfx(n, sr, tim, spec)
        out += s * (vr / max(np.max(np.abs(s)), 1e-6)) * _db(SFX_DB) * 3.0   # effect peaks ~ -2.5 dB re voice RMS x3
    peak = np.max(np.abs(out))
    if peak > 0.98: out *= 0.98 / peak
    return out.astype(np.float32)
