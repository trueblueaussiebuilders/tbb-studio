"""Offline tests for publish/instagram.py's retry logic (no network, no real account).

  python tools/test_publish.py

A fake Graph API stands in for urllib: each scenario scripts which calls fail and how, then checks that the Reel is
published exactly once, the media id is written, and permanent errors still stop the job.
"""
import io, json, os, sys, urllib.error, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "publish"))
import instagram as ig

ig.WAIT = ig.BACKOFF = 0
os.environ.update(IG_ACCESS_TOKEN="IGtesttoken123", IG_USER_ID="17841400000000000")
CAPTION = "Every gap in this deck is on purpose."


class FakeAPI:
    """Containers, statuses and published media, with scripted failures: fail[(method, path_kind)] = [err, ...]
    pops one error per matching call (None = succeed). Path kinds: create, status, publish, permalink, list."""
    def __init__(self, fail=None, statuses=None, publish_lands=False):
        self.fail = {k: list(v) for k, v in (fail or {}).items()}
        self.statuses = list(statuses or [])         # status sequence per container, default FINISHED
        self.publish_lands = publish_lands           # a failed publish call still publishes (lost response)
        self.containers, self.published, self.calls = {}, [], []

    def kind(self, method, path):
        if path.endswith("/media_publish"): return "publish"
        if path.endswith("/media"): return "create" if method == "POST" else "list"
        return "status" if path in self.containers else "permalink"

    def __call__(self, req, timeout=None):
        u = urllib.parse.urlparse(req.full_url)
        path = u.path.split("/", 2)[2]
        q = dict(urllib.parse.parse_qsl(u.query or (req.data or b"").decode()))
        method = req.get_method(); kind = self.kind(method, path)
        self.calls.append(kind)
        errs = self.fail.get(kind)
        err = errs.pop(0) if errs else None
        if kind == "publish" and err and self.publish_lands:     # the call fails, but the Reel goes live
            self._publish(q["creation_id"])
        if err == "network": raise urllib.error.URLError("connection reset")
        if err: raise urllib.error.HTTPError(req.full_url, err[0], "err", {}, io.BytesIO(json.dumps(err[1]).encode()))
        if kind == "create":
            cid = f"c{len(self.containers) + 1}"
            self.containers[cid] = self.statuses.pop(0) if self.statuses else "FINISHED"
            return self._resp({"id": cid})
        if kind == "status": return self._resp({"status_code": self.containers[path]})
        if kind == "publish":
            cid = q["creation_id"]
            if self.containers.get(cid) != "FINISHED":
                raise urllib.error.HTTPError(req.full_url, 400, "err", {}, io.BytesIO(
                    b'{"error":{"message":"The media is not ready / already published","code":9007}}'))
            return self._resp({"id": self._publish(cid)})
        if kind == "list":
            return self._resp({"data": [{"id": m, "caption": CAPTION} for m in reversed(self.published)]})
        return self._resp({"permalink": f"https://www.instagram.com/reel/{path}/"})

    def _publish(self, cid):
        self.containers[cid] = "PUBLISHED"; mid = f"m{len(self.published) + 1}"; self.published.append(mid)
        return mid

    @staticmethod
    def _resp(obj):
        r = io.BytesIO(json.dumps(obj).encode()); r.__enter__ = lambda *a: r; r.__exit__ = lambda *a: None
        return r


E500 = (500, {"error": {"message": "An unexpected error has occurred.", "code": 2, "is_transient": True}})
E400 = (400, {"error": {"message": "Invalid parameter", "code": 100}})
E_PERM = (403, {"error": {"message": "Application does not have permission", "code": 10}})


def run(name, api, expect_published=1, expect_exit=False, unknown=False):
    ig.urllib.request.urlopen = api
    idf = "/tmp/_tbb_test_media_id.txt"
    if os.path.exists(idf): os.remove(idf)
    out = sys.stdout; sys.stdout = io.StringIO()
    exited = None
    try:
        ig.post("https://example.org/v.mp4", CAPTION, "https://example.org/c.jpg", idf)
    except (SystemExit, ig.ApiError) as e:
        exited = e
    finally:
        log = sys.stdout.getvalue(); sys.stdout = out
    ok = len(api.published) == expect_published and (exited is not None) == expect_exit
    if not expect_exit:
        mid = open(idf).read() if os.path.exists(idf) else ""
        ok = ok and (mid.startswith("unknown-c") if unknown else mid in api.published)
    print(f"{'PASS' if ok else 'FAIL'}  {name}: published {len(api.published)}x, calls {api.calls}"
          + (f", stopped: {str(exited)[:80]}" if exited else ""))
    if not ok: print(log)
    return ok


results = [
    run("clean run", FakeAPI()),
    run("500 on container create, then OK", FakeAPI(fail={"create": [E500]})),
    run("network drop while polling status", FakeAPI(fail={"status": ["network", E500]})),
    run("Instagram fails to process the video -> fresh container", FakeAPI(statuses=["ERROR", "FINISHED"])),
    run("processing fails 3 times -> stops, nothing posted", FakeAPI(statuses=["ERROR"] * 3), 0, True),
    run("500 on publish, nothing went live -> retried once", FakeAPI(fail={"publish": [E500]})),
    run("publish response lost but Reel went live -> not posted twice",
        FakeAPI(fail={"publish": ["network"]}, publish_lands=True)),
    run("publish 500 but went live, media list fails -> logged as unknown-<container>, not reposted",
        FakeAPI(fail={"publish": [E500], "list": [E500] * 4}, publish_lands=True), unknown=True),
    run("permanent 400 on publish -> stops, no retry", FakeAPI(fail={"publish": [E400]}), 0, True),
    run("permission error on create -> stops at once", FakeAPI(fail={"create": [E_PERM]}), 0, True),
    run("permalink lookup fails after publishing -> still OK", FakeAPI(fail={"permalink": [E500] * 3})),
]
print(f"\n{sum(map(bool, results))}/{len(results)} passed")
sys.exit(0 if all(results) else 1)
