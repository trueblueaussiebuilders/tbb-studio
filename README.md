# True Blue Aussie Builders studio

Automated blueprint-style construction Reels for [@trueblueaussiebuilders](https://instagram.com/trueblueaussiebuilders).

## How it runs

| Who | When | What |
|---|---|---|
| Claude | Monthly | Writes the next batch of videos (`videos/<slug>/spec.py`), adds them to `queue.txt`, opens a PR |
| GitHub (preview.yml) | On every PR | Renders the new videos with the production voice, comments a download link |
| You | Monthly | Watch previews, merge the PR (= approval) |
| GitHub (post.yml) | Daily, 7:30pm Melbourne only | Started at 5:30pm by the relay (relay.yml), with scheduled starts through the afternoon as backup; the first run renders the next queued video, hosts it on GitHub Pages, holds until 7:30pm, posts it as a Reel and logs it in `posted.txt` (`tools/slot.py`) |
| GitHub (maintenance.yml) | Weekly | Checks the Instagram connection and refreshes the 60-day token |
| GitHub (insights.yml) | Daily ~8am Melbourne | Pulls each Reel's numbers into `insights.csv` (see below) |

## One-time setup

1. **Repo settings → Pages → Source: GitHub Actions.**
2. **Repo settings → Secrets and variables → Actions → New repository secret:**

   | Secret | Where it comes from |
   |---|---|
   | `IG_ACCESS_TOKEN` | Meta developer app → Instagram → API setup with Instagram login → Generate access tokens |
   | `IG_USER_ID` | Same screen, shown next to the account |
   | `ELEVENLABS_API_KEY` | ElevenLabs → profile → API keys |
   | `ELEVENLABS_VOICE_ID` | ElevenLabs → your chosen voice → copy voice ID |
   | `GH_PAT` (optional) | GitHub → Settings → Developer settings → Fine-grained token, this repo only, permission *Secrets: read and write*. Lets the weekly job refresh the Instagram token. Without it, regenerate the token in Meta before day 60. |

3. **Test:** Actions → *Token refresh + connection check* → Run workflow. It should print `connected: truebluebuilds BUSINESS`.
4. **Dry run:** Actions → *Post next video* → Run workflow (dry run ticked). It builds and hosts the video without posting.
5. **Go live:** run it once with dry run unticked, or just wait for Tuesday/Friday.

## Adding a video

```
videos/002-tilt-up-panel/spec.py    # META (on-screen text), NARRATION (voice lines), CAPTION, draw_section()
```
Optional: `model3d()` (3D model for the hook, result and cover; the hook starts it half built, change with
`META["hook_start"] = 0.3` etc.; `1.0` starts it finished, for claims about the last thing built) and `META["xray"] = {"after_step": 4, "upto": 12, "hot": [5, 6]}`
(a 3D "built so far" interlude at the end of that step; see IMPROVEMENTS.md). The interlude's orange (`hot`) parts get
an orange leader + tag naming them (the hook tag's plate, placed automatically clear of the model); set the words with
`"tag": "STEEL TRUSSES"` in the xray dict (2-3 words, up to ~16 characters; without it the tag is the step's title),
`"tag": False` drops it, `XRAY_TAG = False` in engine/blueprint.py turns it off engine-wide.
`META["xray"]` can also be a list of these dicts for a second (third...) 3D beat later in the video, e.g.
`[{"after_step": 3, "upto": 3, "hot": [3], "tag": "TILE BATTENS"}, {"after_step": 6, "upto": 6, "hot": [6], "tag": "LAPPED TILES"}]`:
each gets its own window, orange parts, tag, shimmer and tick, and every second one orbits the other way so it doesn't
look like a rerun. Pick steps of 5s+ whose labels have finished typing ~2.6s before the step ends (or add `"secs": 2.0`).
`XRAY_MULTI = False` in engine/blueprint.py uses only the first.
The interlude's orange parts get the hook's orange face tint (not orange edges only), coming up with the scan line and
flashing once as the tag lands, so parts in shadow still read on a phone; `"fill": False` in an xray dict or
`META["xray_fill"] = False` keeps edges only (`XRAY_HOT_FILL = False` engine-wide).
In the result, the 3D model rebuilds start to finish in build order (about 1.5s) before orbiting finished;
turn that off per video with `META["replay"] = False`. Then the exploded view: every build order lifts apart (later
orders higher, so each hidden layer shows), holds, and settles back just before the end card (the camera pulls back
if the lifted model would cross the label or the progress ticks). It needs 3+ build orders; give parts that belong
together the same order. `META["explode"] = False` turns it off for one video (`EXPLODE = False` engine-wide).
The result is laid out on a time budget (`result_plan()`): when the exploded view would get under 2s, the replay
shortens (to 1s) and the 3D shot starts earlier (never before 1.5s into the result), so keep the 2D result line's
animation done by about 1.1s into the result.
While the model is apart, the hook's callout parts (`hook_hot`) glow orange again and the `hook_tag` comes back on a
leader to them (placed automatically on clear space), so the payoff points back at the claim;
`META["explode_hot"] = False` turns that off for one video (`EXPLODE_HOT = False` engine-wide).
`META["result_line"]`: the 2D drawing's short result punchline (e.g. `"MADE TO FIT."`, same words as the spec draws
in the result). As the result's 3D shot fades in, the panel title "THE RESULT" hands over to this line in orange, and
it pops once as the exploded view lifts apart, so the payoff words stay up with the callback instead of vanishing under
the 3D shot. Set it on every new video (keep it under ~26 characters); without it the panel is unchanged
(`RESULT_LINE = False` in engine/blueprint.py turns it off engine-wide).
Scan-line wipe: every hand-over between the 2D drawing and the 3D model (into and out of the x-ray interlude, and
into the result's 3D shot) is a blue scan line sweeping down the drawing band: the 3D model shows above it, the
drawing (at full strength) below it, instead of a cross-fade that showed both at half strength. The result's wipe
has a soft rising "scan" sound. `META["wipe"] = False` keeps the old cross-fade for one video (`WIPE = False` in
engine/blueprint.py engine-wide), `META["scan_sfx"] = False` drops the sound.
The end card keeps the finished model on screen and moves it back to the hook's position and angle so the Reel loops
smoothly into frame 0 ("FOLLOW FOR MORE" sits above it); turn that off with `META["end_model"] = False`.
Every video gets a synthesised music bed ducked under the voice plus light sound effects (`engine/audio.py`);
turn them off per video with `META["music"] = False` / `META["sfx"] = False` (the build replay's rising "tock" per part
with `META["replay_sfx"] = False`, the x-ray tag's tick with `META["xray_tag_sfx"] = False`).
Label ticks: each leader label in the 2D drawing gets a soft pitched tick as its text starts typing (alternating D6 / G6,
at the replay ticks' level), so the steps have a small sound event every 2-3s that lands with what changes on screen,
not only the whoosh at each cut. Automatic for every spec, old ones included: the engine runs the spec's own
`draw_section` on a scratch surface with `label` / `leader` swapped for a recorder to find the times. No tick in the
hook, during x-ray interludes or the result's 3D shot, within 0.45s of a step's cut, or closer than 0.5s to the last
one. `META["label_sfx"] = False` turns them off for one video (`LABEL_TICK = False` in engine/audio.py engine-wide).
Placing sounds: a rubber stamp (`stamp()`, e.g. "ROAD CLOSED", "PASS") gets a soft thud as it lands, found the same
way as the label ticks (automatic, old specs included; `META["stamp_sfx"] = False` per video, `STAMP_THUD = False`
engine-wide). A spec can cue its own placing moments with a module-level list,
`SFX_CUES = [(4, 1.15, "clack"), (7, 1.2, "thud")]` (step, seconds after the step starts, sound: "clack" for a part
placed, "thud" for something heavy landing, "tick" for light), or `(lambda tl: tl.res0 + 0.4, "tick")`. Cues inside an
x-ray interlude are dropped, and a label tick within 0.2s of a stamp or cue is skipped so the two never flam.
Each category has its own bed (tempo, chord loop and arpeggio, all in C major so the effects fit; `STYLES` in
engine/audio.py); borrow another category's with `META["music_style"] = "reno"`, or set `MUSIC_VARIETY = False` to
give every video the original (civil) bed.
`META["hook_hot"]`: the build orders (ints) or part kinds (strings) the hook's claim is about, e.g. `[3]` or
`["steel"]`. Those parts glow orange on the 3D model from frame 0 of the hook (flashing with the punchline), on the
cover, and as the end card loops back; set it on every new video with a model.
`META["hook_tag"]`: 2-3 words naming those parts (e.g. `"SAND SURROUND"`, up to ~18 characters). An orange leader +
tag points at them on frame 0 of the hook (so the claim reads with the sound off) and fades back in at the end of the
end card for the loop. The engine finds clear space for it automatically (off the structure, under the hook text,
clear of the Reels UI); if there's none, the tag is skipped. Set it on every new video with `hook_hot`.
Hook lens: when the callout parts are small on frame 0 (bolts, straps, gaps: under ~2600 orange px), a round x4
magnifier sits over the densest cluster of them in the hook and as the end card loops back, the hook tag's leader
starts at its ring, and the tag keeps clear of it. Automatic; `META["hook_lens"] = True` forces it on,
`False` turns it off (`LENS = False` engine-wide).
The 3D renderer fades parts with distance (far faces towards the background, far edges dimmer, near edges a touch
brighter) so models read as 3D on a phone; the ground and the hook's callout parts are not faded
(`FOG = False` in engine/three_d.py turns it off).
Every model casts a soft contact shadow on its ground plate (parts on or above the ground; buried parts cast none;
lifted and dropping-in parts cast fainter ones). `META["shadow"] = False` turns it off for one video, `SHADOW = False`
in engine/three_d.py engine-wide. Materials (`kind=`): timber, concrete, steel, ground, eps, brick,
glass, precast, membrane, board, sand, pipe.
`META["question"]`: one short, easy-to-answer question; the caption opens with it (Reels show only the first caption
line over the video) to invite comments; `META["question_at"] = "second"` puts it after the first line instead.
The cover's 3D model is fitted automatically to fill the band between the headline and the title strip (up to 1.45x
the spec's `cover_scale`, centred in the band); `META["cover_fit"] = False` uses the hand-set `cy_cover`/`cover_scale`. The cover's title strip carries the video's category on a dark chip (e.g. "STRUCTURAL", 40px) so the profile grid reads as a series mix; `META["cover_tag"] = "BATHROOM"` overrides the word, `False` keeps the old "HOW IT'S BUILT // STEP BY STEP" line (`COVER_TAG = False` engine-wide). Build the caption with `python -m engine.build videos/<slug> --caption-only`.
Hashtags: Instagram allows five per Reel, so end the caption with five: four topic tags, most specific first, then `#trueblueaussiebuilders`. The engine's `caption()` keeps the account tag and the first four others of any longer list (older specs list 7-8; `HASHTAG_MAX` in engine/blueprint.py, `None` turns it off), and `tools/check.py` fails a caption that would still post more.
Round parts in 3D models: `cyl(cx, cz, r, y0, y1, order, kind)` (columns, piles, tanks; `ri=` makes a ring, `a0`/`a1` keep part of it, e.g. the half behind a section cut) and `pipe(p0, p1, r, order, kind)` (a round member between two 3D points: pipes, ducts, culverts; `ri=` makes it hollow), both in engine/three_d.py.
Parts that come out during the build (renovations: an old wall cut out for an opening, old stumps, stripped tiles): wrap them in `removed(part, at)` from engine/three_d.py, e.g. `P.append(removed(box(...), 7))`, with `at` the build order that replaces them. They show in every x-ray whose `upto` is below `at` (so "built so far" shows them still standing), the result's build replay lifts them out as order `at` lands, and they are left out of every view of the finished model (hook, cover, end card, exploded view). An x-ray can light them up with `"hot": ["removed"]` (e.g. 053's lock-up x-ray, `"tag": "OLD WALL STAYS"`). Give them the existing work's order (usually 0). The hook's part-built first frame (`hook_start` < 1) shows the finished model's parts only. `REMOVED_PARTS = False` in engine/blueprint.py leaves them out everywhere. In the replay they glow orange (the hook's face tint) from 0.3s before they start lifting out, with a soft rising "pull" sound as they go, so the beat reads in a ~1s replay; a removal after the model's last build order (e.g. props out at 8 when the last part goes in at 7) gets a replay slot of its own. `META["removed_hot"] = False` / `META["removed_sfx"] = False` per video (`REMOVED_HOT` in engine/blueprint.py, `REMOVED_SFX` in engine/audio.py engine-wide).
The hook claim is drawn at up to 84px (bigger than the title), shrinking only if its longest line is over about 16
characters; keep hook lines to 16 characters or less (`META["hook_size"] = 64` restores the old size).
Frame 0 shows the whole claim: every hook line is on screen from the first frame (Reels autoplay starts there, and a
sound-off viewer used to see only the first line), and the orange punchline pops with a bright flash on the hook's
thump instead of typing in. `META["hook_full"] = False` restores the old line-by-line reveal (`HOOK_FULL = False` in
engine/blueprint.py engine-wide).
Hook push-in: the hook's 3D model also pushes in slowly while it turns (10% in all, eased out so it moves from frame 0),
with the lens and the hook tag tracking it. As much of the move as fits goes past the spec's framing (the engine
caps it so the pushed-in model stays inside x 60-1000, above the Reels UI and under the hook text, and the tag still
finds clear space); the rest starts a touch wider on frame 0. The end card eases back to frame 0's scale, so the loop
stays seamless. Automatic; `META["hook_push"] = 0.05` sets the move per video, `0` turns it off (`HOOK_PUSH = 0` in
engine/blueprint.py engine-wide).
Keep `NARRATION["hook"]` to one or two short sentences (about 12 words, no "Here's how": `hook_sub` says it on screen)
so the hook scene stays under 4.5s. Check the layout automatically before committing:
```
python tools/check.py videos/002-tilt-up-panel      # or --queue for everything not yet posted; --out DIR saves problem frames
```
It also runs the spec's own `draw_section` on its own: a `ctx.save()` left open on some frame is an ERROR named in one
line, an x-ray that starts while one of its step's labels is still typing (or a label that types on under the
x-ray) is a WARN naming the label, and a video with a model but no `result_line` is a WARN.
The 2D drawing has a camera: on each step it glides onto that step's work (the orange linework and labels) and
pushes in up to 1.2x, as long as every label on screen during the step stays in view; steps whose work fills the
drawing get the old slow drift (in on odd steps, out on even ones). Draw the newest step's lines and labels in
`tl.col(step, t)` (orange) so the camera can find them. `META["focus"] = False` keeps only the drift,
`META["focus"] = {6: (x, y, 1.15)}` frames a step by hand, `META["drift"] = 0` turns the camera off. Keep key linework
and labels at least ~25px inside the drawing area. Step bodies show at
36px: keep them under ~80 characters so they stay at two lines.
Blueprint ghost: during the steps the finished drawing (linework only, no labels or text) shows faintly in blue
under the live drawing, so step 1 starts on a full blueprint and each step fills in part of it. The engine renders
it once from `draw_section` just before the result; keep anything that shouldn't be in it (a moving tool, a stamp)
gone by then. `META["ghost"] = False` turns it off for one video.
Blueprint print-in: at the cut from the hook to step 1, a scan line runs down the drawing band (the hook only shows
below it) and prints that finished blueprint at full strength behind it; it holds for ~0.4s and then settles to the
faint ghost as step 1's own linework goes on, and the section camera holds the full drawing until the print is done.
So the first frames after the hook show the whole thing about to be built instead of a nearly empty frame. Automatic
for every spec with a ghost; `META["ghost_intro"] = False` turns it off for one video (`GHOST_INTRO = False` in
engine/blueprint.py engine-wide).
"Up next" pulse: in the last second of each step (steps of 2.6s or more), the linework the next step draws lights up
once in bright blue under the live drawing, so each step ends on a "coming up" cue and the eye is already on the spot
when the next step starts. Automatic: the engine takes the next step's orange linework near its end (labels, text,
stamps, dims and detail boxes left out), so draw each step's parts in `tl.col(step, t)` as usual. `META["next_pulse"] = False` turns it off for one video (`NEXT_PULSE = False` in engine/blueprint.py
engine-wide). The pulse keeps only linework that's still there in the finished drawing, so tools that are gone by the
end (a compactor, an excavator bucket) don't light up (unless that would drop most of the step, e.g. formwork that's
stripped later; `PULSE_BUILT_ONLY = False` turns the filter off). If the camera is pushed in so far that the pulse
would be off screen, it eases back toward the full drawing over the pulse, only as far as it needs to show 90% of it,
and the next step glides on from there (`META["pulse_reveal"] = False` per video, `PULSE_REVEAL = False` engine-wide).
Detail callouts: `a = detail_open(ctx, k, (x0, y0, x1, y1), src=(x, y, r))` ... `detail_close(ctx, a)` draws a
"DETAIL A" box (plate, frame, title) that grows out of a dashed marker on the part at `src` with connector lines to
it, and shrinks back as `k` falls; draw the contents between the two calls in the box's own coordinates (they zoom
with it). `src=None` gives a plain fading inset. Use it for every new top-band detail.
Dimension callouts: `dim_h(ctx, y, x1, x2, label, p, col)` / `dim_v(ctx, x, y1, y2, label, p, col)` animate on `p`: the line grows out from its centre, the end ticks snap on, and the label comes up on a dark plate (26px); a whole-number label (`"600"`, `"2400 TYP"`) counts up from zero as it appears. Give them ~0.6s (`prog(t, t0, 0.6)`), keep ~40px clear on the label side (left of a vertical one, above a horizontal one), and use numbers only for well-established typical figures (otherwise a word: `"TO DESIGN"`, `"GAP"`). `DIM_ANIM = False` in engine/blueprint.py restores the old look.
Leader labels: call the engine's `label(ctx, p, col, tip, elbow, txt, anchor, a)` (28px on a dark plate) rather than
copying one into the spec; `gone(t, t0)` fades a label out once it's no longer relevant. The engine's `text()` clears
cairo's current point after drawing, so an `arc()` / `line_to()` right after a label no longer draws a stray line from
the end of the text. Keep every `ctx.save()` in a spec paired with a `ctx.restore()` on every path (including an early
`return`): a leaked save leaves the section camera's zoom and clip on, and the step panel renders zoomed and cut off.
A full build ends with a peak check on the finished mp4: it prints the decoded audio peak and the audio/video lengths, and warns (GitHub `::warning::` in CI, never a failure) if the peak is over -1 dBFS or the lengths differ by more than 0.3s.
Then add `002-tilt-up-panel` to `queue.txt`. Shared look, panels, timing and end card live in `engine/blueprint.py`.

Local build (no keys needed, uses the free Kokoro voice):
```
pip install -r requirements.txt          # needs ffmpeg + cairo
python -m engine.build videos/001-waffle-pod-slab --out out
python -m engine.build videos/001-waffle-pod-slab --out out --frames 10 25   # PNG stills only
```

Publishing (`publish/instagram.py`) retries transient Instagram errors, gives the video a fresh container if
Instagram fails to process it, and checks whether a failed publish call went live before retrying, so it never
double-posts; post.yml logs any live Reel in posted.txt even if a later step failed, retrying the push if another
workflow pushed first. Test the retry logic offline with `python tools/test_publish.py`.

Posting time: posts go out at 7:30pm Melbourne and never at any other time. GitHub starts scheduled runs late (up to
a day), so post.yml is scheduled five times between ~2:45pm and ~7:15pm; the first run that starts within 5 h of
7:30pm builds the video and holds it until 7:30pm, the others stop or wait behind it (a cancelled post run is normal).
A run that can't publish by 7:45pm doesn't post, and the video goes the next evening. Rules and thresholds:
`tools/slot.py` (`LATE_MAX`, `EARLY_MAX`); test them offline with `python tools/test_slot.py`.

The relay (`relay.yml`) keeps that from depending on GitHub's scheduler: every post run that finishes without an error
(posted, or skipped as too early, too late or already posted) starts the relay, which waits (in legs under GitHub's
6 h job limit) and then starts post.yml itself by workflow_dispatch at 5:30pm Melbourne on the next open day
(`RELAY_LEAD`, `RELAY_CUTOFF`). Dispatched runs start within seconds, so the chain posts at 7:30pm every day; the
scheduled runs are the backup that restarts it. A failed post run doesn't relay, so a broken build can't loop. Test the
chain without posting: Actions → Post relay → Run workflow with *test* ticked (no wait, and the post run it starts is a
dry run). A "Post relay" run that's waiting or shows as cancelled (a newer one replaced it) is normal.

## insights.csv

One row per posted Reel, rewritten daily by `publish/insights.py`: likes and comments always; views, reach, shares,
saves and watch time once the token has the insights permission. Timing columns make posts comparable without
hand-adjusting: `post_utc` / `post_mel` (when it actually went live, from the media's timestamp), `late_h` (hours after
the 7:30pm Melbourne slot; GitHub's scheduler sometimes starts the post run hours late), `age_h` (post age at this
fetch), and `first_likes` / `first_age_h` (likes at the post's first fetch that's 8-48 h old, usually ~12 h, kept on every
later run; a manual run right after posting doesn't count, and posts first fetched after 48 h stay blank). The run's job summary lists the last 10 posts with these and warns when the
latest post went out more than 2 h late.

## Rules for content
- Typical Australian details only. Every caption says the engineer's design governs.
- Five hashtags per caption (Instagram's limit), `#trueblueaussiebuilders` last.
- No employer project names, drawings or photos.
- Keep key text out of the bottom ~20% and right edge of the frame (Reels UI covers it).
