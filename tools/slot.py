"""The 7:30pm Melbourne posting slot: posts go out at 7:30pm and at no other time.

GitHub's scheduler starts runs anywhere from minutes to a day late (039 went out at 2:23am), so post.yml starts
several times through the afternoon; the first run that gets going builds the video early and holds it until
7:30pm, and every other run that day finds the post already out (or on its way) and stops.

  python3 tools/slot.py start     # build job: "go", or "skip: <reason>"  (always exits 0)
  python3 tools/slot.py hold      # publish job: waits until 7:30pm, then prints "post" or "skip: <reason>"
  python3 tools/slot.py relay     # relay.yml: prints when to start the next post run (UTC ISO time)

The relay (relay.yml) is what makes the slot dependable: every finished post run (posted, skipped as too early or too
late, or already posted) starts the relay, which waits in <6 h legs and then starts post.yml itself by
workflow_dispatch at 5:30pm Melbourne on the next open day. Dispatched runs start within seconds, so the post no
longer depends on GitHub starting a scheduled run on time; the scheduled runs stay as the backup that restarts the
chain if it ever breaks (a failed post run doesn't relay, so a broken build can't loop).

Rules (Melbourne time, daylight saving handled by the tz database):
  - one post per Melbourne day; a day counts as posted once posted.txt has a line dated that day's slot (UTC date,
    which is the same calendar date at 7:30pm Melbourne all year round)
  - never post more than LATE_MAX after 7:30pm: a run that's too late holds the video for tomorrow's slot
  - a run that starts more than EARLY_MAX before 7:30pm stops (a later scheduled run builds it), so a held job
    never comes near GitHub's 6 h job limit
"""
import datetime as dt, os, subprocess, sys, time
from zoneinfo import ZoneInfo

MEL = ZoneInfo("Australia/Melbourne")
SLOT = (19, 30)
LATE_MAX = dt.timedelta(minutes=15)      # latest a publish may start after 7:30pm
EARLY_MAX = dt.timedelta(hours=5)        # earliest a run may start before 7:30pm (it holds until then)
RELAY_LEAD = dt.timedelta(hours=2)       # the relay starts the post run this long before 7:30pm (build ~12 min)
RELAY_CUTOFF = dt.timedelta(minutes=20)  # later than this before 7:30pm, the relay lines up tomorrow's slot instead
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def slot_for(now):
    """Today's 7:30pm Melbourne slot (as an aware datetime) for the Melbourne date of `now`."""
    m = now.astimezone(MEL)
    return dt.datetime(m.year, m.month, m.day, *SLOT, tzinfo=MEL)


def posted_dates(text):
    out = set()
    for line in text.splitlines():
        parts = line.split()
        if len(parts) >= 2 and not line.startswith("#"):
            out.add(parts[1])
    return out


def decide(now, posted_text, phase):
    """('go'|'post'|'wait'|'skip', reason). phase 'start' (before building) or 'publish' (just before posting)."""
    slot = slot_for(now)
    day = slot.astimezone(dt.timezone.utc).date().isoformat()
    if day in posted_dates(posted_text):
        return "skip", f"already posted for the {slot:%a %d %b} 7:30pm slot"
    if now > slot + LATE_MAX:
        return "skip", (f"{(now - slot).total_seconds() / 3600:.1f} h past the {slot:%a %d %b} 7:30pm slot; "
                        "the video waits for tomorrow's slot")
    if phase == "start":
        if now < slot - EARLY_MAX:
            return "skip", f"too early ({(slot - now).total_seconds() / 3600:.1f} h before 7:30pm); a later run builds it"
        return "go", f"building for the {slot:%a %d %b} 7:30pm slot"
    if now < slot:
        return "wait", f"{(slot - now).total_seconds() / 60:.0f} min until 7:30pm"
    return "post", f"posting in the {slot:%a %d %b} 7:30pm slot"


def relay_target(now, posted_text):
    """When the relay should start the next post run: RELAY_LEAD before the next 7:30pm slot that's still open
    (not posted yet, and at least RELAY_CUTOFF away). May be in the past (start now) on a day nothing has posted."""
    slot = slot_for(now)
    day = slot.astimezone(dt.timezone.utc).date().isoformat()
    if day in posted_dates(posted_text) or now > slot - RELAY_CUTOFF:
        d = slot.date() + dt.timedelta(days=1)
        slot = dt.datetime(d.year, d.month, d.day, *SLOT, tzinfo=MEL)
    return slot - RELAY_LEAD


def latest_posted():
    """posted.txt from the latest main (another run may have posted while this one was building or holding)."""
    try:
        subprocess.run(["git", "fetch", "-q", "origin", "main"], cwd=ROOT, check=True, timeout=120)
        return subprocess.run(["git", "show", "origin/main:posted.txt"], cwd=ROOT, check=True, capture_output=True,
                              text=True).stdout
    except Exception as e:
        print(f"(couldn't fetch the latest posted.txt: {e}; using the checked-out one)", file=sys.stderr)
        p = os.path.join(ROOT, "posted.txt")
        return open(p).read() if os.path.exists(p) else ""


def main():
    phase = sys.argv[1] if len(sys.argv) > 1 else "start"
    now = lambda: dt.datetime.now(dt.timezone.utc)
    if phase == "relay":
        t = relay_target(now(), latest_posted()).astimezone(dt.timezone.utc)
        print(t.strftime("%Y-%m-%dT%H:%M:%SZ"))
        print(f"next post run starts {t.astimezone(MEL):%a %d %b %H:%M} Melbourne "
              f"({(t - now()).total_seconds() / 3600:.1f} h from now)", file=sys.stderr)
        return
    if phase == "start":
        p = os.path.join(ROOT, "posted.txt")
        act, why = decide(now(), open(p).read() if os.path.exists(p) else "", "start")
        print("go" if act == "go" else f"skip: {why}")
        print(why, file=sys.stderr)
        return
    while True:
        act, why = decide(now(), latest_posted(), "publish")
        print(why, file=sys.stderr, flush=True)
        if act != "wait":
            break
        left = (slot_for(now()) - now()).total_seconds()
        time.sleep(max(1.0, min(left, 600.0)))       # re-check every 10 min, then land on 7:30:00
    print("post" if act == "post" else f"skip: {why}")


if __name__ == "__main__":
    main()
