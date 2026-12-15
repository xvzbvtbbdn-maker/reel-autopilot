"""Diagnosi YouTube (15/12/2026): perché gli Short non prendono visualizzazioni. Solo letture, nessuna modifica.

Uso: python -m autopilot.diag (workflow «Diagnosi YouTube», solo a mano).
"""
import datetime as dt

from .common import ApiError, api_json, log, request
from .youtube import ANALYTICS, API, _headers, access_token


def _get(token, path, params, what):
    return api_json(request("GET", f"{API}/{path}", headers=_headers(token), params=params), what)


def main():
    token = access_token()
    try:  # which permissions the YouTube key has (15/12/2026: can the system delete or change a scheduled video?)
        info = request("GET", "https://oauth2.googleapis.com/tokeninfo", params={"access_token": token}).json()
        log(f"PERMESSI DELLA CHIAVE: {info.get('scope', '?')}")
    except Exception as e:  # noqa: BLE001
        log(f"PERMESSI DELLA CHIAVE: non letti ({e})")
    uploads = None
    ch = _get(token, "channels", {"part": "snippet,status,statistics,contentDetails,brandingSettings",
                                  "mine": "true"}, "YouTube: canale")
    for c in ch.get("items", []):
        sn, st, sta = c.get("snippet", {}), c.get("status", {}), c.get("statistics", {})
        bs = c.get("brandingSettings", {}).get("channel", {})
        log(f"CANALE {c.get('id')} «{sn.get('title')}» {sn.get('customUrl')} paese {sn.get('country')} "
            f"creato {sn.get('publishedAt')}")
        log(f"  stato: {st}")
        log(f"  numeri: {sta}")
        log(f"  impostazioni: paese {bs.get('country')}, lingua {bs.get('defaultLanguage')}, "
            f"parole chiave {bs.get('keywords')}")
        uploads = c.get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads")
    ids = []
    if uploads:
        pl = _get(token, "playlistItems", {"part": "contentDetails,status", "playlistId": uploads,
                                           "maxResults": 50}, "YouTube: caricamenti")
        ids = [it["contentDetails"]["videoId"] for it in pl.get("items", [])]
        log(f"VIDEO NEL CANALE ({len(ids)}): {', '.join(ids)}")
    if not ids:
        return
    parts = "snippet,status,contentDetails,statistics,fileDetails,processingDetails,suggestions"
    try:
        data = _get(token, "videos", {"part": parts, "id": ",".join(ids)}, "YouTube: video")
    except ApiError as e:
        log(f"  dettagli del proprietario non letti ({e}): riprovo con le parti pubbliche")
        data = _get(token, "videos", {"part": "snippet,status,contentDetails,statistics", "id": ",".join(ids)},
                    "YouTube: video")
    for v in data.get("items", []):
        sn, st, cd, s = v.get("snippet", {}), v.get("status", {}), v.get("contentDetails", {}), v.get("statistics", {})
        fd = v.get("fileDetails", {})
        vs = (fd.get("videoStreams") or [{}])[0]
        pr = v.get("processingDetails", {})
        log(f"- {v.get('id')} «{sn.get('title')}» pubblicato {sn.get('publishedAt')}, categoria {sn.get('categoryId')}, "
            f"lingua audio {sn.get('defaultAudioLanguage')}, lingua {sn.get('defaultLanguage')}")
        log(f"    stato {st}")
        log(f"    contenuto: durata {cd.get('duration')}, {cd.get('dimension')} {cd.get('definition')}, "
            f"musica/contenuti con licenza {cd.get('licensedContent')}, regioni {cd.get('regionRestriction')}, "
            f"classificazione {cd.get('contentRating')}")
        log(f"    file: {vs.get('widthPixels')}x{vs.get('heightPixels')}, rapporto {vs.get('aspectRatio')}, "
            f"rotazione {vs.get('rotation')}, tipo {fd.get('fileType')}")
        log(f"    elaborazione {pr.get('processingStatus')} {pr.get('processingFailureReason', '')}; "
            f"suggerimenti {v.get('suggestions')}")
        log(f"    numeri {s}; tag {sn.get('tags')}")
    end = dt.date.today()
    start = end - dt.timedelta(days=30)
    for dims in ("creatorContentType", "insightTrafficSourceType", "country", "day"):
        try:
            r = api_json(request("GET", ANALYTICS, headers=_headers(token), params={
                "ids": "channel==MINE", "startDate": start.isoformat(), "endDate": end.isoformat(),
                "metrics": "views,estimatedMinutesWatched", "dimensions": dims,
                "sort": "day" if dims == "day" else "-views"}), f"YouTube Analytics ({dims})")
            log(f"ANALYTICS per {dims}: {r.get('rows')}")
        except ApiError as e:
            log(f"ANALYTICS per {dims}: {e}")


if __name__ == "__main__":
    main()
