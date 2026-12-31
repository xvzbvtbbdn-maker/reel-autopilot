"""Instagram at the exact time.

The Instagram API publishes at once and has no scheduling, and GitHub starts its timed jobs hours late. So one job starts
early, gets the video ready on Instagram and waits for the minute.

  python -m autopilot.orario piano      what to do now: aspetta (the next reel is far), pubblica (it is near) or niente
  python -m autopilot.orario pubblica   prepares the next reel, waits for its time, publishes it
  python -m autopilot.orario attesa     after a pause in an environment: says whether GitHub really waited

Long waits happen in a GitHub environment with a «wait timer» (no machine is used); without it the job waits by itself.
A queue file with "dry_run": true goes through everything except the last step: nothing is published.
"""
import datetime as dt
import os
import subprocess
import sys
import time
from pathlib import Path

from . import instagram
from .common import ROOT, config, load_items, log, media_url, now_utc, parse_time, scrub, update_item

NEAR = dt.timedelta(minutes=100)          # closer than this: the job itself waits
LONGEST = dt.timedelta(minutes=320)       # a GitHub job lives 6 hours at most
EARLY = dt.timedelta(minutes=10)          # Instagram gets the video this long before the time
TOO_LATE = dt.timedelta(hours=8)          # an older reel is never published by itself: someone has to decide
READ_AGAIN = 300                          # seconds: how often a waiting job reads the queue again
PAUSES = (("attesa-12-ore", 720), ("attesa-4-ore", 240))
MAX_TRIES = 3


def waiting(items=None, now=None):
    """Reels still to publish on Instagram, the earliest first."""
    out, now = [], now or now_utc()
    for path, item in items if items is not None else load_items():
        if "instagram" not in item.get("platforms", []) or not item.get("publish_at") or item.get("hold"):
            continue
        if "instagram" in item.get("status", {}) or not (item.get("instagram") or {}).get("caption"):
            continue
        if sum(e.get("platform") == "instagram" for e in item.get("errors", [])) >= MAX_TRIES:
            continue
        try:
            when = parse_time(item["publish_at"])
        except ValueError as e:                 # one wrong file must not stop the others
            log(f"::warning::{Path(path).name}: {e}")
            continue
        if now - when > TOO_LATE:
            log(f"::warning::{item.get('id')}: doveva uscire il {when.strftime('%d/%m alle %H:%M')}, troppo tardi per farlo da solo")
            continue
        out.append((when, path, item))
    return sorted(out, key=lambda x: x[0])


def plan(now, items=None):
    """(what, environment, minutes): what is niente, aspetta or pubblica."""
    todo = waiting(items, now)
    if not todo:
        return "niente", "", 0
    left = todo[0][0] - now
    if left <= NEAR:
        return "pubblica", "", 0
    for name, minutes in PAUSES:
        if left >= dt.timedelta(minutes=minutes + 10):
            return "aspetta", name, minutes
    return "pubblica", "", 0


def _sleep_until(when):
    while (left := (when - now_utc()).total_seconds()) > 0:
        time.sleep(min(left, 60))


def _fresh(sure=False):
    """The queue may have changed while waiting: take the newest version. sure=True: without it nothing is published."""
    if not os.environ.get("GITHUB_ACTIONS"):
        return
    for i in range(5 if sure else 1):
        if subprocess.run(["git", "pull", "-q", "--rebase"], cwd=ROOT, check=False).returncode == 0:
            return
        subprocess.run(["git", "rebase", "--abort"], cwd=ROOT, check=False, capture_output=True)
        if sure:
            time.sleep(15)
    if sure:
        raise RuntimeError("non riesco a rileggere la coda da GitHub: non pubblico")


def _still_next(path, item, sure=False):
    """Is this reel still the next one, with the same video, text and time?"""
    _fresh(sure)
    todo = waiting()
    return bool(todo) and todo[0][1] == path and all(
        todo[0][2].get(k) == item.get(k) for k in ("video", "cover", "instagram", "publish_at", "synthetic", "dry_run"))


def _wait(path, item, until):
    """Sleep until then. A reel stopped, changed, or added before this one sends everything back to the plan (False)."""
    while (left := (until - now_utc()).total_seconds()) > 0:
        time.sleep(min(left, READ_AGAIN))
        if left > READ_AGAIN and not _still_next(path, item):
            return False
    return _still_next(path, item, sure=True)


def publish_next(cfg):
    """Publish the next reel at its time. Returns 0 (done or nothing to do) or 1 (failed: written in the queue file)."""
    todo = waiting()
    if not todo:
        log("Instagram: niente da pubblicare.")
        return 0
    when, path, item = todo[0]
    if when - now_utc() > LONGEST:
        log(f"{item['id']}: manca troppo, ci pensa il prossimo giro.")
        return 0
    log(f"{item['id']}: esce alle {when.strftime('%H:%M')} del {when.strftime('%d/%m')}")
    changed = "La coda è cambiata mentre aspettavo: si riparte dal piano."
    if not _wait(path, item, when - EARLY):
        log(changed)
        return 0
    synthetic, caption = item.get("synthetic", False), item["instagram"]["caption"]
    try:
        cover = media_url(cfg, item["cover"]) if item.get("cover") else None
        box = instagram.prepare(cfg, media_url(cfg, item["video"]), caption, cover_url=cover, synthetic=synthetic)
        log("  video pronto su Instagram")
        if not _wait(path, item, when):          # the last look, right before publishing
            log(changed)
            return 0
        if item.get("dry_run"):
            result = {"id": "", "url": "", "dry_run": True}
        else:
            result = instagram.release(cfg, box, caption, synthetic=synthetic)
    except Exception as e:  # noqa: BLE001 - written in the queue file, tried again at the next run
        row = {"platform": "instagram", "at": now_utc().isoformat(timespec="seconds"), "error": scrub(e)[:400]}
        update_item(path, lambda it: it.setdefault("errors", []).append(row), f"errore {item['id']} su instagram")
        log(f"  instagram: ERRORE {scrub(e)}")
        return 1
    result["published_at"] = result.get("already_out") or now_utc().isoformat(timespec="seconds")
    what = ("prova riuscita, niente pubblicato" if item.get("dry_run") else
            "era già uscito, non ripubblicato" if result.get("already_out") else "pubblicato")
    update_item(path, lambda it: it.setdefault("status", {}).__setitem__("instagram", result), f"{what}: {item['id']} su instagram")
    log(f"  instagram: {what} {result['url']}")
    return 0


def _output(**values):
    out = os.environ.get("GITHUB_OUTPUT")
    for k, v in values.items():
        log(f"{k}={v}")
        if out:
            with open(out, "a", encoding="utf-8") as f:
                f.write(f"{k}={v}\n")


def main(argv):
    if argv[:1] == ["piano"]:
        what, env, minutes = plan(now_utc())
        _output(fare=what, ambiente=env, minuti=minutes, dalle=now_utc().isoformat(timespec="seconds"))
        return 0
    if argv[:1] == ["attesa"]:
        # the environment waited only if its timer is set; otherwise wait here, never in a loop of empty runs
        passed = now_utc() - parse_time(os.environ["DALLE"])
        todo = waiting()
        if todo and passed < dt.timedelta(minutes=0.8 * float(os.environ["MINUTI"])):
            log("L'ambiente non ha il timer: aspetto da qui.")
            _sleep_until(min(todo[0][0] - NEAR, now_utc() + LONGEST))
        return 0
    # three tries a few minutes apart; then the reel is left alone (written in its queue file) and the next ones go on.
    # Anything unexpected stops the chain instead: the timed run starts it again later, never a loop of failing runs.
    cfg, failed = config(), 1
    for i in range(MAX_TRIES):
        failed = publish_next(cfg)
        if not failed:
            break
        if i < MAX_TRIES - 1:
            time.sleep(180)
    _output(avanti="si")
    return failed


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
