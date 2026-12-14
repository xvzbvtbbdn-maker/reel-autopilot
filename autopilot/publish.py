"""Publish every queued reel whose time has come.

In "approval" mode (default) a reel goes out only if its queue file says "approved": true.
In "auto" mode every reel goes out at its time, unless its file says "hold": true (Emmanuele wrote «stop»). Each platform is committed as soon as it succeeds,
so a reel is never posted twice; a platform that fails 3 times is left alone until fixed.
"""
import sys
import tempfile
from pathlib import Path

from . import instagram, youtube
from .common import (commit, config, download, load_items, log, media_url, now_utc, parse_time,
                     save_json)

MAX_TRIES = 3
AUTOMATIC = {"youtube", "instagram"}


def due_items(cfg, now):
    out = []
    for path, item in load_items():
        if not item.get("publish_at") or item.get("hold"):
            continue  # "hold": true = fermato da Emmanuele («stop»)
        if cfg.get("mode", "approval") != "auto" and not item.get("approved"):
            continue
        if parse_time(item["publish_at"]) > now:
            continue
        done = item.get("status", {})
        tries = {}
        for e in item.get("errors", []):
            tries[e["platform"]] = tries.get(e["platform"], 0) + 1
        todo = [p for p in item.get("platforms", cfg.get("platforms", []))
                if p in AUTOMATIC and p not in done and tries.get(p, 0) < MAX_TRIES]
        if todo:
            out.append((path, item, todo))
    return out


def publish_one(cfg, path, item, todo):
    failures = 0
    video_url = media_url(cfg, item["video"])
    cover_url = media_url(cfg, item["cover"]) if item.get("cover") else None
    local = None
    for platform in todo:
        try:
            if platform == "youtube":
                if local is None:
                    local = download(video_url, Path(tempfile.gettempdir()) / Path(item["video"]).name)
                result = youtube.upload(local, item["youtube"], synthetic=item.get("synthetic", False))
            else:
                result = instagram.publish(cfg, video_url, item["instagram"]["caption"], cover_url=cover_url,
                                           synthetic=item.get("synthetic", False))
            result["published_at"] = now_utc().isoformat(timespec="seconds")
            item.setdefault("status", {})[platform] = result
            save_json(path, item)
            commit(f"pubblicato {item['id']} su {platform}", [path])
            log(f"  {platform}: OK {result['url']}")
        except Exception as e:  # noqa: BLE001 - every failure is recorded, then the next platform is tried
            failures += 1
            item.setdefault("errors", []).append(
                {"platform": platform, "at": now_utc().isoformat(timespec="seconds"), "error": str(e)[:400]})
            save_json(path, item)
            commit(f"errore {item['id']} su {platform}", [path])
            log(f"  {platform}: ERRORE {e}")
    return failures


def main():
    cfg = config()
    due = due_items(cfg, now_utc())
    if not due:
        log("Niente da pubblicare adesso.")
        return 0
    failures = 0
    for path, item, todo in due:
        log(f"== {item['id']}: {', '.join(todo)}")
        failures += publish_one(cfg, path, item, todo)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
