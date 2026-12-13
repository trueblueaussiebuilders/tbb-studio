"""Build one video: voiceover -> timings -> scenes -> mp4 (+ caption).

  python -m engine.build videos/001-waffle-pod-slab --out out
  python -m engine.build videos/001-waffle-pod-slab --frames 10 25.5   # PNG test frames only
"""
import argparse, importlib.util, json, multiprocessing as mp, os, subprocess, sys, tempfile
import numpy as np, soundfile as sf
from engine import blueprint as bp
from engine import voice
from engine import audio

SPEC = TL = None
# Final audio chain. One-pass loudnorm overshoots while it settles on the first loud sound, which clipped the hook's
# first word (+1.3 dBFS at ~0.3s in 021). The limiter after it holds every peak under -1.5 dBFS after AAC encoding
# without changing the loudness (-16 LUFS either way).
# AAC at 128k overshot the limiter by up to +1.1 dBFS on the hook's first word (025: the encoder's bit reservoir is
# nearly empty right after the opening silence); 192k keeps every decoded peak under -1.5 dBFS.
AUDIO_BITRATE = "192k"
AUDIO_FILTER = "highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.8:level=false:attack=1:release=50"


def load_spec(folder):
    path = os.path.join(folder, "spec.py")
    s = importlib.util.spec_from_file_location("video_spec", path)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


def _render_scene(args):
    idx, outdir = args
    t0, t1 = TL.scenes[idx]
    f0, f1 = round(t0 * bp.FPS), round(t1 * bp.FPS)
    tmp, final = f"{outdir}/scene_{idx:02d}.tmp.mp4", f"{outdir}/scene_{idx:02d}.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{bp.W}x{bp.H}",
           "-r", str(bp.FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1):
        s = bp.draw_frame(SPEC, TL, f / bp.FPS); s.flush(); p.stdin.write(bytes(s.get_data()))
    p.stdin.close()
    if p.wait() != 0: raise RuntimeError(f"scene {idx} failed")
    os.replace(tmp, final)
    return final


def write_cover(outdir, slug):
    png = os.path.join(outdir, f"{slug}.cover.png")
    bp.draw_cover(SPEC, TL).write_to_png(png)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", png, "-q:v", "2", png[:-4] + ".jpg"], check=True)
    os.remove(png)


PEAK_WARN = -1.0   # dBFS: a decoded sample peak above this in the finished file gets a warning (the chain aims for -1.5)


def peak_check(path, slug):
    """Decode the finished file's audio and report its sample peak, duration and length match, so an encoder overshoot
    (025's +1.1 dBFS first word) or audio/video drift is caught on every build, not only in a manual check.
    Warn-only (a GitHub Actions ::warning:: in CI): it never blocks a post. Returns the peak in dBFS (or None)."""
    try:
        pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-map", "0:a:0", "-f", "f32le", "-ac", "1",
                              "-ar", "48000", "-"], capture_output=True, check=True).stdout
        a = np.frombuffer(pcm, dtype=np.float32)
        if not a.size: raise ValueError("no audio")
        peak = 20 * np.log10(max(float(np.abs(a).max()), 1e-9))
        vdur = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                     "stream=duration", "-of", "csv=p=0", path],
                                    capture_output=True, text=True, check=True).stdout.strip() or 0)
    except Exception as e:                       # never fail a build over the check itself
        print(f"[{slug}] peak check skipped ({e})"); return None
    adur = a.size / 48000
    print(f"[{slug}] audio peak {peak:+.1f} dBFS, video {vdur:.2f}s, audio {adur:.2f}s")
    gh = os.environ.get("GITHUB_ACTIONS") == "true"
    if peak > PEAK_WARN:
        print(f"{'::warning::' if gh else 'WARNING: '}{slug}: audio peak {peak:+.1f} dBFS is over {PEAK_WARN} dBFS "
              f"(possible clipping on the first word; see AUDIO_FILTER / AUDIO_BITRATE in engine/build.py)")
    if vdur and abs(vdur - adur) > 0.3:
        print(f"{'::warning::' if gh else 'WARNING: '}{slug}: audio ({adur:.2f}s) and video ({vdur:.2f}s) lengths differ")
    return peak


def main():
    global SPEC, TL
    ap = argparse.ArgumentParser()
    ap.add_argument("folder"); ap.add_argument("--out", default="out")
    ap.add_argument("--frames", nargs="*", type=float)
    ap.add_argument("--caption-only", action="store_true")
    a = ap.parse_args()
    SPEC = load_spec(a.folder)
    slug = os.path.basename(os.path.normpath(a.folder))
    os.makedirs(a.out, exist_ok=True)
    if a.caption_only:
        print(bp.caption(SPEC)); return

    tim_path = os.path.join(a.out, f"{slug}.timings.json")
    if a.frames is not None:   # quick look without voice: reuse timings if present
        tim = json.load(open(tim_path)) if os.path.exists(tim_path) else \
            {"hook": 3.5, "steps": [4.0] * len(SPEC.META["steps"]), "result": 6.0, "end": 4.0}
        TL = bp.Timeline(tim)
        for t in a.frames:
            bp.draw_frame(SPEC, TL, t).write_to_png(os.path.join(a.out, f"{slug}_t{t}.png"))
        bp.draw_cover(SPEC, TL).write_to_png(os.path.join(a.out, f"{slug}_cover.png"))
        return

    print(f"[{slug}] voice: {voice.engine_name()}")
    tim, track = voice.narrate(SPEC.NARRATION)
    track = audio.mix(track, voice.SR, tim, SPEC)      # music bed ducked under the voice + sound effects
    json.dump(tim, open(tim_path, "w"))
    TL = bp.Timeline(tim)
    print(f"[{slug}] duration {TL.duration:.1f}s, {len(TL.scenes)} scenes")

    with tempfile.TemporaryDirectory() as tmp:
        sf.write(f"{tmp}/voice.wav", track, voice.SR)
        with mp.get_context("fork").Pool(os.cpu_count() or 2) as pool:
            files = pool.map(_render_scene, [(i, tmp) for i in range(len(TL.scenes))])
        with open(f"{tmp}/list.txt", "w") as f:
            f.writelines(f"file '{x}'\n" for x in files)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{tmp}/list.txt",
                        "-c", "copy", f"{tmp}/video.mp4"], check=True)
        final = os.path.join(a.out, f"{slug}.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{tmp}/video.mp4", "-i", f"{tmp}/voice.wav",
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-af", AUDIO_FILTER, "-ar", "48000", "-c:a", "aac", "-b:a", AUDIO_BITRATE,
                        "-shortest", "-movflags", "+faststart", final + ".tmp.mp4"], check=True)
        os.replace(final + ".tmp.mp4", final)
    peak_check(final, slug)
    open(os.path.join(a.out, f"{slug}.caption.txt"), "w").write(bp.caption(SPEC))
    write_cover(a.out, slug)
    print(f"[{slug}] -> {final}")


if __name__ == "__main__":
    main()
