"""Workspace helper used by Claude (not by GitHub Actions).

Adds a reel to the queue, approves it, and rebuilds the `media` branch so that it holds only the
videos still waiting to be published, plus the small public site in site/ (an orphan commit each
time, so the repository never grows).

  python tools/queue_reel.py add --repo CLONE --id d11_x --video v.mp4 --cover c.jpg --duration 58.2 \
         --when "2026-12-08 18:30" --title "..." --caption-file cap.txt --description-file desc.txt \
         --tags "money,business" [--approved] [--cover-variant A|B --format short|standard|long --title-scheme S1-S6
         --structure pov|indovina|...]
  Rules checked before queueing (9/12/2026): YouTube title ≤ 45 characters, sources and «AI voice» in the description,
  at most 5 hashtags.
  python tools/queue_reel.py approve --repo CLONE --id d11_x
  python tools/queue_reel.py stop --repo CLONE --id d11_x      (resume = riparte)
  python tools/queue_reel.py sync-media --repo CLONE
"""
import argparse
import datetime as dt
import json
import re as _re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from zoneinfo import ZoneInfo

SOURCES = Path("/home/claude/contenuti/autopilot_media.json")  # local paths of the files, never committed
TRAILER = ("\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\n"
           "Claude-Session: https://claude.ai/code/session_019zKf4GjX9xRxfYLjSebGwc")


def run(cmd, **kw):
    return subprocess.run([str(c) for c in cmd], check=True, **kw)


def sources():
    return json.loads(SOURCES.read_text()) if SOURCES.exists() else {}


def save_sources(data):
    SOURCES.write_text(json.dumps(data, indent=2))


def save_item(path, item):
    path.write_text(json.dumps(item, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


TITLE_MAX = 45


def rule_problems(title, description):
    """Problems that block the queue (unified reel rules, 9/12/2026)."""
    out = []
    if len(title) > TITLE_MAX:
        out.append(f"titolo YouTube di {len(title)} caratteri (massimo {TITLE_MAX}): {title!r}")
    # 16/12/2026: reels back in Italian, so «Fonti:» / «Fonte:» and «voce ... IA» count too
    if not _re.search(r"\b(sources?|fonti|fonte)\s*:", description, _re.I):
        out.append("nella descrizione mancano le fonti («Sources: ...» o «Fonti: ...»)")
    low = description.lower()
    if "ai voice" not in low and not _re.search(r"voce[^.\n]{0,40}\bia\b", low):
        out.append("nella descrizione manca «Narrated with an AI voice.» o «Voce narrante generata con l'IA.»")
    tags = _re.findall(r"(?<![\w#])#\w+", description)
    if len(tags) > 5:
        out.append(f"{len(tags)} hashtag nella descrizione (massimo 5)")
    return out


def add(a):
    repo = Path(a.repo)
    description = Path(a.description_file).read_text(encoding="utf-8").strip()
    problems = rule_problems(a.title, description)
    if problems:
        sys.exit("Non messo in coda:\n- " + "\n- ".join(problems))
    cfg = json.loads((repo / "autopilot.json").read_text())
    when = dt.datetime.strptime(a.when, "%Y-%m-%d %H:%M").replace(tzinfo=ZoneInfo(cfg.get("timezone", "Europe/Rome")))
    item = {
        "id": a.id,
        "video": f"{a.id}.mp4",
        "cover": f"{a.id}.jpg" if a.cover else None,
        "duration_s": a.duration,
        "publish_at": when.isoformat(),
        "approved": bool(a.approved),
        "platforms": cfg.get("platforms", ["youtube", "instagram"]),
        "youtube": {
            "title": a.title,
            "description": description,
            "tags": [t.strip() for t in a.tags.split(",") if t.strip()],
            "category_id": cfg.get("youtube_category_id", "27"),
        },
        "instagram": {"caption": Path(a.caption_file).read_text(encoding="utf-8").strip()},
        "tiktok": "via Buffer (programmato da Claude)",
        # voce sintetica realistica: etichetta IA su YouTube (Instagram la richiede per i reel con voce IA)
        "synthetic": True,
    }
    variant = {k: v for k, v in (("cover", getattr(a, "cover_variant", None)), ("format", getattr(a, "format", None)),
                                 ("title_scheme", getattr(a, "title_scheme", None)),
                                 ("structure", getattr(a, "structure", None))) if v}
    if variant:
        item["variant"] = variant  # A/B test of the first frame, format and title scheme (stats/README.md shows it)
    if not item["cover"]:
        del item["cover"]
    save_item(repo / "queue" / f"{a.id}.json", item)
    src = sources()
    src[a.id] = {"video": str(Path(a.video).resolve()), "cover": str(Path(a.cover).resolve()) if a.cover else None}
    save_sources(src)
    print(f"in coda: {a.id} per {item['publish_at']} (approvato: {item['approved']})")


def approve(a):
    path = Path(a.repo) / "queue" / f"{a.id}.json"
    item = json.loads(path.read_text(encoding="utf-8"))
    item["approved"] = True
    save_item(path, item)
    print(f"approvato: {a.id}")


def hold(a, value=True):
    path = Path(a.repo) / "queue" / f"{a.id}.json"
    item = json.loads(path.read_text(encoding="utf-8"))
    item["hold"] = value
    save_item(path, item)
    print(f"{'fermato' if value else 'ripartito'}: {a.id}")


def sync_media(a):
    repo = Path(a.repo)
    src = sources()
    files = {}
    for path in sorted((repo / "queue").glob("*.json")):
        item = json.loads(path.read_text(encoding="utf-8"))
        also = set(filter(None, (getattr(a, "also", "") or "").split(",")))
        # --also: files of reels already uploaded somewhere that must be online again (15/12/2026: new voice, new
        # video for the Buffer post while YouTube keeps its status)
        if set(item.get("platforms", [])) - set(item.get("status", {})) or item["id"] in also:
            local = src.get(item["id"])
            if not local:
                sys.exit(f"manca il file locale di {item['id']}")
            files[item["video"]] = local["video"]
            if item.get("cover") and local.get("cover"):
                files[item["cover"]] = local["cover"]
    remote = subprocess.check_output(["git", "-C", str(repo), "remote", "get-url", "origin"], text=True).strip()
    tmp = Path(tempfile.mkdtemp(prefix="media-"))
    run(["git", "init", "-q", "-b", "media", tmp])
    for name, path in files.items():
        shutil.copy2(path, tmp / name)
    site = repo / "site"  # home page, privacy policy and terms: Google wants them before the app can be published
    for page in (sorted(site.iterdir()) if site.is_dir() else []):
        if page.is_file():
            shutil.copy2(page, tmp / page.name)
    (tmp / ".nojekyll").write_text("")
    if not (tmp / "index.html").exists():
        (tmp / "index.html").write_text("<!doctype html><meta charset=utf-8><title>media</title>ok\n")
    run(["git", "-C", tmp, "add", "-A"])
    run(["git", "-C", tmp, "-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com", "commit", "-q",
         "-m", f"video in attesa di pubblicazione ({len(files)} file){TRAILER}"])
    run(["git", "-C", tmp, "push", "-q", "-f", remote, "media"])
    shutil.rmtree(tmp)
    print(f"ramo media aggiornato: {', '.join(files) or 'vuoto'}")


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    pa = sub.add_parser("add")
    for name in ("--repo", "--id", "--video", "--when", "--title", "--caption-file", "--description-file"):
        pa.add_argument(name, required=True)
    pa.add_argument("--cover")
    pa.add_argument("--duration", type=float, required=True)
    pa.add_argument("--tags", default="")
    pa.add_argument("--approved", action="store_true")
    pa.add_argument("--cover-variant", choices=["A", "B"])
    pa.add_argument("--format", choices=["short", "standard", "long"])   # short = 25-35 s, dal 13/12/2026
    pa.add_argument("--title-scheme", choices=["S1", "S2", "S3", "S4", "S5", "S6"])
    pa.add_argument("--structure")
    pp = sub.add_parser("approve")
    pp.add_argument("--repo", required=True)
    pp.add_argument("--id", required=True)
    for name in ("stop", "resume"):
        ph = sub.add_parser(name)
        ph.add_argument("--repo", required=True)
        ph.add_argument("--id", required=True)
    ps = sub.add_parser("sync-media")
    ps.add_argument("--repo", required=True)
    ps.add_argument("--also", default="", help="id separati da virgola da mettere online anche se già caricati")
    a = p.parse_args()
    {"add": add, "approve": approve, "stop": lambda x: hold(x, True), "resume": lambda x: hold(x, False),
     "sync-media": sync_media}[a.cmd](a)


if __name__ == "__main__":
    main()
