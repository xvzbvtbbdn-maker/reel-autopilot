"""YouTube Shorts: upload (Data API v3, resumable) and numbers (Data API + YouTube Analytics API).

Since 2 November 2026 uploads from unverified API projects are no longer locked to private.
"""
import datetime as dt
import json
import os

from .common import ApiError, api_json, log, mask, request, secret

TOKEN_URL = "https://oauth2.googleapis.com/token"
UPLOAD_URL = "https://www.googleapis.com/upload/youtube/v3/videos"
API = "https://www.googleapis.com/youtube/v3"
ANALYTICS = "https://youtubeanalytics.googleapis.com/v2/reports"
ANALYTICS_METRICS = ("views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,"
                     "likes,comments,shares,subscribersGained")


def access_token():
    r = request("POST", TOKEN_URL, data={
        "client_id": secret("YT_CLIENT_ID"),
        "client_secret": secret("YT_CLIENT_SECRET"),
        "refresh_token": secret("YT_REFRESH_TOKEN"),
        "grant_type": "refresh_token",
    })
    try:
        data = r.json()
    except ValueError:
        data = {}
    if r.status_code != 200 or "access_token" not in data:
        hint = (" La chiave di YouTube è scaduta o revocata: va rifatta (guida, parte 2)."
                if data.get("error") == "invalid_grant" else "")
        raise ApiError(f"YouTube: accesso non riuscito ({data.get('error', r.status_code)}).{hint}")
    mask(data["access_token"])
    return data["access_token"]


def _headers(token, extra=None):
    h = {"Authorization": f"Bearer {token}"}
    h.update(extra or {})
    return h


def channel(token=None):
    token = token or access_token()
    data = api_json(request("GET", f"{API}/channels", params={"part": "snippet,statistics", "mine": "true"},
                            headers=_headers(token)), "YouTube: canale")
    items = data.get("items") or []
    if not items:
        raise ApiError("YouTube: su questo account Google non c'è un canale")
    return items[0]


def upload(path, yt, synthetic=False, publish_at=None):
    """Upload one vertical video (< 3 min = Short). Returns {"id", "url"}.

    With publish_at (an aware datetime in the future) the video is uploaded private and YouTube itself makes it public
    at that moment (status.publishAt): the reel comes out on time even if nobody starts the workflow then (15/12/2026).
    """
    token = access_token()
    body = {
        "snippet": {
            "title": yt["title"][:100],
            "description": yt.get("description", "")[:4900],
            "tags": yt.get("tags", [])[:30],
            "categoryId": str(yt.get("category_id", "27")),
            # 22/12/2026: the channel spoke English until 16/12; telling YouTube the title and the audio are Italian
            # helps it pick an Italian test audience for each new Short.
            "defaultLanguage": yt.get("language", "it"),
            "defaultAudioLanguage": yt.get("audio_language", yt.get("language", "it")),
        },
        "status": {
            "privacyStatus": yt.get("privacy", "public"),
            "selfDeclaredMadeForKids": False,
            "containsSyntheticMedia": bool(synthetic),
        },
    }
    if publish_at is not None:
        body["status"]["privacyStatus"] = "private"
        body["status"]["publishAt"] = publish_at.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    size = os.path.getsize(path)
    r = request("POST", UPLOAD_URL, params={"uploadType": "resumable", "part": "snippet,status"},
                headers=_headers(token, {"Content-Type": "application/json; charset=UTF-8",
                                         "X-Upload-Content-Type": "video/mp4",
                                         "X-Upload-Content-Length": str(size)}),
                data=json.dumps(body))
    if r.status_code != 200 or "Location" not in r.headers:
        api_json(r, "YouTube: avvio del caricamento")
        raise ApiError("YouTube: nessun indirizzo di caricamento ricevuto")
    with open(path, "rb") as f:
        r = request("PUT", r.headers["Location"], tries=1, timeout=900, data=f,
                    headers=_headers(token, {"Content-Type": "video/mp4", "Content-Length": str(size)}))
    video_id = api_json(r, "YouTube: caricamento")["id"]
    out = {"id": video_id, "url": f"https://www.youtube.com/shorts/{video_id}"}
    if publish_at is not None:
        out["scheduled_for"] = body["status"]["publishAt"]
    return out


def stats(videos):
    """videos: list of (video_id, 'YYYY-MM-DD' publish date). Returns {video_id: {metric: value}}."""
    if not videos:
        return {}
    token = access_token()
    out = {}
    # Channel check (11/12): videos are public but get almost no views; log the channel's own status too.
    # One read-only call (youtube.readonly); a problem here never costs the video numbers.
    try:
        ch = api_json(request("GET", f"{API}/channels", headers=_headers(token),
                              params={"part": "status,statistics", "mine": "true"}), "YouTube: stato del canale")
        for c in ch.get("items", []):
            cs, cst = c.get("status", {}), c.get("statistics", {})
            log(f"  canale {c.get('id', '?')}: visibilità {cs.get('privacyStatus', '?')}, collegato {cs.get('isLinked', '?')}, "
                f"video lunghi {cs.get('longUploadsStatus', '?')}, per bambini {cs.get('madeForKids', '?')} "
                f"(dichiarato {cs.get('selfDeclaredMadeForKids', '?')}), iscritti {cst.get('subscriberCount', '?')}, "
                f"video {cst.get('videoCount', '?')}, visualizzazioni {cst.get('viewCount', '?')}")
    except ApiError as e:
        log(f"  YouTube: stato del canale non letto ({e})")
    ids = [v for v, _ in videos]
    for i in range(0, len(ids), 50):
        data = api_json(request("GET", f"{API}/videos", headers=_headers(token),
                                params={"part": "statistics,status", "id": ",".join(ids[i:i + 50])}),
                        "YouTube: statistiche")
        for item in data.get("items", []):
            s = item.get("statistics", {})
            st = item.get("status", {})
            out[item["id"]] = {"views": int(s.get("viewCount", 0)), "likes": int(s.get("likeCount", 0)),
                               "comments": int(s.get("commentCount", 0)), "privacy": st.get("privacyStatus", "")}
            # Visibility check (10/12): a video that is not public, still processing or rejected gets no views.
            extra = ", ".join(f"{k}={st[k]}" for k in ("rejectionReason", "failureReason") if st.get(k))
            log(f"  {item['id']}: visibilità {st.get('privacyStatus', '?')}, caricamento {st.get('uploadStatus', '?')}, "
                f"per bambini {st.get('madeForKids', '?')}, incorporabile {st.get('embeddable', '?')}"
                + (f", {extra}" if extra else ""))
        missing = set(ids[i:i + 50]) - {it["id"] for it in data.get("items", [])}
        for vid in sorted(missing):  # deleted, or not visible to this account
            log(f"  {vid}: NON TROVATO dall'API (cancellato o non accessibile)")
    today = dt.date.today().isoformat()
    for video_id, start in videos:
        try:
            data = api_json(request("GET", ANALYTICS, headers=_headers(token), params={
                "ids": "channel==MINE", "startDate": start, "endDate": today,
                "metrics": ANALYTICS_METRICS, "filters": f"video=={video_id}"}), "YouTube Analytics")
        except ApiError as e:
            log(f"  YouTube Analytics {video_id}: {e}")
            continue
        rows = data.get("rows") or []
        if not rows:
            continue  # Analytics usually lags 1-2 days behind
        row = dict(zip([c["name"] for c in data.get("columnHeaders", [])], rows[0]))
        o = out.setdefault(video_id, {})
        if row.get("views") is not None:
            o["_an_views"] = int(row["views"])
        o["avg_view_s"] = round(float(row.get("averageViewDuration", 0)), 1)
        o["avg_view_pct"] = round(float(row.get("averageViewPercentage", 0)), 1)
        o["minutes_watched"] = round(float(row.get("estimatedMinutesWatched", 0)), 1)
        o["shares"] = int(row.get("shares", 0))
        o["subs_gained"] = int(row.get("subscribersGained", 0))
    # Engaged views (= viewers who stayed past the first seconds, no loops): what YouTube counts for the Partner
    # Program. Separate call, so a problem here never costs the other numbers.
    for video_id, start in videos:
        try:
            data = api_json(request("GET", ANALYTICS, headers=_headers(token), params={
                "ids": "channel==MINE", "startDate": start, "endDate": today,
                "metrics": "engagedViews", "filters": f"video=={video_id}"}), "YouTube Analytics (visualizzazioni coinvolte)")
        except ApiError as e:
            log(f"  YouTube Analytics {video_id} (visualizzazioni coinvolte): {e}")
            continue
        rows = data.get("rows") or []
        if not rows:
            continue
        row = dict(zip([c["name"] for c in data.get("columnHeaders", [])], rows[0]))
        if row.get("engagedViews") is None:
            continue
        o = out.setdefault(video_id, {})
        o["engaged_views"] = int(row["engagedViews"])
        if o.get("_an_views"):
            o["engaged_pct"] = round(100 * o["engaged_views"] / o["_an_views"], 1)
    for o in out.values():
        o.pop("_an_views", None)
    return out
