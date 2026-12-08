"""Renewal of the Instagram token (valid 60 days), kept encrypted in state/ig_token.enc.

Runs every day but renews only when the last renewal is at least 6 days old. A failed renewal is
tolerated while the current token still works (Meta refuses to renew a token in its first 24 hours);
after 3 failures in a row the run fails, so the problem shows up in GitHub.
"""
import json
import os
import sys

from . import instagram
from .common import STATE, commit, config, log, now_utc, parse_time, save_json

META = STATE / "ig_refresh.json"
EVERY_DAYS = 6
MAX_FAILS = 3


def _meta():
    try:
        return json.loads(META.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def configured():
    has_token = bool(os.environ.get("IG_TOKEN", "").strip()) or (STATE / "ig_token.enc").exists()
    return has_token and bool(os.environ.get("STATE_KEY", "").strip())


def main():
    cfg = config()
    if "instagram" not in cfg.get("platforms", []):
        log("Instagram non attivo: niente da rinnovare.")
        return 0
    if not configured():
        log("Instagram non ancora collegato (mancano IG_TOKEN o STATE_KEY): niente da rinnovare.")
        return 0
    meta, now = _meta(), now_utc()
    last = meta.get("last_ok")
    if last and (now - parse_time(last)).days < EVERY_DAYS:
        log(f"Token rinnovato il {last[:10]}: non serve ancora rinnovarlo.")
        return 0
    try:
        path, expires_in = instagram.refresh(cfg)
    except Exception as e:  # noqa: BLE001 - decide below whether this is a real problem
        meta.update(fails=meta.get("fails", 0) + 1, last_error=str(e)[:300],
                    last_error_at=now.isoformat(timespec="seconds"))
        save_json(META, meta)
        commit("rinnovo del token di Instagram rimandato", [META])
        try:
            instagram.me(cfg)
            works = True
        except Exception:  # noqa: BLE001
            works = False
        if works and meta["fails"] < MAX_FAILS:
            log(f"Rinnovo rimandato a domani (tentativo {meta['fails']}): il token attuale funziona ancora. {e}")
            return 0
        log(f"Rinnovo del token NON riuscito ({meta['fails']} volte di fila): {e}")
        return 1
    days = int(expires_in or 0) // 86400
    save_json(META, {"last_ok": now.isoformat(timespec="seconds"), "fails": 0, "valid_days": days})
    commit("rinnovato il token di Instagram (cifrato)", [path, META])
    log(f"Token di Instagram rinnovato: vale altri {days} giorni.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
