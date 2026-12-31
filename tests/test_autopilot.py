"""Offline tests: every HTTP call is simulated, nothing reaches YouTube, Instagram or GitHub."""
import datetime as dt
import importlib
import json
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parents[1]


class FakeResponse:
    def __init__(self, status=200, body=None, headers=None):
        self.status_code = status
        self._body = body if body is not None else {}
        self.headers = headers or {}
        self.content = json.dumps(self._body).encode()
        self.text = json.dumps(self._body)

    def json(self):
        return self._body

    def iter_content(self, n):
        yield b"video-bytes"


class Router:
    """Answers HTTP calls from a list of (method, url-substring, response-or-function)."""

    def __init__(self, routes):
        self.routes = routes
        self.calls = []

    def __call__(self, method, url, **kw):
        self.calls.append((method, url, kw))
        for m, part, resp in self.routes:
            if m == method and part in url:
                return resp(method, url, kw) if callable(resp) else resp
        raise AssertionError(f"chiamata inattesa {method} {url}")


def fresh_env(tmp):
    """Point the package at a temporary repository and reload every module."""
    os.environ["AUTOPILOT_ROOT"] = str(tmp)
    os.environ.pop("GITHUB_ACTIONS", None)
    for name in [m for m in sys.modules if m == "autopilot" or m.startswith("autopilot.")]:
        del sys.modules[name]
    sys.path.insert(0, str(HERE))
    mods = types.SimpleNamespace()
    for name in ("common", "state", "youtube", "instagram", "publish", "stats", "check"):
        setattr(mods, name, importlib.import_module(f"autopilot.{name}"))
    return mods


def make_repo(cfg=None):
    tmp = Path(tempfile.mkdtemp())
    (tmp / "queue").mkdir()
    (tmp / "stats").mkdir()
    (tmp / "state").mkdir()
    base = {"mode": "approval", "timezone": "Europe/Rome", "platforms": ["youtube", "instagram"],
            "media_base_url": "https://media.example/x", "instagram_api_version": "v25.0"}
    base.update(cfg or {})
    (tmp / "autopilot.json").write_text(json.dumps(base))
    return tmp


def item(id_="d99_test", when="2026-12-08T18:30:00+01:00", approved=False, **extra):
    data = {"id": id_, "video": f"{id_}.mp4", "cover": f"{id_}.jpg", "duration_s": 60.0, "publish_at": when,
            "approved": approved, "platforms": ["youtube", "instagram"],
            "youtube": {"title": "T" * 120, "description": "desc", "tags": ["a", "b"], "category_id": "27"},
            "instagram": {"caption": "caption"}}
    data.update(extra)
    return data


SECRETS = {"YT_CLIENT_ID": "cid", "YT_CLIENT_SECRET": "csecret", "YT_REFRESH_TOKEN": "rtoken",
           "IG_TOKEN": "igtoken", "STATE_KEY": "una frase lunga e segreta per la prova"}


class QueueTests(unittest.TestCase):
    def setUp(self):
        self.repo = make_repo()
        self.m = fresh_env(self.repo)
        self.after = dt.datetime(2026, 12, 8, 18, 0, tzinfo=dt.timezone.utc)   # 19:00 in Rome
        self.before = dt.datetime(2026, 12, 8, 17, 0, tzinfo=dt.timezone.utc)  # 18:00 in Rome

    def write(self, it):
        self.m.common.save_json(self.repo / "queue" / f"{it['id']}.json", it)

    def test_approval_mode_waits_for_ok(self):
        self.write(item(approved=False))
        self.assertEqual(self.m.publish.due_items(self.m.common.config(), self.after), [])
        self.write(item(approved=True))
        due = self.m.publish.due_items(self.m.common.config(), self.after)
        self.assertEqual(due[0][2], ["youtube", "instagram"])

    def test_not_before_time(self):
        self.write(item(approved=True))
        self.assertEqual(self.m.publish.due_items(self.m.common.config(), self.before), [])

    def test_auto_mode_needs_no_ok(self):
        self.repo = make_repo({"mode": "auto"})
        self.m = fresh_env(self.repo)
        self.write(item(approved=False))
        self.assertEqual(len(self.m.publish.due_items(self.m.common.config(), self.after)), 1)

    def test_hold_stops_even_in_auto_mode(self):
        self.repo = make_repo({"mode": "auto"})
        self.m = fresh_env(self.repo)
        self.write(item(hold=True))
        self.assertEqual(self.m.publish.due_items(self.m.common.config(), self.after), [])

    def test_done_platform_never_again_and_three_errors_stop(self):
        errs = [{"platform": "instagram", "at": "x", "error": "e"}] * 3
        self.write(item(approved=True, status={"youtube": {"id": "y", "url": "u"}}, errors=errs))
        self.assertEqual(self.m.publish.due_items(self.m.common.config(), self.after), [])

    def test_publish_one_records_success_and_failure(self):
        it = item(approved=True)
        path = self.repo / "queue" / "d99_test.json"
        self.write(it)
        with mock.patch.object(self.m.common, "requests") as req, \
                mock.patch.object(self.m.publish.youtube, "upload", return_value={"id": "yt1", "url": "https://yt/1"}), \
                mock.patch.object(self.m.publish.instagram, "publish", side_effect=RuntimeError("video rifiutato")):
            req.request.return_value = FakeResponse(200)
            req.RequestException = Exception
            fails = self.m.publish.publish_one(self.m.common.config(), path, it, ["youtube", "instagram"])
        saved = json.loads(path.read_text())
        self.assertEqual(fails, 1)
        self.assertEqual(saved["status"]["youtube"]["id"], "yt1")
        self.assertEqual(saved["errors"][0]["platform"], "instagram")
        due = self.m.publish.due_items(self.m.common.config(), self.after)
        self.assertEqual(due[0][2], ["instagram"])  # YouTube is not uploaded a second time

    def test_youtube_uploaded_ahead_only_inside_the_window(self):
        self.repo = make_repo({"mode": "auto", "youtube_schedule_ahead_hours": 48})
        self.m = fresh_env(self.repo)
        now = dt.datetime(2026, 12, 15, 13, 0, tzinfo=dt.timezone.utc)
        self.write(item("d1_soon", when="2026-12-16T18:30:00+01:00"))     # 28.5 h ahead: YouTube only, scheduled
        self.write(item("d2_far", when="2026-12-18T18:30:00+01:00"))      # 76.5 h ahead: not yet
        self.write(item("d3_close", when="2026-12-15T14:10:00+01:00"))    # 10 min ahead: wait for its time
        due = {it["id"]: todo for _, it, todo in self.m.publish.due_items(self.m.common.config(), now)}
        self.assertEqual(due, {"d1_soon": ["youtube"]})

    def test_a_reel_can_have_its_own_window(self):
        self.repo = make_repo({"mode": "auto", "youtube_schedule_ahead_hours": 48})
        self.m = fresh_env(self.repo)
        now = dt.datetime(2026, 12, 15, 13, 0, tzinfo=dt.timezone.utc)
        self.write(item("d1_short", when="2026-12-16T18:30:00+01:00", youtube_ahead_hours=26))   # 28.5 h ahead: not yet
        self.write(item("d2_in", when="2026-12-16T15:30:00+01:00", youtube_ahead_hours=26))      # 25.5 h ahead: upload
        self.write(item("d3_default", when="2026-12-16T18:30:00+01:00"))                         # 28.5 h, usual window: upload
        due = {it["id"]: todo for _, it, todo in self.m.publish.due_items(self.m.common.config(), now)}
        self.assertEqual(due, {"d2_in": ["youtube"], "d3_default": ["youtube"]})

    def test_no_window_keeps_the_old_behaviour(self):
        self.repo = make_repo({"mode": "auto"})
        self.m = fresh_env(self.repo)
        now = dt.datetime(2026, 12, 15, 13, 0, tzinfo=dt.timezone.utc)
        self.write(item("d1_soon", when="2026-12-16T18:30:00+01:00"))
        self.assertEqual(self.m.publish.due_items(self.m.common.config(), now), [])

    def test_publish_one_scheduled_keeps_the_planned_time(self):
        self.repo = make_repo({"mode": "auto", "youtube_schedule_ahead_hours": 48})
        self.m = fresh_env(self.repo)
        it = item("d1_soon", when="2026-12-16T18:30:00+01:00")
        path = self.repo / "queue" / "d1_soon.json"
        self.write(it)
        now = dt.datetime(2026, 12, 15, 13, 0, tzinfo=dt.timezone.utc)
        up = mock.Mock(return_value={"id": "yt9", "url": "https://yt/9", "scheduled_for": "2026-12-16T17:30:00Z"})
        with mock.patch.object(self.m.common, "requests") as req, mock.patch.object(self.m.publish.youtube, "upload", up):
            req.request.return_value = FakeResponse(200)
            req.RequestException = Exception
            fails = self.m.publish.publish_one(self.m.common.config(), path, it, ["youtube"], now)
        self.assertEqual(fails, 0)
        self.assertEqual(up.call_args.kwargs["publish_at"], dt.datetime.fromisoformat("2026-12-16T18:30:00+01:00"))
        saved = json.loads(path.read_text())["status"]["youtube"]
        self.assertEqual(saved["published_at"], "2026-12-16T18:30:00+01:00")
        self.assertIn("uploaded_at", saved)
        self.assertEqual(self.m.publish.due_items(self.m.common.config(), now), [])   # never uploaded twice


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.repo = make_repo()
        self.m = fresh_env(self.repo)
        self.env = mock.patch.dict(os.environ, SECRETS)
        self.env.start()
        self.sleep = mock.patch("time.sleep")
        self.sleep.start()

    def tearDown(self):
        self.env.stop()
        self.sleep.stop()

    def route(self, routes):
        router = Router(routes)
        patcher = mock.patch.object(self.m.common.requests, "request", side_effect=router)
        patcher.start()
        self.addCleanup(patcher.stop)
        return router

    def test_youtube_upload(self):
        video = self.repo / "v.mp4"
        video.write_bytes(b"0" * 1000)
        router = self.route([
            ("POST", "oauth2.googleapis.com/token", FakeResponse(200, {"access_token": "at"})),
            ("POST", "upload/youtube/v3/videos", FakeResponse(200, {}, {"Location": "https://up/session"})),
            ("PUT", "https://up/session", FakeResponse(200, {"id": "abc123"})),
        ])
        res = self.m.youtube.upload(video, item()["youtube"])
        self.assertEqual(res, {"id": "abc123", "url": "https://www.youtube.com/shorts/abc123"})
        body = json.loads(router.calls[1][2]["data"])
        self.assertEqual(len(body["snippet"]["title"]), 100)
        self.assertEqual(body["status"]["privacyStatus"], "public")
        self.assertFalse(body["status"]["selfDeclaredMadeForKids"])
        self.assertEqual(router.calls[2][2]["headers"]["Content-Length"], "1000")

    def test_youtube_upload_scheduled(self):
        video = self.repo / "v.mp4"
        video.write_bytes(b"0" * 10)
        router = self.route([
            ("POST", "oauth2.googleapis.com/token", FakeResponse(200, {"access_token": "at"})),
            ("POST", "upload/youtube/v3/videos", FakeResponse(200, {}, {"Location": "https://up/session"})),
            ("PUT", "https://up/session", FakeResponse(200, {"id": "sch1"})),
        ])
        when = dt.datetime.fromisoformat("2026-12-16T23:30:00+01:00")
        res = self.m.youtube.upload(video, item()["youtube"], synthetic=True, publish_at=when)
        body = json.loads(router.calls[1][2]["data"])
        self.assertEqual(body["status"]["privacyStatus"], "private")
        self.assertEqual(body["status"]["publishAt"], "2026-12-16T22:30:00Z")
        self.assertTrue(body["status"]["containsSyntheticMedia"])
        self.assertEqual(res["scheduled_for"], "2026-12-16T22:30:00Z")

    def test_youtube_expired_key_message(self):
        self.route([("POST", "oauth2.googleapis.com/token", FakeResponse(400, {"error": "invalid_grant"}))])
        with self.assertRaises(self.m.common.ApiError) as ctx:
            self.m.youtube.access_token()
        self.assertIn("scaduta", str(ctx.exception))

    def test_youtube_stats(self):
        self.route([
            ("POST", "oauth2.googleapis.com/token", FakeResponse(200, {"access_token": "at"})),
            ("GET", "youtube/v3/channels", FakeResponse(200, {"items": [{"id": "UC1", "status": {"privacyStatus": "public"},
                                                             "statistics": {"videoCount": "3"}}]})),
            ("GET", "youtube/v3/videos", FakeResponse(200, {"items": [
                {"id": "abc", "statistics": {"viewCount": "1500", "likeCount": "90", "commentCount": "7"}}]})),
            ("GET", "youtubeanalytics", FakeResponse(200, {
                "columnHeaders": [{"name": n} for n in ["views", "estimatedMinutesWatched", "averageViewDuration",
                                                         "averageViewPercentage", "likes", "comments", "shares",
                                                         "subscribersGained"]],
                "rows": [[1400, 700.5, 30, 49.2, 88, 7, 12, 3]]})),
        ])
        out = self.m.youtube.stats([("abc", "2026-12-08")])
        self.assertEqual(out["abc"]["views"], 1500)
        self.assertEqual(out["abc"]["avg_view_pct"], 49.2)
        self.assertEqual(out["abc"]["subs_gained"], 3)

    def test_youtube_channel_status_failure_keeps_numbers(self):
        self.route([
            ("POST", "oauth2.googleapis.com/token", FakeResponse(200, {"access_token": "at"})),
            ("GET", "youtube/v3/channels", FakeResponse(403, {"error": {"message": "insufficientPermissions"}})),
            ("GET", "youtube/v3/videos", FakeResponse(200, {"items": [
                {"id": "abc", "statistics": {"viewCount": "15", "likeCount": "1", "commentCount": "0"},
                 "status": {"privacyStatus": "public"}}]})),
            ("GET", "youtubeanalytics", FakeResponse(200, {"rows": []})),
        ])
        out = self.m.youtube.stats([("abc", "2026-12-10")])
        self.assertEqual(out["abc"]["views"], 15)
        self.assertEqual(out["abc"]["privacy"], "public")

    def test_youtube_engaged_views_separate_call(self):
        def analytics(method, url, kw):
            if kw["params"]["metrics"] == "engagedViews":
                return FakeResponse(200, {"columnHeaders": [{"name": "engagedViews"}], "rows": [[700]]})
            return FakeResponse(200, {
                "columnHeaders": [{"name": n} for n in ["views", "estimatedMinutesWatched", "averageViewDuration",
                                                         "averageViewPercentage", "likes", "comments", "shares",
                                                         "subscribersGained"]],
                "rows": [[1400, 700.5, 30, 49.2, 88, 7, 12, 3]]})
        self.route([
            ("POST", "oauth2.googleapis.com/token", FakeResponse(200, {"access_token": "at"})),
            ("GET", "youtube/v3/channels", FakeResponse(200, {"items": [{"id": "UC1", "status": {"privacyStatus": "public"},
                                                             "statistics": {"videoCount": "3"}}]})),
            ("GET", "youtube/v3/videos", FakeResponse(200, {"items": [
                {"id": "abc", "statistics": {"viewCount": "1500", "likeCount": "90", "commentCount": "7"}}]})),
            ("GET", "youtubeanalytics", analytics),
        ])
        out = self.m.youtube.stats([("abc", "2026-12-08")])
        self.assertEqual(out["abc"]["engaged_views"], 700)
        self.assertEqual(out["abc"]["engaged_pct"], 50.0)    # 700 of the 1,400 Analytics views
        self.assertEqual(out["abc"]["avg_view_pct"], 49.2)
        self.assertNotIn("_an_views", out["abc"])

    def test_youtube_engaged_views_failure_keeps_other_numbers(self):
        def analytics(method, url, kw):
            if kw["params"]["metrics"] == "engagedViews":
                return FakeResponse(400, {"error": {"message": "Unknown identifier (engagedViews)"}})
            return FakeResponse(200, {"columnHeaders": [{"name": "views"}, {"name": "averageViewDuration"}],
                                      "rows": [[100, 20]]})
        self.route([
            ("POST", "oauth2.googleapis.com/token", FakeResponse(200, {"access_token": "at"})),
            ("GET", "youtube/v3/channels", FakeResponse(200, {"items": []})),
            ("GET", "youtube/v3/videos", FakeResponse(200, {"items": [{"id": "abc", "statistics": {"viewCount": "120"}}]})),
            ("GET", "youtubeanalytics", analytics),
        ])
        out = self.m.youtube.stats([("abc", "2026-12-08")])
        self.assertEqual(out["abc"]["views"], 120)
        self.assertEqual(out["abc"]["avg_view_s"], 20.0)
        self.assertNotIn("engaged_views", out["abc"])

    def test_instagram_publish(self):
        polls = iter([{"status_code": "IN_PROGRESS"}, {"status_code": "FINISHED"}])
        router = self.route([
            ("GET", "/me", FakeResponse(200, {"user_id": "1789", "username": "testdistinto"})),
            ("POST", "/1789/media_publish", FakeResponse(200, {"id": "M1"})),
            ("POST", "/1789/media", FakeResponse(200, {"id": "C1"})),
            ("GET", "/C1", lambda m, u, kw: FakeResponse(200, next(polls))),
            ("GET", "/M1", FakeResponse(200, {"permalink": "https://www.instagram.com/reel/abc/"})),
        ])
        res = self.m.instagram.publish(self.m.common.config(), "https://media.example/x/v.mp4", "cap",
                                       cover_url="https://media.example/x/c.jpg", poll_s=0)
        self.assertEqual(res, {"id": "M1", "url": "https://www.instagram.com/reel/abc/"})
        create = [c for c in router.calls if c[1].endswith("/1789/media")][0][2]["data"]
        self.assertEqual(create["media_type"], "REELS")
        self.assertEqual(create["video_url"], "https://media.example/x/v.mp4")
        self.assertEqual(create["cover_url"], "https://media.example/x/c.jpg")

    def test_instagram_publish_ai_label(self):
        polls = iter([{"status_code": "FINISHED"}])
        router = self.route([
            ("GET", "/me", FakeResponse(200, {"user_id": "1789", "username": "testdistinto"})),
            ("POST", "/1789/media_publish", FakeResponse(200, {"id": "M1"})),
            ("POST", "/1789/media", FakeResponse(200, {"id": "C1"})),
            ("GET", "/C1", lambda m, u, kw: FakeResponse(200, next(polls))),
            ("GET", "/M1", FakeResponse(200, {"permalink": "https://www.instagram.com/reel/abc/", "is_ai_generated": True})),
        ])
        res = self.m.instagram.publish(self.m.common.config(), "https://media.example/x/v.mp4", "cap", poll_s=0,
                                       synthetic=True)
        create = [c for c in router.calls if c[1].endswith("/1789/media")][0][2]["data"]
        self.assertEqual(create["is_ai_generated"], "true")
        self.assertEqual(res["ai_label"], True)

    def test_instagram_label_refused_publishes_nothing(self):
        router = self.route([
            ("GET", "/me", FakeResponse(200, {"user_id": "1789"})),
            ("POST", "/1789/media", FakeResponse(400, {"error": {"message": "Unsupported parameter is_ai_generated"}})),
        ])
        with self.assertRaises(self.m.common.ApiError):
            self.m.instagram.publish(self.m.common.config(), "u", "c", poll_s=0, synthetic=True)
        self.assertFalse([c for c in router.calls if c[1].endswith("/media_publish")])

    def test_instagram_rejected_video(self):
        self.route([
            ("GET", "/me", FakeResponse(200, {"user_id": "1789"})),
            ("POST", "/1789/media", FakeResponse(200, {"id": "C1"})),
            ("GET", "/C1", FakeResponse(200, {"status_code": "ERROR", "status": "formato non valido"})),
        ])
        with self.assertRaises(self.m.common.ApiError):
            self.m.instagram.publish(self.m.common.config(), "u", "c", poll_s=0)

    def test_instagram_insights_skips_unknown_metric(self):
        def answer(method, url, kw):
            metric = kw["params"]["metric"]
            if "," in metric:
                return FakeResponse(400, {"error": {"message": "metric not supported"}})
            if metric == "ig_reels_video_view_total_time":
                return FakeResponse(400, {"error": {"message": "metric not supported"}})
            value = {"views": 2000, "reach": 1500, "likes": 120, "comments": 9, "shares": 30, "saved": 41,
                     "total_interactions": 200, "ig_reels_avg_watch_time": 21500}[metric]
            return FakeResponse(200, {"data": [{"name": metric, "values": [{"value": value}]}]})
        self.route([("GET", "/insights", answer)])
        out = self.m.instagram.insights(self.m.common.config(), "M1")
        self.assertEqual(out["views"], 2000)
        self.assertEqual(out["saves"], 41)
        self.assertEqual(out["avg_view_s"], 21.5)
        self.assertNotIn("minutes_watched", out)

    def test_state_roundtrip_and_wrong_key(self):
        self.m.state.save("ig_token", "nuovo-token")
        self.assertEqual(self.m.state.load("ig_token"), "nuovo-token")
        self.assertNotIn(b"nuovo-token", (self.repo / "state" / "ig_token.enc").read_bytes())
        with mock.patch.dict(os.environ, {"STATE_KEY": "chiave diversa"}):
            self.assertIsNone(self.m.state.load("ig_token"))

    def test_stats_table(self):
        it = item(approved=True, status={
            "youtube": {"id": "abc", "url": "https://www.youtube.com/shorts/abc", "published_at": "2026-12-08T17:37:10+00:00"},
            "instagram": {"id": "M1", "url": "https://www.instagram.com/reel/abc/", "published_at": "2026-12-08T17:39:00+00:00"}})
        self.m.common.save_json(self.repo / "queue" / "d99_test.json", it)
        with mock.patch.object(self.m.stats.youtube, "stats", return_value={"abc": {"views": 1500, "avg_view_s": 30.0, "avg_view_pct": 49.2}}), \
                mock.patch.object(self.m.stats.instagram, "insights", return_value={"views": 2000, "avg_view_s": 21.5, "saves": 41}):
            rows = self.m.stats.collect(self.m.common.config())
            self.m.stats.write(rows, "2026-12-09 05:20")
        ig = [r for r in rows if r["platform"] == "instagram"][0]
        self.assertEqual(ig["avg_view_pct"], 35.8)  # 21.5 s of a 60 s reel
        table = (self.repo / "stats" / "README.md").read_text()
        self.assertIn("| [d99_test](https://www.youtube.com/shorts/abc) | YouTube |", table)
        self.assertIn("1.500", table)
        self.assertTrue((self.repo / "stats" / "history.csv").exists())

    def test_stats_new_columns_and_old_history_rewritten(self):
        (self.repo / "stats" / "history.csv").write_text(
            "at,reel,platform,published,views,reach,avg_view_s,avg_view_pct,minutes_watched,likes,comments,shares,"
            "saves,subs_gained,url\n2026-12-08 21:15,d11_x,youtube,2026-12-08 21:14,0,,,,,,,,,,u\n", encoding="utf-8")
        it = item(approved=True, variant={"cover": "B", "format": "long", "title_scheme": "S3"}, status={
            "youtube": {"id": "abc", "url": "https://www.youtube.com/shorts/abc", "published_at": "2026-12-12T17:31:00+00:00"}})
        it["platforms"] = ["youtube"]
        self.m.common.save_json(self.repo / "queue" / "d99_test.json", it)
        with mock.patch.object(self.m.stats.youtube, "stats", return_value={
                "abc": {"views": 1500, "engaged_views": 900, "engaged_pct": 64.3, "avg_view_s": 30.0}}):
            rows = self.m.stats.collect(self.m.common.config())
            self.m.stats.write(rows, "2026-12-13 05:20")
        hist = (self.repo / "stats" / "history.csv").read_text().splitlines()
        self.assertTrue(hist[0].startswith("at,reel,platform,published,views,engaged_views,engaged_pct,"))
        self.assertIn("d11_x", hist[1])
        self.assertIn("900", hist[2])
        table = (self.repo / "stats" / "README.md").read_text()
        self.assertIn("Coinvolte", table)
        self.assertIn("| 900 | 64.3% |", table)
        self.assertIn("B long S3 |", table)

    def test_media_url_auto(self):
        self.repo = make_repo({"media_base_url": "auto"})
        self.m = fresh_env(self.repo)
        with mock.patch.dict(os.environ, {"GITHUB_REPOSITORY": "TestLab/reel-autopilot"}):
            with mock.patch.object(self.m.common.requests, "head", return_value=FakeResponse(404)):
                self.assertEqual(self.m.common.media_url(self.m.common.config(), "a.mp4"),
                                 "https://raw.githubusercontent.com/TestLab/reel-autopilot/media/a.mp4")
            with mock.patch.object(self.m.common.requests, "head", return_value=FakeResponse(200)):
                self.assertEqual(self.m.common.media_url(self.m.common.config(), "a.mp4"),
                                 "https://testlab.github.io/reel-autopilot/a.mp4")


class JobTests(unittest.TestCase):
    """The scheduled jobs stay quiet until the keys exist, and fail loudly only for real problems."""

    def setUp(self):
        self.repo = make_repo()
        self.m = fresh_env(self.repo)
        self.refresh = importlib.import_module("autopilot.refresh")
        for name in SECRETS:
            os.environ.pop(name, None)

    def tearDown(self):
        for name in SECRETS:
            os.environ.pop(name, None)

    def test_stats_without_published_reels_writes_nothing(self):
        self.m.common.save_json(self.repo / "queue" / "d99_test.json", item())
        self.assertEqual(self.m.stats.main(), 0)
        self.assertFalse((self.repo / "stats" / "history.csv").exists())

    def test_refresh_waits_for_keys(self):
        self.assertEqual(self.refresh.main(), 0)
        self.assertFalse(self.refresh.META.exists())

    def test_refresh_success_then_skip_for_six_days(self):
        with mock.patch.dict(os.environ, SECRETS), \
                mock.patch.object(self.refresh.instagram, "refresh",
                                  return_value=(self.repo / "state" / "ig_token.enc", 5184000)) as ref:
            self.assertEqual(self.refresh.main(), 0)
            self.assertEqual(json.loads(self.refresh.META.read_text())["valid_days"], 60)
            self.assertEqual(self.refresh.main(), 0)
        self.assertEqual(ref.call_count, 1)  # the second run (same day) does not renew again

    def test_refresh_failure_tolerated_while_token_works(self):
        with mock.patch.dict(os.environ, SECRETS), \
                mock.patch.object(self.refresh.instagram, "refresh", side_effect=RuntimeError("token troppo nuovo")), \
                mock.patch.object(self.refresh.instagram, "me", return_value={"username": "x"}):
            self.assertEqual(self.refresh.main(), 0)
            self.assertEqual(self.refresh.main(), 0)
            self.assertEqual(self.refresh.main(), 1)  # third failure in a row is reported
        self.assertEqual(json.loads(self.refresh.META.read_text())["fails"], 3)

    def test_refresh_failure_with_broken_token_is_reported(self):
        with mock.patch.dict(os.environ, SECRETS), \
                mock.patch.object(self.refresh.instagram, "refresh", side_effect=RuntimeError("scaduto")), \
                mock.patch.object(self.refresh.instagram, "me", side_effect=RuntimeError("scaduto")):
            self.assertEqual(self.refresh.main(), 1)

    def test_check_report_hides_secrets(self):
        with mock.patch.dict(os.environ, SECRETS), \
                mock.patch.object(self.m.check.youtube, "channel", side_effect=RuntimeError("errore csecret rtoken")), \
                mock.patch.object(self.m.check.instagram, "me", return_value={"username": "testdistinto", "user_id": "1"}), \
                mock.patch.object(self.m.check.instagram, "publishing_limit", return_value=(0, 100)), \
                mock.patch.object(self.m.check.requests, "head", return_value=FakeResponse(404)):
            self.assertEqual(self.m.check.main(), 1)
        report = (self.repo / "stats" / "controllo.md").read_text()
        self.assertIn("qualcosa non va", report)
        self.assertIn("Instagram OK: @testdistinto", report)
        self.assertIn("errore *** ***", report)
        self.assertIn("Pages NON attivo (404)", report)
        for value in SECRETS.values():
            if len(value) >= 6:
                self.assertNotIn(value, report)


class CheckPendingTests(unittest.TestCase):
    def test_missing_instagram_key_is_pending_not_error(self):
        repo = make_repo()
        m = fresh_env(repo)
        env = {k: v for k, v in SECRETS.items() if k != "IG_TOKEN"}
        for name in SECRETS:
            os.environ.pop(name, None)
        with mock.patch.dict(os.environ, env), \
                mock.patch.object(m.check.youtube, "channel",
                                  return_value={"snippet": {"title": "Test d'istinto"}, "statistics": {"subscriberCount": "12"}}), \
                mock.patch.object(m.check.requests, "head", return_value=FakeResponse(200)):
            self.assertEqual(m.check.main(), 0)
        report = (repo / "stats" / "controllo.md").read_text()
        self.assertIn("manca ancora qualcosa", report)
        self.assertIn("YouTube OK: canale «Test d'istinto», 12 iscritti", report)
        self.assertIn("Instagram: non ancora collegato", report)
        self.assertIn("Pages OK", report)


class ToolTests(unittest.TestCase):
    def test_add_and_approve(self):
        repo = make_repo()
        sys.path.insert(0, str(HERE / "tools"))
        import queue_reel
        importlib.reload(queue_reel)
        queue_reel.SOURCES = repo / "sources.json"
        cap, desc = repo / "cap.txt", repo / "desc.txt"
        cap.write_text("caption IG")
        desc.write_text("Story.\n\nSources: Netflix S-1 (SEC).\nNarrated with an AI voice.\n\n#netflix #business")
        (repo / "v.mp4").write_bytes(b"x")
        (repo / "c.jpg").write_bytes(b"x")
        args = types.SimpleNamespace(repo=str(repo), id="d11_x", video=str(repo / "v.mp4"), cover=str(repo / "c.jpg"),
                                     duration=58.2, when="2026-12-08 18:30", title="Titolo", caption_file=str(cap),
                                     description_file=str(desc), tags="money, business", approved=False,
                                     cover_variant="B", format="standard", title_scheme="S6", structure="pov")
        queue_reel.add(args)
        saved = json.loads((repo / "queue" / "d11_x.json").read_text())
        self.assertEqual(saved["variant"], {"cover": "B", "format": "standard", "title_scheme": "S6", "structure": "pov"})
        self.assertEqual(saved["publish_at"], "2026-12-08T18:30:00+01:00")
        self.assertFalse(saved["approved"])
        self.assertEqual(saved["youtube"]["tags"], ["money", "business"])
        queue_reel.approve(types.SimpleNamespace(repo=str(repo), id="d11_x"))
        self.assertTrue(json.loads((repo / "queue" / "d11_x.json").read_text())["approved"])

    def test_add_refuses_rule_breaks(self):
        sys.path.insert(0, str(HERE / "tools"))
        import queue_reel
        self.assertEqual(queue_reel.rule_problems("Netflix for $50 Million: Buy or Pass?",
                                                  "x\nSources: a.\nNarrated with an AI voice.\n#a #b #c #d #e"), [])
        problems = queue_reel.rule_problems("POV: You Run Blockbuster and Netflix Is Yours for $50 Million. Buy or Pass?",
                                            "no sources here #a #b #c #d #e #f")
        self.assertEqual(len(problems), 4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
