"""Read-only check of every connection. Publishes nothing and never prints a key."""
import sys

from . import instagram, state, youtube
from .common import config, log


def main():
    cfg = config()
    ok = True
    platforms = cfg.get("platforms", [])
    if "youtube" in platforms:
        try:
            ch = youtube.channel()
            subs = ch.get("statistics", {}).get("subscriberCount", "?")
            log(f"YouTube OK: canale «{ch['snippet']['title']}», {subs} iscritti")
        except Exception as e:  # noqa: BLE001
            ok = False
            log(f"YouTube NON OK: {e}")
    if "instagram" in platforms:
        try:
            tok = instagram.token()
            who = instagram.me(cfg, tok)
            log(f"Instagram OK: @{who.get('username')} (account {who.get('account_type', '?')})")
            used, total = instagram.publishing_limit(cfg, tok, instagram.account_id(who))
            log(f"  pubblicazioni via API nelle ultime 24 ore: {used} su {total}")
        except Exception as e:  # noqa: BLE001
            ok = False
            log(f"Instagram NON OK: {e}")
    try:
        state._fernet()
        log("STATE_KEY OK")
    except Exception as e:  # noqa: BLE001
        ok = False
        log(f"STATE_KEY NON OK: {e}")
    log(f"Modalità: {cfg.get('mode', 'approval')} · piattaforme automatiche: {', '.join(platforms)}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
