"""Read-only check of every connection. Publishes nothing and never prints a key.

The outcome is also saved in stats/controllo.md, so it can be read from the repository.
"""
import os
import sys

import requests

from . import instagram, youtube
from .common import STATS, commit, config, load_items, log, media_url, now_utc, scrub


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
    if not _has("IG_TOKEN"):
        pending = True
        lines.append("Instagram: non ancora collegato (manca IG_TOKEN)")
    else:
        ig_ok, ig_lines = instagram_lines(cfg, seen)
        ok = ok and ig_ok
        lines += ig_lines
    pages_ok, line = pages(cfg)
    ok = ok and pages_ok
    lines.append(line)
    lines.append(f"Modalità: {cfg.get('mode', 'approval')} · piattaforme automatiche: {', '.join(platforms)}")
    return ok, pending, lines


def instagram_lines(cfg, seen):
    """Account, token and permissions, last posts and numbers; with PROVA=<reel id> also a video made ready on Instagram and
    then left there: it is not published and disappears by itself after 24 hours."""
    lines = []
    try:
        tok = instagram.token()
        seen.append(tok)
        who = instagram.me(cfg, tok)
        lines.append(f"Instagram OK: @{who.get('username')}, {who.get('followers_count', '?')} follower, "
                     f"{who.get('media_count', '?')} post")
        try:
            info = instagram.token_info(cfg, tok)
        except Exception as e:  # noqa: BLE001 - only a description of the token: the calls below say if it works
            lines.append(f"Instagram: dati del token non letti ({e})")
        else:
            if info["missing"]:
                return False, lines + [f"Instagram NON OK: al token mancano i permessi {', '.join(info['missing'])}"]
            lines.append("Instagram: il token " + ("non scade" if info["never_expires"] else f"scade ({info['expires_at']})")
                         + " e ha i permessi per pubblicare e leggere i numeri")
        used, total = instagram.publishing_limit(cfg, tok, instagram.account_id(cfg))
        lines.append(f"Instagram: pubblicazioni via API nelle ultime 24 ore: {used} su {total}")
        reels = [m for m in instagram.recent(cfg, tok) if m.get("media_product_type") == "REELS"]
        if reels:
            views = instagram.insights(cfg, reels[0]["id"], tok).get("views")
            lines.append(f"Instagram: letti {len(reels)} reel del profilo; visualizzazioni dell'ultimo: "
                         f"{views if views is not None else 'non ancora disponibili'}")
        trial = os.environ.get("PROVA", "").strip()
        if trial:
            item = next(it for _, it in load_items() if it["id"] == trial)
            instagram.prepare(cfg, media_url(cfg, item["video"]), item["instagram"]["caption"],
                              cover_url=media_url(cfg, item["cover"]), synthetic=item.get("synthetic", False), tok=tok)
            lines.append(f"Instagram: prova con «{trial}» riuscita, video pronto e NON pubblicato")
    except Exception as e:  # noqa: BLE001
        return False, lines + [f"Instagram NON OK: {type(e).__name__ if not str(e) else e}"]
    return True, lines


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
