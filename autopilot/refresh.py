"""Weekly renewal of the Instagram token (valid 60 days), kept encrypted in state/ig_token.enc."""
import sys

from . import instagram
from .common import commit, config, log


def main():
    cfg = config()
    if "instagram" not in cfg.get("platforms", []):
        log("Instagram non attivo: niente da rinnovare.")
        return 0
    path, expires_in = instagram.refresh(cfg)
    commit("rinnovato il token di Instagram (cifrato)", [path])
    log(f"Token di Instagram rinnovato: vale altri {int(expires_in or 0) // 86400} giorni.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
