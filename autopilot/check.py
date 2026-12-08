"""Read-only check of every connection. Publishes nothing and never prints a key.

The outcome is also saved in stats/controllo.md, so it can be read from the repository.
"""
import os
import sys

import requests

from . import instagram, state, youtube
from .common import STATE, STATS, commit, config, log, now_utc

SECRET_NAMES = ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN", "IG_TOKEN", "STATE_KEY")


def _has(*names):
    return all(os.environ.get(n, "").strip() for n in names)


def run_checks(cfg, seen):
    """Returns (ok, pending, lines): pending = some keys are simply not added yet (not an error)."""
    lines, ok, pending = [], True, False
    platforms = cfg.get("platforms", [])
    if "youtube" in platforms and not _has("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"):
        pending = True
        lines.append("YouTube: non ancora collegato (mancano YT_CLIENT_ID, YT_CLIENT_SECRET o YT_REFRESH_TOKEN)")
    elif "youtube" in platforms:
        try:
            ch = youtube.channel()
            subs = ch.get("statistics", {}).get("subscriberCount", "?")
            lines.append(f"YouTube OK: canale «{ch['snippet']['title']}», {subs} iscritti")
        except Exception as e:  # noqa: BLE001
            ok = False
            lines.append(f"YouTube NON OK: {e}")
    if "instagram" in platforms and not (_has("IG_TOKEN") or (STATE / "ig_token.enc").exists()):
        pending = True
        lines.append("Instagram: non ancora collegato (manca IG_TOKEN)")
    elif "instagram" in platforms:
        try:
            tok = instagram.token()
            seen.append(tok)
            who = instagram.me(cfg, tok)
            lines.append(f"Instagram OK: @{who.get('username')} (account {who.get('account_type', '?')})")
            used, total = instagram.publishing_limit(cfg, tok, instagram.account_id(who))
            lines.append(f"Instagram: pubblicazioni via API nelle ultime 24 ore: {used} su {total}")
        except Exception as e:  # noqa: BLE001
            ok = False
            lines.append(f"Instagram NON OK: {e}")
    pages_ok, line = pages(cfg)
    ok = ok and pages_ok
    lines.append(line)
    if not _has("STATE_KEY"):
        pending = True
        lines.append("STATE_KEY: non ancora aggiunta")
    else:
        try:
            state._fernet()
            lines.append("STATE_KEY OK")
        except Exception as e:  # noqa: BLE001
            ok = False
            lines.append(f"STATE_KEY NON OK: {e}")
    lines.append(f"Modalità: {cfg.get('mode', 'approval')} · piattaforme automatiche: {', '.join(platforms)}")
    return ok, pending, lines


def pages(cfg):
    """GitHub Pages serves the videos as video/mp4 (guide, part 5)."""
    repo = os.environ.get("GITHUB_REPOSITORY") or cfg.get("repository", "")
    owner, _, name = repo.partition("/")
    try:
        code = requests.head(f"https://{owner.lower()}.github.io/{name}/index.html", timeout=20,
                             allow_redirects=True).status_code
    except requests.RequestException as e:
        code = type(e).__name__
    if code == 200:
        return True, "Pages OK: la cartella dei video è online"
    return False, f"Pages NON attivo ({code}): Settings › Pages › Deploy from a branch › media › / (root) › Save"


def scrub(line, seen=()):
    """The file is public: blank out any secret that a platform might echo back in an error."""
    for value in [os.environ.get(n, "").strip() for n in SECRET_NAMES] + list(seen):
        if value and len(value) >= 6:
            line = line.replace(value, "***")
    return line


def main():
    cfg = config()
    seen = []
    ok, pending, lines = run_checks(cfg, seen)
    lines = [scrub(line, seen) for line in lines]
    for line in lines:
        log(line)
    stamp = now_utc().strftime("%Y-%m-%d %H:%M")
    STATS.mkdir(exist_ok=True)
    path = STATS / "controllo.md"
    verdict = "qualcosa non va" if not ok else ("manca ancora qualcosa" if pending else "tutto collegato")
    path.write_text(f"# Controllo collegamenti\n\nUltimo controllo: {stamp} (UTC) — **{verdict}**\n\n"
                    + "".join(f"- {line}\n" for line in lines), encoding="utf-8")
    commit(f"controllo collegamenti {stamp}: {verdict}", [path])
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
