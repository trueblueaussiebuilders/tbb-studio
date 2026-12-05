"""Publish a Reel via the Instagram API with Instagram Login.

  python publish/instagram.py post --video-url URL --caption-file FILE   -> prints media id
  python publish/instagram.py refresh --out FILE                          -> writes refreshed token to FILE
  python publish/instagram.py check                                        -> confirms token + account

Env: IG_ACCESS_TOKEN, IG_USER_ID
"""
import argparse, json, os, sys, time, urllib.parse, urllib.request, urllib.error

def host():
    """Instagram-login tokens (IG...) use graph.instagram.com; Facebook/unified-login tokens (EA...) use graph.facebook.com."""
    if os.environ.get("IG_HOST"): return os.environ["IG_HOST"]
    return "https://graph.facebook.com" if token().startswith("EA") else "https://graph.instagram.com"
VER = os.environ.get("IG_GRAPH_VERSION", "v26.0")


def token():
    # tolerate stray whitespace / quotes from copy-paste into GitHub secrets
    return os.environ.get("IG_ACCESS_TOKEN", "").strip().strip('"').strip("'").strip()


def diagnose():
    t = token(); uid = os.environ.get("IG_USER_ID", "").strip()
    kind = {"IG": "Instagram-login token", "EA": "Facebook/unified-login token"}.get(t[:2], "unrecognised")
    print(f"token: starts '{t[:2]}', length {len(t)}, looks like {kind}; contains spaces: {' ' in t}")
    print(f"user id: length {len(uid)}, all digits: {uid.isdigit()}")


TRANSIENT_HTTP = {429, 500, 502, 503, 504}
TRANSIENT_CODES = {1, 2, 4, 17, 341}       # Graph API "unknown/temporary/rate limit" error codes
CONTAINER_TRIES = 3                        # fresh containers when Instagram fails to process the video
PUBLISH_TRIES = 3
WAIT = 10                                  # s between container status checks (tests set 0)
BACKOFF = 15                               # s, grows with each retry (tests set 0)


class ApiError(Exception):
    """A Graph API call that failed. `transient` = worth retrying (5xx, rate limit, network, is_transient)."""
    def __init__(self, path, code, body, transient):
        self.path, self.code, self.body, self.transient = path, code, body, transient
        super().__init__(f"Instagram API error {code} on {path}: {body}")


def _transient(code, body):
    if code in TRANSIENT_HTTP: return True
    try: err = json.loads(body).get("error", {})
    except ValueError: return False
    return bool(err.get("is_transient")) or err.get("code") in TRANSIENT_CODES


def call(method, path, params, versioned=True, tries=1):
    """One Graph API call. `tries` > 1 retries transient failures (only for calls that are safe to repeat)."""
    params = dict(params, access_token=token())
    url = f"{host()}/{VER}/{path}" if versioned else f"{host()}/{path}"
    data = None
    if method in ("GET", "DELETE"):
        url += "?" + urllib.parse.urlencode(params)
    else:
        data = urllib.parse.urlencode(params).encode()
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, method=method), timeout=120) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")
            body = body.replace(token(), "***") if token() else body
            err = ApiError(path, e.code, body, _transient(e.code, body))
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
            err = ApiError(path, "network", str(getattr(e, "reason", e)), True)
        if not err.transient or attempt == tries - 1: raise err
        print(f"retrying {path} after transient error ({err.code}): {err.body[:200]}")
        time.sleep(BACKOFF * (attempt + 1))


def _wait(cid):
    """Container status once Instagram has processed the video: FINISHED, ERROR, EXPIRED or TIMEOUT."""
    for _ in range(60):                       # up to ~10 min for Instagram to fetch + process the video
        st = call("GET", cid, {"fields": "status_code,status"}, tries=4)
        code = st.get("status_code"); print("status", code)
        if code in ("FINISHED", "ERROR", "EXPIRED", "PUBLISHED"): return code, st
        time.sleep(WAIT)
    return "TIMEOUT", {}


def _find_published(uid, caption):
    """Media id of the Reel just published with this caption (the publish call failed, but it went through)."""
    try:
        res = call("GET", f"{uid}/media", {"fields": "id,caption,timestamp", "limit": 5}, tries=4)
        for m in res.get("data", []):
            if (m.get("caption") or "").strip() == caption.strip(): return m["id"]
    except ApiError as e:
        print(f"::warning::couldn't list recent media: {e}"[:300])
    return None


def post(video_url, caption, cover_url=None, id_file=None):
    """Publish a Reel. Retries are safe: a container is only ever published once, a failed processing run gets a
    fresh container (an unpublished container just expires), and a failed publish call checks whether the Reel went
    live anyway before trying again, so a flaky response never double-posts. Once it is live, nothing that follows
    (permalink lookup) can fail the job: a live Reel that isn't logged in posted.txt would be posted again tomorrow."""
    uid = os.environ["IG_USER_ID"].strip()
    params = {"media_type": "REELS", "video_url": video_url, "caption": caption, "share_to_feed": "true"}
    if cover_url: params["cover_url"] = cover_url
    for n in range(1, CONTAINER_TRIES + 1):
        cid = call("POST", f"{uid}/media", params, tries=3)["id"]      # an unused container is harmless
        print("container", cid)
        code, st = _wait(cid)
        if code == "FINISHED": break
        msg = f"container {cid} {code.lower()}: {st}"
        if n == CONTAINER_TRIES: sys.exit(f"{msg} (gave up after {n} containers)")
        print(f"::warning::{msg}; trying a fresh container ({n + 1}/{CONTAINER_TRIES})")
        time.sleep(BACKOFF * n)
    mid = None
    for n in range(1, PUBLISH_TRIES + 1):
        try:
            mid = call("POST", f"{uid}/media_publish", {"creation_id": cid})["id"]
            break
        except ApiError as e:
            print(f"publish attempt {n} failed: {e}"[:400])
            try: code = call("GET", cid, {"fields": "status_code"}, tries=4).get("status_code")
            except ApiError as e2: code = None; print(f"couldn't check the container: {e2}"[:300])
            if code == "PUBLISHED":                # it went live despite the error: never publish it twice
                mid = _find_published(uid, caption) or f"unknown-{cid}"
                print(f"::warning::publish call failed but the Reel is live (media {mid})")
                break
            if code is None or not e.transient or n == PUBLISH_TRIES:
                raise
            time.sleep(BACKOFF * n)
    if id_file: open(id_file, "w").write(mid)  # written before anything else can fail
    try:
        link = "" if mid.startswith("unknown-") else call("GET", mid, {"fields": "permalink"}, tries=3).get("permalink", "")
    except ApiError as e:
        link = ""; print(f"::warning::published, but the permalink lookup failed: {e}"[:300])
    print("published", mid, link)
    return mid


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("post"); p.add_argument("--video-url", required=True); p.add_argument("--caption-file", required=True)
    p.add_argument("--id-file"); p.add_argument("--cover-url")
    r = sub.add_parser("refresh"); r.add_argument("--out", required=True)
    sub.add_parser("check")
    d = sub.add_parser("delete"); d.add_argument("media_ids", nargs="+")
    a = ap.parse_args()
    if a.cmd == "post":
        post(a.video_url, open(a.caption_file).read().strip(), a.cover_url, a.id_file)
    elif a.cmd == "refresh":
        if token().startswith("EA"):
            print("Facebook/unified-login token: no self-refresh endpoint; check expiry in the 'check' output.")
            return
        res = call("GET", "refresh_access_token", {"grant_type": "ig_refresh_token"}, versioned=False)
        open(a.out, "w").write(res["access_token"])
        print("token refreshed, expires in", res.get("expires_in"), "s")
    elif a.cmd == "delete":
        for mid in a.media_ids:
            print(mid, call("DELETE", mid.strip(), {}))
    elif a.cmd == "check":
        diagnose()
        uid = os.environ["IG_USER_ID"].strip()
        if token().startswith("EA"):
            try:
                d = call("GET", "debug_token", {"input_token": token()}).get("data", {})
                exp = d.get("expires_at", 0)
                print(f"token type: {d.get('type')}, valid: {d.get('is_valid')}, expires: "
                      f"{'never' if exp == 0 else time.strftime('%Y-%m-%d', time.gmtime(exp))}, scopes: {d.get('scopes')}")
            except ApiError as e:
                print("(couldn't inspect token)", str(e)[:200])
            me = call("GET", uid, {"fields": "username,name"})
            print("connected:", me.get("username"), "user_id", uid)
        else:
            me = call("GET", "me", {"fields": "user_id,username,account_type"})
            print("connected:", me.get("username"), me.get("account_type"), "user_id", me.get("user_id"))
        lim = call("GET", f"{os.environ['IG_USER_ID'].strip()}/content_publishing_limit", {"fields": "quota_usage,config"})
        print("publishing limit:", lim)


if __name__ == "__main__":
    try:
        main()
    except ApiError as e:
        sys.exit(str(e))
