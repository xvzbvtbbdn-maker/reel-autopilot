"""Publish every queued reel whose time has come.

In "approval" mode (default) a reel goes out only if its queue file says "approved": true.
In "auto" mode every reel goes out at its time, unless its file says "hold": true (Emmanuele wrote «stop»). Each platform is committed as soon as it succeeds,
so a reel is never posted twice; a platform that fails 3 times is left alone until fixed.

This job uploads to YouTube, which then publishes by itself at the right time. Instagram has no scheduling in its API: it is
handled by orario.py, which waits for the exact time.
"""
import datetime as dt
import sys
import tempfile
from pathlib import Path

from . import instagram, youtube
from .common import (config, download, load_items, log, media_url, now_utc, parse_time, scrub,
                     update_item)

MAX_TRIES = 3
AUTOMATIC = {"youtube", "instagram"}
# YouTube can publish a video by itself at a set time: with "youtube_schedule_ahead_hours" in autopilot.json a reel is
# uploaded up to that many hours early, private with publishAt = its time (GitHub's cron runs only 1-2 times a day).
# "youtube_ahead_hours" in a queue file replaces that number for one reel (a video that may still change: upload it later).
MIN_AHEAD = dt.timedelta(minutes=15)


def due_items(cfg, now, automatic=AUTOMATIC):
    out = []
    for path, item in load_items():
        if not item.get("publish_at") or item.get("hold"):
            continue  # "hold": true = fermato da Emmanuele («stop»)
        if cfg.get("mode", "approval") != "auto" and not item.get("approved"):
            continue
        when = parse_time(item["publish_at"])
        ahead = dt.timedelta(hours=float(item.get("youtube_ahead_hours", cfg.get("youtube_schedule_ahead_hours", 0)) or 0))
        early = when > now
        if early and not (ahead and MIN_AHEAD <= when - now <= ahead):
            continue
        done = item.get("status", {})
        tries = {}
        for e in item.get("errors", []):
            tries[e["platform"]] = tries.get(e["platform"], 0) + 1
        todo = [p for p in item.get("platforms", cfg.get("platforms", []))
                if p in automatic and p not in done and tries.get(p, 0) < MAX_TRIES and (p == "youtube" or not early)]
        if todo:
            out.append((path, item, todo))
    return sorted(out, key=lambda x: parse_time(x[1]["publish_at"]))      # the episodes of a story go out in order


def _record(path, item, change, message):
    new = update_item(path, change, message)
    item.clear()
    item.update(new)


def publish_one(cfg, path, item, todo, now=None):
    failures = 0
    now = now or now_utc()
    when = parse_time(item["publish_at"])
    scheduled = when - now >= MIN_AHEAD
    video_url = media_url(cfg, item["video"])
    cover_url = media_url(cfg, item["cover"]) if item.get("cover") else None
    local = None
    for platform in todo:
        try:
            if platform == "youtube":
                if local is None:
                    local = download(video_url, Path(tempfile.gettempdir()) / Path(item["video"]).name)
                result = youtube.upload(local, item["youtube"], synthetic=item.get("synthetic", False),
                                        publish_at=when if scheduled else None)
            else:
                result = instagram.publish(cfg, video_url, item["instagram"]["caption"], cover_url=cover_url,
                                           synthetic=item.get("synthetic", False))
            if result.get("scheduled_for"):
                result["uploaded_at"] = now_utc().isoformat(timespec="seconds")
                result["published_at"] = when.isoformat(timespec="seconds")
            else:
                result["published_at"] = result.get("already_out") or now_utc().isoformat(timespec="seconds")
            verb = (f"programmato per {result['scheduled_for']}" if result.get("scheduled_for") else
                    "era già uscito, non ripubblicato" if result.get("already_out") else "pubblicato")
            _record(path, item, lambda it: it.setdefault("status", {}).__setitem__(platform, result), f"{verb}: {item['id']} su {platform}")
            log(f"  {platform}: OK ({verb}) {result['url']}")
        except Exception as e:  # noqa: BLE001 - every failure is recorded, then the next platform is tried
            failures += 1
            row = {"platform": platform, "at": now_utc().isoformat(timespec="seconds"), "error": scrub(e)[:400]}
            _record(path, item, lambda it: it.setdefault("errors", []).append(row), f"errore {item['id']} su {platform}")
            log(f"  {platform}: ERRORE {scrub(e)}")
    return failures


def main():
    cfg = config()
    if cfg.get("youtube_paused"):
        log("YouTube in pausa: nessun caricamento.")
        return 0
    due = due_items(cfg, now_utc(), {"youtube"})
    if not due:
        log("Niente da pubblicare adesso.")
        return 0
    failures = 0
    now = now_utc()
    for path, item, todo in due:
        log(f"== {item['id']}: {', '.join(todo)}")
        failures += publish_one(cfg, path, item, todo, now)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
