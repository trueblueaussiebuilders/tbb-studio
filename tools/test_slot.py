"""Offline checks for tools/slot.py (the 7:30pm Melbourne posting slot).  python tools/test_slot.py"""
import datetime as dt, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slot import decide, slot_for, MEL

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
for d in (utc(2026, 12, 18, 3), utc(2027, 6, 18, 3)):          # slot is 7:30pm local both sides of DST
    s = slot_for(d)
    assert (s.astimezone(MEL).hour, s.astimezone(MEL).minute) == (19, 30)
    print(f"ok  slot {s.astimezone(U):%Y-%m-%d %H:%M} UTC")
sys.exit(1 if bad else 0)
