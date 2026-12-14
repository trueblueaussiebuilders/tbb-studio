"""Pull each posted Reel's metrics from the Instagram Graph API into insights.csv.

  python publish/insights.py --out insights.csv

Reads the media IDs in posted.txt (lines starting with # are ignored), asks the API for every
Reels metric in METRICS, skips any metric the API no longer supports (without failing), and
writes one row per video with the video's category / title / hook from its spec for analysis.

Every row also records when the Reel actually went live (from the media's `timestamp`, which needs no insights
permission): post_utc, post_mel (Melbourne local time), late_h (hours after the 7:30pm Melbourne slot; GitHub's
scheduler has started the post run up to ~16 h late), age_h (hours since posting when this fetch ran), and
first_likes / first_age_h: the likes at the post's first fetch that is 8-48 h old (usually the ~12 h one), kept
from the previous CSV on every later run. That makes posts comparable without hand-adjusting for post time and age.

Env: IG_ACCESS_TOKEN, IG_USER_ID (same as publishing).
Needs the insights permission on the token: instagram_business_manage_insights (Instagram login)
or instagram_manage_insights (Facebook login).
"""
import argparse, csv, json, os, re, sys, time, urllib.parse, urllib.request, urllib.error
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import instagram as ig

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Reels insights metrics, in CSV column order. Times come back in milliseconds.
METRICS = ["views", "reach", "likes", "comments", "shares", "saved", "total_interactions",
           "ig_reels_avg_watch_time", "ig_reels_video_view_total_time"]
COLUMNS = ["slug", "category", "title", "hook", "posted", "media_id", "permalink", "fetched_utc",
           "views", "reach", "likes", "comments", "shares", "saved", "total_interactions",
           "avg_watch_s", "total_watch_s", "unsupported", "question",
           "post_utc", "post_mel", "late_h", "age_h", "first_likes", "first_age_h"]
MEL = ZoneInfo("Australia/Melbourne")
SLOT = (19, 30)          # the intended post time, Melbourne local (post.yml's 08:30 UTC cron in daylight saving)
FIRST_MIN_H = 8          # first_likes is the likes at the first fetch at least this old (a manual run right after
FIRST_MAX_H = 48         # posting doesn't count) and younger than this (posts first seen older stay blank)


def parse_ts(ts):
    """Graph API timestamps look like 2026-12-13T23:59:40+0000."""
    try: return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S%z")
    except (TypeError, ValueError): return None


def lateness_h(when):
    """Hours between the intended 7:30pm Melbourne slot and the actual post time (negative = early). Picks the slot
    the post belongs to: the latest one at or before it, unless the post is within 6 h before the next slot."""
    loc = when.astimezone(MEL)
    slot = loc.replace(hour=SLOT[0], minute=SLOT[1], second=0, microsecond=0)
    if slot > loc + timedelta(hours=6): slot -= timedelta(days=1)
    return round((loc - slot).total_seconds() / 3600, 1)


def timing(row, ts, now_dt, prev):
    """Fill post_utc / post_mel / late_h / age_h, and carry (or set) first_likes / first_age_h."""
    when = parse_ts(ts)
    if when:
        row["post_utc"] = when.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
        row["post_mel"] = when.astimezone(MEL).strftime("%Y-%m-%d %H:%M")
        row["late_h"] = lateness_h(when)
        row["age_h"] = round((now_dt - when).total_seconds() / 3600, 1)
    if prev.get("first_likes", "") != "":
        row["first_likes"], row["first_age_h"] = prev["first_likes"], prev.get("first_age_h", "")
    elif row.get("likes", "") != "" and row.get("age_h", "") != "" and FIRST_MIN_H <= row["age_h"] < FIRST_MAX_H:
        row["first_likes"], row["first_age_h"] = row["likes"], row["age_h"]


def previous(path):
    """slug -> row of the CSV this run replaces (empty if there's none)."""
    try:
        with open(path, newline="") as f:
            return {r["slug"]: r for r in csv.DictReader(f) if r.get("slug") and r["slug"] != "slug"}
    except (OSError, csv.Error, KeyError):
        return {}
def permission_hint():
    if ig.token().startswith("EA"):     # Facebook-login token (what this account uses)
        return ("The Instagram token has no insights permission. In the Meta app (developers.facebook.com -> your app), "
                "add the permission 'instagram_manage_insights' (keep instagram_basic, instagram_content_publish, "
                "pages_show_list, pages_read_engagement), generate a new token for the Facebook Page linked to "
                "@trueblueaussiebuilders with that permission ticked, and paste it into the IG_ACCESS_TOKEN repo secret.")
    return ("The Instagram token has no insights permission. In the Meta app (developers.facebook.com -> your app -> "
            "Instagram -> API setup with Instagram login), add the permission 'instagram_business_manage_insights', "
            "then click 'Generate token' for @trueblueaussiebuilders again and paste it into the IG_ACCESS_TOKEN repo secret.")


class ApiError(Exception):
    def __init__(self, code, body):
        self.code, self.body = code, body
        try: self.err = json.loads(body).get("error", {})
        except ValueError: self.err = {}
        super().__init__(f"HTTP {code}: {body[:300]}")

    @property
    def permission(self):
        msg = self.err.get("message", "").lower()
        return self.err.get("code") in (10, 200) or "permission" in msg


def get(path, params):
    params = dict(params, access_token=ig.token())
    url = f"{ig.host()}/{ig.VER}/{path}?" + urllib.parse.urlencode(params)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace").replace(ig.token(), "***")
            if e.code >= 500 and attempt < 2: time.sleep(5 * (attempt + 1)); continue
            raise ApiError(e.code, body)
        except urllib.error.URLError as e:
            if attempt < 2: time.sleep(5 * (attempt + 1)); continue
            raise ApiError(0, f"network error: {e.reason}")


def posted():
    rows = []
    for line in open(os.path.join(ROOT, "posted.txt")):
        if not line.strip() or line.startswith("#"): continue
        parts = line.split()
        if len(parts) >= 3: rows.append((parts[0], parts[1], parts[2]))
    return rows


def spec_info(slug):
    p = os.path.join(ROOT, "videos", slug, "spec.py")
    src = open(p).read() if os.path.exists(p) else ""
    def field(name):
        m = re.search(rf'"{name}":\s*"([^"]*)"', src); return m.group(1) if m else ""
    m = re.search(r'"hook":\s*\[([^\]]*)\]', src)
    hook = " / ".join(re.findall(r'"([^"]*)"', m.group(1))) if m else ""
    return field("category"), field("title"), hook, field("question")


def metrics(mid, unsupported):
    """Ask for all metrics at once; if the API rejects one, fall back to one-by-one and skip the bad ones."""
    want = [m for m in METRICS if m not in unsupported]
    out = {}
    try:
        res = get(f"{mid}/insights", {"metric": ",".join(want)})
        for d in res.get("data", []):
            v = d.get("values", [{}])[0].get("value") if d.get("values") else d.get("total_value", {}).get("value")
            out[d["name"]] = v
        return out
    except ApiError as e:
        if e.permission: raise
    for m in want:
        try:
            res = get(f"{mid}/insights", {"metric": m})
            for d in res.get("data", []):
                out[d["name"]] = d.get("values", [{}])[0].get("value")
        except ApiError as e:
            if e.permission: raise
            unsupported.add(m)
            print(f"  skipping metric {m}: {e.err.get('message', e)}"[:200])
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default=os.path.join(ROOT, "insights.csv"))
    a = ap.parse_args()
    now_dt = datetime.now(timezone.utc)
    now = now_dt.strftime("%Y-%m-%dT%H:%MZ")
    prev = previous(a.out)
    unsupported, rows, no_perm, failed = set(), [], False, 0
    for slug, date, mid in posted():
        cat, title, hook, question = spec_info(slug)
        row = {"slug": slug, "category": cat, "title": title, "hook": hook, "question": question, "posted": date, "media_id": mid,
               "fetched_utc": now}
        try:
            info = get(mid, {"fields": "permalink,like_count,comments_count,timestamp"})
            row["permalink"] = info.get("permalink", "")
            row["likes"], row["comments"] = info.get("like_count", ""), info.get("comments_count", "")
            timing(row, info.get("timestamp"), now_dt, prev.get(slug, {}))
        except ApiError as e:
            print(f"{slug}: media lookup failed: {e}"[:300]); failed += 1
            old = prev.get(slug, {})                       # keep what we knew about the post's timing
            for k in ("post_utc", "post_mel", "late_h", "first_likes", "first_age_h"): row[k] = old.get(k, "")
            rows.append(row); continue
        if not no_perm:
            try:
                m = metrics(mid, unsupported)
                for k in ("views", "reach", "likes", "comments", "shares", "saved", "total_interactions"):
                    if m.get(k) is not None: row[k] = m[k]
                if m.get("ig_reels_avg_watch_time") is not None: row["avg_watch_s"] = round(m["ig_reels_avg_watch_time"] / 1000, 2)
                if m.get("ig_reels_video_view_total_time") is not None:
                    row["total_watch_s"] = round(m["ig_reels_video_view_total_time"] / 1000, 1)
            except ApiError as e:
                no_perm = True
                print(f"insights not permitted: {e}"[:300])
        row["unsupported"] = " ".join(sorted(unsupported))
        rows.append(row)
        print(f"{slug}: views={row.get('views', '-')} reach={row.get('reach', '-')} likes={row.get('likes', '-')} "
              f"shares={row.get('shares', '-')} saved={row.get('saved', '-')} avg_watch_s={row.get('avg_watch_s', '-')} "
              f"posted={row.get('post_mel', '-')} late_h={row.get('late_h', '-')} first_likes={row.get('first_likes', '-')}"
              f"@{row.get('first_age_h', '-')}h")
    with open(a.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS); w.writeheader()
        for r in rows: w.writerow({k: r.get(k, "") for k in COLUMNS})
    print(f"wrote {len(rows)} rows to {a.out}")
    summary(rows)
    if no_perm:
        print(f"::warning::{permission_hint()}")
        summ = os.environ.get("GITHUB_STEP_SUMMARY")
        if summ: open(summ, "a").write(f"**Insights blocked:** {permission_hint()}\n")
    if rows and failed == len(rows):
        sys.exit("Every media lookup failed. Check the IG_ACCESS_TOKEN secret (run the maintenance workflow).")


def summary(rows):
    """Job summary: the last 10 posts with their post time, lateness and first-fetch likes, so a late post is
    visible next to its numbers (warns when the latest post went out more than 2 h late)."""
    recent = [r for r in rows if r.get("post_mel")][-10:]
    if not recent: return
    lines = ["| Post | Category | Posted (Melbourne) | Late (h) | Likes at first fetch | Likes now |", "|---|---|---|---|---|---|"]
    for r in reversed(recent):
        fl = f"{r['first_likes']} at {r['first_age_h']} h" if r.get("first_likes", "") != "" else "-"
        lines.append(f"| {r['slug']} | {r.get('category', '')} | {r['post_mel']} | {r.get('late_h', '')} | {fl} | "
                     f"{r.get('likes', '')} |")
    text = "\n".join(lines) + "\n"
    last = recent[-1]
    if last.get("late_h", "") != "" and float(last["late_h"]) > 2:
        msg = (f"{last['slug']} went out {last['late_h']} h after the 7:30pm Melbourne slot ({last['post_mel']}); "
               "GitHub started the scheduled post run late.")
        print(f"::warning::{msg}"); text = f"**Late post:** {msg}\n\n" + text
    summ = os.environ.get("GITHUB_STEP_SUMMARY")
    if summ: open(summ, "a").write("### Recent posts\n\n" + text)
    else: print(text)


if __name__ == "__main__":
    main()
