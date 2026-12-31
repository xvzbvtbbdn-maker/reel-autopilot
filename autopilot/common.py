"""Shared helpers: config, queue, HTTP with retries, git commits, media URLs.

Secrets come only from environment variables set by GitHub Actions and are never printed.
"""
import datetime as dt
import json
import os
import subprocess
import time
from pathlib import Path

import requests

ROOT = Path(os.environ.get("AUTOPILOT_ROOT", Path(__file__).resolve().parents[1]))
QUEUE = ROOT / "queue"
STATS = ROOT / "stats"


class ApiError(RuntimeError):
    pass


def log(*args):
    print(*args, flush=True)


def mask(value):
    """Hide a secret value in the GitHub Actions log."""
    if value and os.environ.get("GITHUB_ACTIONS"):
        print(f"::add-mask::{value}", flush=True)


def config():
    return json.loads((ROOT / "autopilot.json").read_text(encoding="utf-8"))


def now_utc():
    return dt.datetime.now(dt.timezone.utc)


def parse_time(text):
    t = dt.datetime.fromisoformat(text)
    if t.tzinfo is None:
        raise ValueError(f"publish_at senza fuso orario: {text}")
    return t


def load_items():
    return [(p, json.loads(p.read_text(encoding="utf-8"))) for p in sorted(QUEUE.glob("*.json"))]


def save_json(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def secret(name, required=True):
    value = os.environ.get(name, "").strip()
    if required and not value:
        raise ApiError(f"manca il segreto {name} (GitHub > Settings > Secrets and variables > Actions)")
    mask(value)
    return value


SECRET_NAMES = ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN", "IG_TOKEN")


def scrub(text, seen=()):
    """The repository is public: blank out any secret that a platform might echo back in an error."""
    text = str(text)
    for value in [os.environ.get(n, "").strip() for n in SECRET_NAMES] + list(seen):
        if value and len(value) >= 6:
            text = text.replace(value, "***")
    return text


def request(method, url, *, tries=4, **kw):
    """HTTP call with retries on network errors, 429 and 5xx. Errors never include the query string (tokens)."""
    kw.setdefault("timeout", 120)
    last = "?"
    for i in range(tries):
        try:
            r = requests.request(method, url, **kw)
        except requests.RequestException as e:
            last = type(e).__name__
            time.sleep(5 * (i + 1))
            continue
        if r.status_code in (429, 500, 502, 503, 504) and i < tries - 1:
            last = f"HTTP {r.status_code}"
            time.sleep(10 * (i + 1))
            continue
        return r
    raise ApiError(f"{method} {url.split('?')[0]} non riuscita: {last}")


def api_json(r, what):
    """Return the JSON body or raise ApiError with the platform's own message."""
    try:
        data = r.json()
    except ValueError:
        data = {}
    err = data.get("error") if isinstance(data, dict) else None
    if r.status_code >= 400 or err:
        if isinstance(err, dict):
            msg = err.get("error_user_msg") or err.get("message") or json.dumps(err)[:300]
        else:
            msg = str(err or r.text[:300])
        raise ApiError(f"{what}: HTTP {r.status_code} - {msg}")
    return data


def _git(*args, check=True):
    return subprocess.run(["git", *args], cwd=ROOT, check=check)


def commit(message, paths):
    """Commit and push immediately, so that a crash can never lead to a double post."""
    if not os.environ.get("GITHUB_ACTIONS"):
        log(f"[locale] commit saltato: {message}")
        return
    _git("config", "user.name", "github-actions[bot]")
    _git("config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com")
    _git("add", *[str(p) for p in paths])
    if _git("diff", "--cached", "--quiet", check=False).returncode == 0:
        return
    _git("commit", "-q", "-m", message)
    for i in range(5):
        if _git("push", "-q", check=False).returncode == 0:
            return
        _git("pull", "-q", "--rebase", check=False)
        time.sleep(3 * (i + 1))
    raise ApiError("push su GitHub non riuscito")


def update_item(path, change, message):
    """Change one queue file and push it. Two jobs (YouTube, Instagram) may write the same file at the same moment: if the push
    is refused the change is made again on the newest version, so neither result is lost. Returns the item as saved."""
    for i in range(6):
        item = json.loads(Path(path).read_text(encoding="utf-8"))
        change(item)
        save_json(path, item)
        if not os.environ.get("GITHUB_ACTIONS"):
            log(f"[locale] commit saltato: {message}")
            return item
        _git("config", "user.name", "github-actions[bot]")
        _git("config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com")
        _git("add", str(path))
        if _git("diff", "--cached", "--quiet", check=False).returncode == 0:
            return item
        _git("commit", "-q", "-m", message)
        if _git("push", "-q", check=False).returncode == 0:
            return item
        time.sleep(3 * (i + 1))
        if _git("fetch", "-q", "origin", "main", check=False).returncode == 0:
            _git("reset", "-q", "--hard", "FETCH_HEAD")
        else:
            _git("reset", "-q", "--hard", "HEAD~1", check=False)
    raise ApiError("push su GitHub non riuscito")


def media_url(cfg, name):
    """Public URL of a file on the `media` branch: GitHub Pages if active (served as video/mp4), else raw."""
    repo = os.environ.get("GITHUB_REPOSITORY") or cfg.get("repository", "")
    owner, _, repo_name = repo.partition("/")
    base = (cfg.get("media_base_url") or "auto").strip()
    if base == "auto":
        pages = f"https://{owner.lower()}.github.io/{repo_name}"
        try:
            ok = requests.head(f"{pages}/{name}", timeout=20, allow_redirects=True).status_code == 200
        except requests.RequestException:
            ok = False
        base = pages if ok else f"https://raw.githubusercontent.com/{repo}/media"
    return f"{base.rstrip('/')}/{name}"


def download(url, dest):
    r = request("GET", url, stream=True)
    if r.status_code != 200:
        raise ApiError(f"download del video non riuscito: HTTP {r.status_code}")
    with open(dest, "wb") as f:
        for chunk in r.iter_content(1 << 20):
            f.write(chunk)
    return Path(dest)
