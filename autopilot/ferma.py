"""Cancel the scheduled release of videos already uploaded to YouTube: they stay on the channel, private. Nothing is deleted.

Works only while "youtube_paused" is true in autopilot.json, and only on videos whose time has not come yet.
"""
import json
import sys

from . import youtube
from .common import ApiError, api_json, config, load_items, log, now_utc, parse_time, request, scrub, update_item

KEEP = ("embeddable", "license", "publicStatsViewable", "selfDeclaredMadeForKids", "containsSyntheticMedia")


def unschedule(token, video_id):
    def read():
        data = api_json(request("GET", f"{youtube.API}/videos", params={"part": "status", "id": video_id},
                                headers=youtube._headers(token)), "YouTube: lettura")
        if not data.get("items"):
            raise ApiError("video non trovato")
        return data["items"][0]["status"]
    old = read()
    if old.get("privacyStatus") != "private":
        raise ApiError(f"non è privato ({old.get('privacyStatus')}): lasciato com'è")
    status = {k: old[k] for k in KEEP if k in old}
    status["privacyStatus"] = "private"
    api_json(request("PUT", f"{youtube.API}/videos", params={"part": "status"},
                     headers=youtube._headers(token, {"Content-Type": "application/json"}),
                     data=json.dumps({"id": video_id, "status": status})), "YouTube: annullo dell'uscita")
    new = read()
    if new.get("publishAt") or new.get("privacyStatus") != "private":
        raise ApiError("l'uscita risulta ancora programmata")


def main():
    if not config().get("youtube_paused"):
        log("YouTube non è in pausa: non cambio niente.")
        return 0
    now, failures, token = now_utc(), 0, None
    for path, item in load_items():
        st = item.get("status", {}).get("youtube", {})
        if not st.get("scheduled_for") or parse_time(item["publish_at"]) <= now:
            continue
        try:
            token = token or youtube.access_token()
            unschedule(token, st["id"])
            update_item(path, lambda it: it["status"]["youtube"].update(stopped=True), f"uscita annullata: {item['id']} su youtube")
            log(f"{item['id']}: uscita annullata, resta privato")
        except Exception as e:  # noqa: BLE001 - try every video
            failures += 1
            log(f"{item['id']}: ERRORE {scrub(e)}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
