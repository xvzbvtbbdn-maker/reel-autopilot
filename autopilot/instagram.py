"""Instagram Reels with the "Instagram API with Instagram Login" (graph.instagram.com).

For an app that only serves your own account, Meta does not require App Review (Standard Access).
With this login type the video must be at a public URL when the container is created.
"""
import time

from . import state
from .common import ApiError, api_json, mask, request, secret

GRAPH = "https://graph.instagram.com"
METRICS = ["views", "reach", "likes", "comments", "shares", "saved", "total_interactions",
           "ig_reels_avg_watch_time", "ig_reels_video_view_total_time"]


def token():
    return state.load("ig_token") or secret("IG_TOKEN")


def _v(cfg):
    return cfg.get("instagram_api_version", "v25.0")


def me(cfg, tok=None):
    tok = tok or token()
    return api_json(request("GET", f"{GRAPH}/{_v(cfg)}/me",
                            params={"fields": "user_id,username,account_type", "access_token": tok}),
                    "Instagram: account")


def account_id(who):
    return who.get("user_id") or who["id"]


def publishing_limit(cfg, tok, ig_id):
    data = api_json(request("GET", f"{GRAPH}/{_v(cfg)}/{ig_id}/content_publishing_limit",
                            params={"fields": "quota_usage,config", "access_token": tok}),
                    "Instagram: limite pubblicazioni")
    rows = data.get("data") or [{}]
    return rows[0].get("quota_usage"), (rows[0].get("config") or {}).get("quota_total")


def publish(cfg, video_url, caption, cover_url=None, poll_s=20, max_polls=40, synthetic=False):
    """Create a REELS container from a public video URL, wait until FINISHED, publish. Returns {"id", "url"}.

    synthetic=True sets is_ai_generated (Content Publishing API, changelog 22/06/2026): Instagram shows the «AI info»
    label. If Meta refuses the parameter the container is not created, so a reel is never published without the label.
    """
    tok = token()
    ig = account_id(me(cfg, tok))
    params = {"media_type": "REELS", "video_url": video_url, "caption": caption[:2200],
              "share_to_feed": "true", "access_token": tok}
    if synthetic:
        params["is_ai_generated"] = "true"
    if cover_url:
        params["cover_url"] = cover_url
    container = api_json(request("POST", f"{GRAPH}/{_v(cfg)}/{ig}/media", data=params),
                         "Instagram: preparazione del reel")["id"]
    for _ in range(max_polls):
        time.sleep(poll_s)
        s = api_json(request("GET", f"{GRAPH}/{_v(cfg)}/{container}",
                             params={"fields": "status_code,status", "access_token": tok}),
                     "Instagram: stato del reel")
        if s.get("status_code") == "FINISHED":
            break
        if s.get("status_code") in ("ERROR", "EXPIRED"):
            raise ApiError(f"Instagram ha rifiutato il video: {s.get('status')}")
    else:
        raise ApiError("Instagram: il video non è pronto dopo 13 minuti")
    media_id = api_json(request("POST", f"{GRAPH}/{_v(cfg)}/{ig}/media_publish",
                                data={"creation_id": container, "access_token": tok}),
                        "Instagram: pubblicazione")["id"]
    fields = "permalink,timestamp" + (",is_ai_generated" if synthetic else "")
    r = request("GET", f"{GRAPH}/{_v(cfg)}/{media_id}", params={"fields": fields, "access_token": tok})
    if synthetic and r.status_code != 200:          # the reel is already out: never fail on the label check alone
        r = request("GET", f"{GRAPH}/{_v(cfg)}/{media_id}", params={"fields": "permalink,timestamp", "access_token": tok})
    info = api_json(r, "Instagram: link del reel")
    out = {"id": media_id, "url": info.get("permalink", "")}
    if synthetic:
        out["ai_label"] = info.get("is_ai_generated", "non letto")
    return out


def insights(cfg, media_id, tok=None):
    """Reel numbers. Unknown metrics are skipped one by one instead of failing the whole call."""
    tok = tok or token()

    def query(metrics):
        return request("GET", f"{GRAPH}/{_v(cfg)}/{media_id}/insights",
                       params={"metric": ",".join(metrics), "access_token": tok})

    r = query(METRICS)
    if r.status_code == 200:
        data = r.json().get("data", [])
    else:
        data = []
        for m in METRICS:
            rr = query([m])
            if rr.status_code == 200:
                data += rr.json().get("data", [])
    raw = {}
    for d in data:
        values = d.get("values") or []
        raw[d.get("name")] = values[0].get("value") if values else (d.get("total_value") or {}).get("value")
    out = {"views": raw.get("views"), "reach": raw.get("reach"), "likes": raw.get("likes"),
           "comments": raw.get("comments"), "shares": raw.get("shares"), "saves": raw.get("saved")}
    if raw.get("ig_reels_avg_watch_time") is not None:  # milliseconds
        out["avg_view_s"] = round(raw["ig_reels_avg_watch_time"] / 1000, 1)
    if raw.get("ig_reels_video_view_total_time") is not None:  # milliseconds
        out["minutes_watched"] = round(raw["ig_reels_video_view_total_time"] / 60000, 1)
    return {k: v for k, v in out.items() if v is not None}


def refresh(cfg):
    """Renew the 60-day token (must be at least 24 h old) and keep it encrypted in state/."""
    data = api_json(request("GET", f"{GRAPH}/refresh_access_token",
                            params={"grant_type": "ig_refresh_token", "access_token": token()}),
                    "Instagram: rinnovo del token")
    mask(data["access_token"])
    path = state.save("ig_token", data["access_token"])
    return path, data.get("expires_in")
