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


def no_network(*args, **kw):
    raise AssertionError(f"una prova ha cercato una connessione vera: {args}")


def fresh_env(tmp):
    """Point the package at a temporary repository and reload every module."""
    os.environ["AUTOPILOT_ROOT"] = str(tmp)
    os.environ.pop("GITHUB_ACTIONS", None)
    for name in [m for m in sys.modules if m == "autopilot" or m.startswith("autopilot.")]:
        del sys.modules[name]
    sys.path.insert(0, str(HERE))
    mods = types.SimpleNamespace()
    for name in ("common", "youtube", "instagram", "publish", "stats", "check", "orario"):
        setattr(mods, name, importlib.import_module(f"autopilot.{name}"))
    mods.common.requests.request = mods.common.requests.head = no_network
    return mods


def make_repo(cfg=None):
    tmp = Path(tempfile.mkdtemp())
    (tmp / "queue").mkdir()
    (tmp / "stats").mkdir()
    base = {"mode": "approval", "timezone": "Europe/Rome", "platforms": ["youtube", "instagram"],
            "media_base_url": "https://media.example/x", "instagram_api_version": "v26.0", "instagram_account_id": "1789"}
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
           "IG_TOKEN": "EAAtokendiprova"}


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

    def ig_routes(self, extra=(), posts=(), status=("FINISHED",)):
        """The account (1789) with its last posts, a container C1 and the reel M1."""
        polls = iter([{"status_code": x} for x in status])
        return self.route(list(extra) + [
            ("POST", "/1789/media_publish", FakeResponse(200, {"id": "M1"})),
            ("POST", "/1789/media", FakeResponse(200, {"id": "C1"})),
            ("GET", "/1789/media", FakeResponse(200, {"data": list(posts)})),
            ("GET", "/C1", lambda m, u, kw: FakeResponse(200, next(polls))),
            ("GET", "/M1", FakeResponse(200, {"permalink": "https://www.instagram.com/reel/abc/", "is_ai_generated": True})),
        ])

    def test_instagram_publish(self):
        router = self.ig_routes(status=("IN_PROGRESS", "FINISHED"))
        res = self.m.instagram.publish(self.m.common.config(), "https://media.example/x/v.mp4", "cap",
                                       cover_url="https://media.example/x/c.jpg", poll_s=0)
        self.assertEqual(res, {"id": "M1", "url": "https://www.instagram.com/reel/abc/"})
        create = [c for c in router.calls if c[0] == "POST" and c[1].endswith("/1789/media")][0][2]["data"]
        self.assertEqual(create["media_type"], "REELS")
        self.assertEqual(create["video_url"], "https://media.example/x/v.mp4")
        self.assertEqual(create["cover_url"], "https://media.example/x/c.jpg")
        for _, url, _ in router.calls:      # Unified login: this host, and the account by its number, never /me
            self.assertTrue(url.startswith("https://graph.facebook.com/v26.0/"), url)
            self.assertNotIn("/me", url.replace("/media", ""))

    def test_instagram_publish_ai_label(self):
        router = self.ig_routes()
        res = self.m.instagram.publish(self.m.common.config(), "https://media.example/x/v.mp4", "cap", poll_s=0,
                                       synthetic=True)
        create = [c for c in router.calls if c[0] == "POST" and c[1].endswith("/1789/media")][0][2]["data"]
        self.assertEqual(create["is_ai_generated"], "true")
        self.assertEqual(res["ai_label"], True)

    def test_instagram_label_refused_publishes_nothing(self):
        router = self.ig_routes([
            ("POST", "/1789/media", FakeResponse(400, {"error": {"message": "Unsupported parameter is_ai_generated"}}))])
        with self.assertRaises(self.m.common.ApiError):
            self.m.instagram.publish(self.m.common.config(), "u", "c", poll_s=0, synthetic=True)
        self.assertFalse([c for c in router.calls if c[1].endswith("/media_publish")])

    def test_instagram_rejected_video(self):
        self.ig_routes([("GET", "/C1", FakeResponse(200, {"status_code": "ERROR", "status": "formato non valido"}))])
        with self.assertRaises(self.m.common.ApiError):
            self.m.instagram.publish(self.m.common.config(), "u", "c", poll_s=0)

    def test_instagram_old_token_is_refused_with_a_clear_message(self):
        with mock.patch.dict(os.environ, {"IG_TOKEN": "IGAAvecchio"}):
            with self.assertRaisesRegex(self.m.common.ApiError, "Unified login"):
                self.m.instagram.token()

    def test_instagram_never_the_same_reel_twice(self):
        today = self.m.common.now_utc().strftime("%Y-%m-%dT%H:%M:%S+0000")
        posts = [{"id": "B7", "caption": "Storia ·  Puntata 2 di 9\n\nUscita con Buffer", "timestamp": today,
                  "permalink": "https://www.instagram.com/reel/b7/", "media_product_type": "REELS"}]
        router = self.ig_routes(posts=posts, status=("FINISHED", "FINISHED"))
        cfg = self.m.common.config()
        res = self.m.instagram.publish(cfg, "u", "Storia · Puntata 2 di 9\nTesto di Meta", poll_s=0)
        self.assertEqual((res["id"], res["already_out"]), ("B7", today))
        self.assertFalse([c for c in router.calls if c[1].endswith("/media_publish")])
        res = self.m.instagram.publish(cfg, "u", "Storia · Puntata 3 di 9\nTesto di Meta", poll_s=0)
        self.assertEqual(res["id"], "M1")       # another episode goes out

    def test_instagram_answer_lost_after_publishing(self):
        today = self.m.common.now_utc().strftime("%Y-%m-%dT%H:%M:%S+0000")
        posts = []

        def lost(method, url, kw):
            posts.append({"id": "M1", "caption": "Storia · Puntata 2", "timestamp": today, "permalink": "https://ig/m1/"})
            return FakeResponse(400, {"error": {"message": "Media già pubblicato"}})
        self.ig_routes([("POST", "/media_publish", lost),
                        ("GET", "/1789/media", lambda m, u, kw: FakeResponse(200, {"data": list(posts)}))],
                       status=("FINISHED", "PUBLISHED"))
        res = self.m.instagram.publish(self.m.common.config(), "u", "Storia · Puntata 2", poll_s=0)
        self.assertEqual(res, {"id": "M1", "url": "https://ig/m1/"})

    def test_instagram_recent_reads_more_pages(self):
        def page(method, url, kw):
            n = {"": 1, "p2": 2}[kw["params"].get("after", "")]
            return FakeResponse(200, {"data": [{"id": f"m{n}"}], "paging": {"cursors": {"after": "p2"}, **({"next": "u"} if n == 1 else {})}})
        self.route([("GET", "/1789/media", page)])
        cfg = self.m.common.config()
        self.assertEqual([x["id"] for x in self.m.instagram.recent(cfg)], ["m1"])
        self.assertEqual([x["id"] for x in self.m.instagram.recent(cfg, pages=5)], ["m1", "m2"])

    def test_instagram_token_info(self):
        body = {"data": {"is_valid": True, "expires_at": 0, "scopes": ["instagram_basic", "instagram_content_publish"]}}
        self.route([("GET", "/debug_token", FakeResponse(200, body))])
        info = self.m.instagram.token_info(self.m.common.config())
        self.assertTrue(info["never_expires"])
        self.assertEqual(info["missing"], ["instagram_manage_insights"])

    def test_instagram_insights_skips_unknown_metric(self):
        def answer(method, url, kw):
            metric = kw["params"]["metric"]
            if "," in metric:
                return FakeResponse(400, {"error": {"message": "metric not supported"}})
            if metric == "ig_reels_video_view_total_time":
                return FakeResponse(400, {"error": {"message": "metric not supported"}})
            value = {"views": 2000, "reach": 1500, "likes": 120, "comments": 9, "shares": 30, "saved": 41,
                     "total_interactions": 200, "ig_reels_avg_watch_time": 21500, "reels_skip_rate": 38.24}[metric]
            return FakeResponse(200, {"data": [{"name": metric, "values": [{"value": value}]}]})
        self.route([("GET", "/insights", answer)])
        out = self.m.instagram.insights(self.m.common.config(), "M1")
        self.assertEqual(out["views"], 2000)
        self.assertEqual(out["saves"], 41)
        self.assertEqual(out["avg_view_s"], 21.5)
        self.assertEqual(out["skip_pct"], 38.2)
        self.assertNotIn("minutes_watched", out)

    def test_stats_table(self):
        it = item(approved=True, status={
            "youtube": {"id": "abc", "url": "https://www.youtube.com/shorts/abc", "published_at": "2026-12-08T17:37:10+00:00"},
            "instagram": {"id": "M1", "url": "https://www.instagram.com/reel/abc/", "published_at": "2026-12-08T17:39:00+00:00"}})
        self.m.common.save_json(self.repo / "queue" / "d99_test.json", it)
        with mock.patch.object(self.m.stats.youtube, "stats", return_value={"abc": {"views": 1500, "avg_view_s": 30.0, "avg_view_pct": 49.2}}), \
                mock.patch.object(self.m.stats.instagram, "recent", return_value=[
                    {"id": "M1", "caption": "qualcosa", "timestamp": "2026-12-08T17:39:00+0000", "permalink": "https://www.instagram.com/reel/abc/",
                     "media_product_type": "REELS"},
                    {"id": "B2", "caption": "Storia · Puntata 1 di 9 (le altre sono sul profilo)\nx", "timestamp": "2026-12-09T12:01:00+0000",
                     "permalink": "https://ig/b2/", "media_product_type": "REELS"},
                    {"id": "F3", "caption": "una foto", "timestamp": "2026-12-09T12:01:00+0000", "media_product_type": "FEED"}]), \
                mock.patch.object(self.m.stats.instagram, "insights", return_value={"views": 2000, "avg_view_s": 21.5, "saves": 41}):
            rows = self.m.stats.collect(self.m.common.config())
            self.m.stats.write(rows, "2026-12-09 05:20")
        ig = {r["reel"]: r for r in rows if r["platform"] == "instagram"}
        self.assertEqual(set(ig), {"d99_test", "Storia · Puntata 1 di 9"})   # also the reel that Buffer published
        self.assertEqual(ig["d99_test"]["avg_view_pct"], 35.8)  # 21.5 s of a 60 s reel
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
                "abc": {"views": 1500, "engaged_views": 900, "engaged_pct": 64.3, "avg_view_s": 30.0}}), \
                mock.patch.object(self.m.stats.instagram, "recent", return_value=[]):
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
        for name in SECRETS:
            os.environ.pop(name, None)

    def tearDown(self):
        for name in SECRETS:
            os.environ.pop(name, None)

    def test_stats_without_published_reels_writes_nothing(self):
        self.m.common.save_json(self.repo / "queue" / "d99_test.json", item())
        self.assertEqual(self.m.stats.main(), 0)
        self.assertFalse((self.repo / "stats" / "history.csv").exists())

    def test_check_report_hides_secrets(self):
        with mock.patch.dict(os.environ, SECRETS), \
                mock.patch.object(self.m.check.youtube, "channel", side_effect=RuntimeError("errore csecret rtoken")), \
                mock.patch.object(self.m.check.instagram, "me", return_value={"username": "testdistinto", "id": "1789"}), \
                mock.patch.object(self.m.check.instagram, "token_info", side_effect=RuntimeError("no EAAtokendiprova")), \
                mock.patch.object(self.m.check.instagram, "publishing_limit", return_value=(0, 100)), \
                mock.patch.object(self.m.check.instagram, "recent", return_value=[]), \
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


class OrarioTests(unittest.TestCase):
    """Instagram goes out at the minute, once, and a failure never blocks the next episodes."""

    def setUp(self):
        self.repo = make_repo({"mode": "auto"})
        self.m = fresh_env(self.repo)
        self.o = self.m.orario
        self.now = dt.datetime(2026, 12, 8, 10, 0, tzinfo=dt.timezone.utc)
        self.slept = []

        def sleep(s):
            self.slept.append(s)
            self.now += dt.timedelta(seconds=s)
        for target in (mock.patch.object(self.o, "now_utc", side_effect=lambda: self.now), mock.patch.object(self.o.time, "sleep", sleep),
                       mock.patch.dict(os.environ, SECRETS)):
            target.start()
            self.addCleanup(target.stop)

    def put(self, id_, when, **extra):
        it = item(id_, when, **extra)
        self.m.common.save_json(self.repo / "queue" / f"{id_}.json", it)

    def read(self, id_):
        return json.loads((self.repo / "queue" / f"{id_}.json").read_text())

    def test_plan(self):
        at = lambda h, m=0: dt.datetime(2026, 12, 8, h, m, tzinfo=dt.timezone.utc)
        self.assertEqual(self.o.plan(at(10))[0], "niente")
        self.put("a", "2026-12-08T18:30:00+01:00", platforms=["youtube"])       # still with Buffer
        self.assertEqual(self.o.plan(at(10))[0], "niente")
        self.put("b", "2026-12-08T18:30:00+01:00", platforms=["youtube", "instagram"])
        self.assertEqual(self.o.plan(at(12)), ("aspetta", "attesa-4-ore", 240))          # 5.5 hours left
        self.assertEqual(self.o.plan(at(4)), ("aspetta", "attesa-12-ore", 720))          # 13.5 hours left
        self.assertEqual(self.o.plan(at(16))[0], "pubblica")                             # 1.5 hours left
        self.assertEqual(self.o.plan(at(14))[0], "pubblica")                             # 3.5 hours: waits by itself
        self.assertEqual(self.o.plan(at(20))[0], "pubblica")                             # late: at once

    def test_publishes_at_the_minute(self):
        self.put("b", "2026-12-08T13:00:00+01:00")
        seen = {}

        def prepare(cfg, *a, **k):
            seen["prepared"] = self.now
            self.now += dt.timedelta(minutes=2)
            return "C1"

        def release(cfg, box, caption, synthetic=False):
            seen["released"] = self.now
            return {"id": "M1", "url": "https://ig/m1/"}
        with mock.patch.object(self.o.instagram, "prepare", prepare), mock.patch.object(self.o.instagram, "release", release):
            self.assertEqual(self.o.main(["pubblica"]), 0)
        noon = dt.datetime(2026, 12, 8, 12, 0, tzinfo=dt.timezone.utc)
        self.assertEqual(seen, {"prepared": noon - dt.timedelta(minutes=10), "released": noon})
        self.assertEqual(self.read("b")["status"]["instagram"]["id"], "M1")
        self.assertEqual(self.o.plan(self.now)[0], "niente")

    def test_dry_run_publishes_nothing(self):
        self.put("p", "2026-12-08T11:10:00+01:00", dry_run=True)
        with mock.patch.object(self.o.instagram, "prepare", return_value="C1") as pre, \
                mock.patch.object(self.o.instagram, "release", side_effect=AssertionError("non deve pubblicare")):
            self.assertEqual(self.o.main(["pubblica"]), 0)
        self.assertEqual(pre.call_count, 1)
        self.assertTrue(self.read("p")["status"]["instagram"]["dry_run"])

    def test_three_failures_then_the_next_episode(self):
        self.put("a", "2026-12-08T11:00:00+01:00")
        self.put("b", "2026-12-08T11:30:00+01:00")
        out = self.repo / "out.txt"
        with mock.patch.object(self.o.instagram, "prepare", side_effect=RuntimeError("video rifiutato")), \
                mock.patch.dict(os.environ, {"GITHUB_OUTPUT": str(out)}):
            self.assertEqual(self.o.main(["pubblica"]), 1)
        self.assertEqual(len(self.read("a")["errors"]), 3)
        self.assertNotIn("errors", self.read("b"))
        self.assertIn("avanti=si", out.read_text())
        self.assertEqual(self.o.waiting()[0][2]["id"], "b")

    def test_an_error_never_writes_the_token(self):
        self.put("a", "2026-12-08T11:00:00+01:00")
        with mock.patch.object(self.o.instagram, "prepare", side_effect=RuntimeError("Malformed access token EAAtokendiprova")):
            self.o.main(["pubblica"])
        text = (self.repo / "queue" / "a.json").read_text()
        self.assertIn("Malformed access token ***", text)
        self.assertNotIn("EAAtokendiprova", text)

    def test_a_reel_moved_while_waiting_is_not_published(self):
        self.put("a", "2026-12-08T11:30:00+01:00")

        def moved(sure=False):
            self.put("a", "2026-12-08T18:30:00+01:00")
        with mock.patch.object(self.o, "_fresh", moved), \
                mock.patch.object(self.o.instagram, "prepare", side_effect=AssertionError("troppo presto")):
            self.assertEqual(self.o.main(["pubblica"]), 0)
        self.assertNotIn("status", self.read("a"))

    def test_a_reel_added_before_is_noticed_within_minutes(self):
        self.put("a", "2026-12-08T14:30:00+01:00")                       # 3.5 hours left: the job sleeps
        start = self.now

        def fresh(sure=False):
            if self.now >= start + dt.timedelta(minutes=20):
                self.put("b", "2026-12-08T12:00:00+01:00")               # pushed meanwhile, due before «a»
        with mock.patch.object(self.o, "_fresh", fresh), \
                mock.patch.object(self.o.instagram, "prepare", side_effect=AssertionError("tocca prima all'altro")):
            self.assertEqual(self.o.main(["pubblica"]), 0)
        self.assertLessEqual(self.now - start, dt.timedelta(minutes=25))
        self.assertEqual(self.o.plan(self.now)[0], "pubblica")
        self.assertEqual(self.o.waiting()[0][2]["id"], "b")

    def test_stopped_at_the_last_minute(self):
        self.put("a", "2026-12-08T11:30:00+01:00")
        due = dt.datetime(2026, 12, 8, 10, 30, tzinfo=dt.timezone.utc)

        def fresh(sure=False):
            if self.now >= due - dt.timedelta(minutes=3):
                self.put("a", "2026-12-08T11:30:00+01:00", hold=True)
        with mock.patch.object(self.o, "_fresh", fresh), mock.patch.object(self.o.instagram, "prepare", return_value="C1"), \
                mock.patch.object(self.o.instagram, "release", side_effect=AssertionError("era fermo")):
            self.assertEqual(self.o.main(["pubblica"]), 0)
        self.assertNotIn("status", self.read("a"))

    def test_very_late_or_wrong_files_never_block_the_others(self):
        self.put("vecchio", "2026-12-07T18:30:00+01:00")                 # yesterday
        self.put("senza_fuso", "2026-12-08T11:00:00")
        self.put("tardi", "2026-12-08T05:00:00+01:00")                   # 6 hours late: still goes out
        self.put("dopo", "2026-12-08T13:00:00+01:00")
        self.assertEqual([x[2]["id"] for x in self.o.waiting()], ["tardi", "dopo"])

    def test_environment_without_timer_waits_here(self):
        self.put("a", "2026-12-08T18:30:00+01:00")                       # 7.5 hours left
        start = self.now
        env = {"DALLE": self.now.isoformat(), "MINUTI": "240"}
        with mock.patch.dict(os.environ, env):
            self.assertEqual(self.o.main(["attesa"]), 0)
        self.assertEqual(self.now - start, self.o.LONGEST)
        self.slept.clear()
        with mock.patch.dict(os.environ, {"DALLE": (self.now - dt.timedelta(minutes=241)).isoformat(), "MINUTI": "240"}):
            self.o.main(["attesa"])
        self.assertEqual(self.slept, [])                                 # GitHub waited already

    def test_the_youtube_job_leaves_instagram_alone(self):
        self.put("a", "2020-12-08T18:30:00+01:00", status={"youtube": {"id": "x", "url": "u"}})
        with mock.patch.object(self.m.publish, "publish_one", side_effect=AssertionError("non tocca a lui")):
            self.assertEqual(self.m.publish.main(), 0)


class GitTests(unittest.TestCase):
    """Two jobs write the same queue file at the same moment: both results stay."""

    def test_update_item_keeps_both_results(self):
        import subprocess
        base = Path(tempfile.mkdtemp())
        git = lambda *a, cwd=base: subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@example.com", *a], cwd=cwd, check=True, capture_output=True)
        git("init", "-q", "--bare", "-b", "main", "remote.git")
        git("clone", "-q", "remote.git", "uno")
        (base / "uno" / "queue").mkdir()
        (base / "uno" / "queue" / "a.json").write_text(json.dumps(item("a"), indent=2))
        git("add", ".", cwd=base / "uno"), git("commit", "-q", "-m", "x", cwd=base / "uno"), git("push", "-q", "origin", "HEAD:main", cwd=base / "uno")
        git("clone", "-q", "remote.git", "due")
        with mock.patch.dict(os.environ, {"GITHUB_ACTIONS": "true"}):
            for name, platform in (("uno", "youtube"), ("due", "instagram")):       # «due» still has the old copy
                m = fresh_env(base / name)
                os.environ["GITHUB_ACTIONS"] = "true"
                with mock.patch.object(m.common.time, "sleep"):
                    out = m.common.update_item(base / name / "queue" / "a.json",
                                               lambda it: it.setdefault("status", {}).__setitem__(platform, {"id": platform}), f"pubblicato {platform}")
        self.assertEqual(set(out["status"]), {"youtube", "instagram"})
        git("clone", "-q", "remote.git", "tre")
        self.assertEqual(set(json.loads((base / "tre" / "queue" / "a.json").read_text())["status"]), {"youtube", "instagram"})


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
        self.assertNotIn("STATE_KEY", report)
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
