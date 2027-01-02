"""Numbers of the long videos (over 3 minutes) on the YouTube channel, also when uploaded by hand.

Read only. Writes stats/lunghi.json. Usage: python -m autopilot.lunghi [--prova]
--prova also reads the 3 newest uploads of any length, to check that every number can be read.
"""
import datetime as dt
import json
import re
import sys

from .common import STATS, ApiError, api_json, commit, log, now_utc, request, scrub
from .youtube import ANALYTICS, API, _headers, access_token

GROUPS = {
    "base": {"metrics": "views,engagedViews,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,"
                        "likes,comments,shares,subscribersGained"},
    "copertina": {"metrics": "videoThumbnailImpressions,videoThumbnailImpressionsClickRate"},
    "provenienza": {"metrics": "views", "dimensions": "insightTrafficSourceType", "sort": "-views"},
    "paesi": {"metrics": "views", "dimensions": "country", "sort": "-views", "maxResults": "8"},
    "per_giorno": {"metrics": "views", "dimensions": "day", "sort": "day"},
    "tenuta": {"metrics": "audienceWatchRatio", "dimensions": "elapsedVideoTimeRatio"},
}


def seconds(iso):
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    d, h, mi, s = (int(x or 0) for x in m.groups()) if m else (0, 0, 0, 0)
    return d * 86400 + h * 3600 + mi * 60 + s


def table(data):
    names = [c["name"] for c in data.get("columnHeaders", [])]
    return [dict(zip(names, r)) for r in data.get("rows") or []]


def thin(curve, length):
    """Retention curve in about 20 points: second of the video -> share of viewers still there."""
    step = max(1, len(curve) // 20)
    return [[round(p["elapsedVideoTimeRatio"] * length), round(p["audienceWatchRatio"], 3)] for p in curve[::step]]


COVER = [  # the thumbnail numbers are accepted only in some report shapes: the first one that answers is used
    {"dimensions": "video", "sort": "-videoThumbnailImpressions", "maxResults": "10"},
    {"dimensions": "video", "sort": "-views", "maxResults": "10", "metrics": "views,videoThumbnailImpressions,videoThumbnailImpressionsClickRate"},
    {"dimensions": "day", "sort": "day"},
    {"metrics": "views,videoThumbnailImpressions,videoThumbnailImpressionsClickRate"},
    {"dimensions": "creatorContentType"},
]


def cover(token, vid, start):
    for n, extra in enumerate(COVER):
        params = {"ids": "channel==MINE", "startDate": start, "endDate": dt.date.today().isoformat(), "filters": f"video=={vid}",
                  **GROUPS["copertina"], **extra}
        r = request("GET", ANALYTICS, headers=_headers(token), params=params)
        if r.status_code == 200:
            log(f"  {vid} copertina: letta con il modo {n + 1}")
            return table(r.json())
        log(f"  {vid} copertina, modo {n + 1}: HTTP {r.status_code}")
    return None


def report(token, vid, start, length):
    out = {}
    for name, extra in GROUPS.items():
        if name == "copertina":
            out[name] = cover(token, vid, start)
            continue
        params = {"ids": "channel==MINE", "startDate": start, "endDate": dt.date.today().isoformat(),
                  "filters": f"video=={vid}", **extra}
        try:
            rows = table(api_json(request("GET", ANALYTICS, headers=_headers(token), params=params), f"Analytics {name}"))
        except ApiError as e:
            log(f"  {vid} {name}: non letto ({scrub(e)})")
            continue
        out[name] = (rows[0] if rows else {}) if name == "base" else thin(rows, length) if name == "tenuta" else rows
    return out


def main(prova=False):
    token = access_token()
    h = _headers(token)
    ch = api_json(request("GET", f"{API}/channels", headers=h, params={"part": "contentDetails,statistics,snippet", "mine": "true"}),
                  "YouTube: canale")["items"][0]
    up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, page = [], None
    for _ in range(4):
        q = {"part": "contentDetails", "playlistId": up, "maxResults": 50, **({"pageToken": page} if page else {})}
        pl = api_json(request("GET", f"{API}/playlistItems", headers=h, params=q), "YouTube: caricamenti")
        ids += [i["contentDetails"]["videoId"] for i in pl.get("items", [])]
        page = pl.get("nextPageToken")
        if not page:
            break
    vids = []
    for i in range(0, len(ids), 50):
        vids += api_json(request("GET", f"{API}/videos", headers=h, params={
            "part": "snippet,contentDetails,statistics,status", "id": ",".join(ids[i:i + 50])}), "YouTube: video").get("items", [])
    public = [v for v in vids if v["status"].get("privacyStatus") == "public"]
    chosen = [v for v in public if seconds(v["contentDetails"].get("duration")) > 180]
    if prova:
        chosen += public[3:6]
    rows = []
    for v in chosen:
        length, s = seconds(v["contentDetails"].get("duration")), v.get("statistics", {})
        rows.append({"id": v["id"], "titolo": v["snippet"]["title"], "pubblicato": v["snippet"]["publishedAt"], "durata_s": length,
                     "visualizzazioni_ora": int(s.get("viewCount", 0)), "mi_piace": int(s.get("likeCount", 0)),
                     "commenti": int(s.get("commentCount", 0)), **report(token, v["id"], v["snippet"]["publishedAt"][:10], length)})
    res = {"aggiornato": now_utc().isoformat()[:16], "canale": ch["snippet"]["title"],
           "iscritti": ch["statistics"].get("subscriberCount"), "video": rows}
    if prova:
        log(json.dumps(res, ensure_ascii=False, indent=1))
        return 0
    STATS.mkdir(exist_ok=True)
    (STATS / "lunghi.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n")
    log(f"Video lunghi letti: {len(rows)}")
    commit("numeri dei video lunghi", [STATS / "lunghi.json"])
    return 0


if __name__ == "__main__":
    sys.exit(main("--prova" in sys.argv))
