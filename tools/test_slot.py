"""Offline checks for tools/slot.py (the 7:30pm Melbourne posting slot).  python tools/test_slot.py"""
import datetime as dt, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slot import decide, slot_for, relay_target, MEL

U = dt.timezone.utc
def utc(*a): return dt.datetime(*a, tzinfo=U)
POSTED = "# header\n039-steel-house-frame  2026-12-17  18084151073475573\n"

cases = [
    # summer (AEDT, UTC+11): slot = 08:30 UTC
    ("start 3pm AEDT", utc(2026, 12, 18, 4, 0), POSTED, "start", "go"),
    ("start 1pm AEDT (6.5 h early)", utc(2026, 12, 18, 2, 0), POSTED, "start", "skip"),
    ("start 7:40pm AEDT", utc(2026, 12, 18, 8, 40), POSTED, "start", "go"),
    ("start 2:23am next day (the 039 case)", utc(2026, 12, 17, 15, 23), "", "start", "skip"),
    ("start 8pm AEDT", utc(2026, 12, 18, 9, 0), POSTED, "start", "skip"),
    ("publish 7:00pm AEDT waits", utc(2026, 12, 18, 8, 0), POSTED, "publish", "wait"),
    ("publish 7:30:00pm AEDT", utc(2026, 12, 18, 8, 30), POSTED, "publish", "post"),
    ("publish 7:44pm AEDT", utc(2026, 12, 18, 8, 44), POSTED, "publish", "post"),
    ("publish 7:46pm AEDT", utc(2026, 12, 18, 8, 46), POSTED, "publish", "skip"),
    ("already posted today", utc(2026, 12, 18, 8, 30), POSTED + "040-tram-track  2026-12-18  1\n", "publish", "skip"),
    ("already posted today (start)", utc(2026, 12, 18, 6, 0), POSTED + "040-tram-track  2026-12-18  1\n", "start", "skip"),
    # winter (AEST, UTC+10): slot = 09:30 UTC
    ("publish 7:30pm AEST", utc(2027, 6, 18, 9, 30), "", "publish", "post"),
    ("publish 6:30pm AEST waits", utc(2027, 6, 18, 8, 30), "", "publish", "wait"),
    ("start 2pm AEST (5.5 h early)", utc(2027, 6, 18, 4, 0), "", "start", "skip"),
]
bad = 0
for name, now, posted, phase, want in cases:
    got, why = decide(now, posted, phase)
    ok = got == want
    bad += not ok
    print(f"{'ok ' if ok else 'BAD'} {name}: {got} ({why})")
# relay: when the next post run gets started (5:30pm Melbourne on the next open day)
relay_cases = [
    ("relay at 10pm AEDT (late cron run): tomorrow 5:30pm", utc(2026, 12, 18, 11, 0), POSTED, utc(2026, 12, 19, 6, 30)),
    ("relay at 2:23am AEDT: today 5:30pm", utc(2026, 12, 18, 15, 23), POSTED, utc(2026, 12, 19, 6, 30)),
    ("relay at 3pm AEDT: today 5:30pm", utc(2026, 12, 19, 4, 0), POSTED, utc(2026, 12, 19, 6, 30)),
    ("relay at 6pm AEDT, nothing posted: now-ish (target passed)", utc(2026, 12, 19, 7, 0), POSTED, utc(2026, 12, 19, 6, 30)),
    ("relay at 7:15pm AEDT: too close, tomorrow", utc(2026, 12, 19, 8, 15), POSTED, utc(2026, 12, 20, 6, 30)),
    ("relay right after the 7:30pm post: tomorrow", utc(2026, 12, 19, 8, 31), POSTED + "040-tram-track  2026-12-19  1\n",
     utc(2026, 12, 20, 6, 30)),
    ("relay 4pm, already posted today (odd): tomorrow", utc(2026, 12, 19, 5, 0), POSTED + "040-tram-track  2026-12-19  1\n",
     utc(2026, 12, 20, 6, 30)),
    ("relay across DST end (5 Apr 2027 slot is AEST)", utc(2027, 4, 4, 10, 0), "", utc(2027, 4, 5, 7, 30)),
    ("relay winter 9pm AEST: tomorrow 5:30pm AEST", utc(2027, 6, 18, 11, 0), "", utc(2027, 6, 19, 7, 30)),
]
for name, now, posted, want in relay_cases:
    got = relay_target(now, posted).astimezone(U)
    ok = got == want
    bad += not ok
    wait = (got - now).total_seconds() / 3600
    print(f"{'ok ' if ok else 'BAD'} {name}: {got:%Y-%m-%d %H:%M} UTC (wait {wait:.1f} h)")
for d in (utc(2026, 12, 18, 3), utc(2027, 6, 18, 3)):          # slot is 7:30pm local both sides of DST
    s = slot_for(d)
    assert (s.astimezone(MEL).hour, s.astimezone(MEL).minute) == (19, 30)
    print(f"ok  slot {s.astimezone(U):%Y-%m-%d %H:%M} UTC")
sys.exit(1 if bad else 0)
