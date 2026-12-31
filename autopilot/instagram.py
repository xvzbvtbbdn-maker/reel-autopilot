"""Instagram Reels with the "Instagram API with Unified login" (graph.facebook.com).

One app, one account of ours: Standard Access is enough, no App Review and no Facebook Page.
The token comes from the App Dashboard (API setup with Unified login > Generate access tokens). It is a system-user token of
the business portfolio: it never expires, so nothing renews it, and `/me` does not answer with the Instagram account. Every
call uses the account id written in autopilot.json ("instagram_account_id"), which is not a secret.
The video must be at a public URL when the container is created.
"""
import datetime as dt
import re
import time

from .common import ApiError, api_json, now_utc, request, secret

GRAPH = "https://graph.facebook.com"
NEEDED = ("instagram_basic", "instagram_content_publish", "instagram_manage_insights")
METRICS = ["views", "reach", "likes", "comments", "shares", "saved", "total_interactions",
           "ig_reels_avg_watch_time", "ig_reels_video_view_total_time", "reels_skip_rate"]


def token():
    tok = secret("IG_TOKEN")
    if tok.startswith("IG"):
        raise ApiError("IG_TOKEN è del vecchio tipo (Instagram login). Serve quello di «API setup with Unified login», "
                       "che comincia per EAA")
    return tok


def _url(cfg, path):
    return f"{GRAPH}/{cfg.get('instagram_api_version', 'v26.0')}/{path}"


def account_id(cfg):
    ig = str(cfg.get("instagram_account_id") or "").strip()
    if not ig.isdigit():
        raise ApiError("in autopilot.json manca «instagram_account_id», il numero dell'account Instagram")
    return ig


def me(cfg, tok=None):
    """The Instagram account the reels go to."""
    return api_json(request("GET", _url(cfg, account_id(cfg)),
                            params={"fields": "id,username,followers_count,media_count", "access_token": tok or token()}),
                    "Instagram: account")


def token_info(cfg, tok=None):
    """{"valid", "never_expires", "expires_at", "missing"}: Meta's own answer about the token (never the token itself)."""
    tok = tok or token()
    data = api_json(request("GET", _url(cfg, "debug_token"), params={"input_token": tok, "access_token": tok}),
                    "Instagram: controllo del token").get("data") or {}
    scopes = set(data.get("scopes") or [])
    return {"valid": bool(data.get("is_valid")), "never_expires": data.get("expires_at") == 0,
            "expires_at": data.get("expires_at"), "missing": [s for s in NEEDED if s not in scopes]}


def publishing_limit(cfg, tok, ig_id):
    data = api_json(request("GET", _url(cfg, f"{ig_id}/content_publishing_limit"),
                            params={"fields": "quota_usage,config", "access_token": tok}),
                    "Instagram: limite pubblicazioni")
    rows = data.get("data") or [{}]
    return rows[0].get("quota_usage"), (rows[0].get("config") or {}).get("quota_total")


def recent(cfg, tok=None, limit=50, pages=1):
    """The last posts of the profile, whoever published them (this program, Buffer or the phone)."""
    out, after = [], None
    for _ in range(pages):
        params = {"fields": "id,caption,permalink,timestamp,media_product_type", "limit": limit, "access_token": tok or token()}
        if after:
            params["after"] = after
        data = api_json(request("GET", _url(cfg, f"{account_id(cfg)}/media"), params=params), "Instagram: ultimi post")
        out += data.get("data") or []
        paging = data.get("paging") or {}
        after = (paging.get("cursors") or {}).get("after")
        if not after or not paging.get("next"):
            break
    return out


def first_line(caption):
    lines = [x for x in (caption or "").splitlines() if x.strip()]
    return re.sub(r"\s+", " ", lines[0]).strip().casefold() if lines else ""


def _when(text):
    return dt.datetime.fromisoformat(re.sub(r"([+-]\d\d)(\d\d)$", r"\1:\2", text.replace("Z", "+00:00")))


def already_out(cfg, caption, tok=None, days=14):
    """The same reel (same first line of the caption, for example «... · Puntata 2 di 9») already on the profile, or None.
    It covers a crash after publishing and a reel that Buffer has already put out. It cannot see a Buffer post set for the same
    minute: that one must be deleted from Buffer before the reel gets "instagram" in its platforms."""
    want = first_line(caption)
    since = now_utc() - dt.timedelta(days=days)
    for m in recent(cfg, tok) if want else []:
        if first_line(m.get("caption")) == want and _when(m["timestamp"]) >= since:
            return {"id": m["id"], "url": m.get("permalink", ""), "already_out": m["timestamp"]}
    return None


def _status(cfg, tok, container):
    return api_json(request("GET", _url(cfg, container), params={"fields": "status_code,status", "access_token": tok}),
                    "Instagram: stato del reel")


def prepare(cfg, video_url, caption, cover_url=None, poll_s=20, max_polls=40, synthetic=False, tok=None):
    """Create a REELS container and wait until Instagram has the video ready. Nothing is public yet: a container that nobody
    publishes disappears after 24 hours. Returns its id.

    synthetic=True sets is_ai_generated: Instagram shows the «AI info» label. If Meta refuses the parameter the container
    is not created, so a reel is never published without the label.
    """
    tok = tok or token()
    params = {"media_type": "REELS", "video_url": video_url, "caption": caption[:2200], "share_to_feed": "true",
              "access_token": tok}
    if synthetic:
        params["is_ai_generated"] = "true"
    if cover_url:
        params["cover_url"] = cover_url
    container = api_json(request("POST", _url(cfg, f"{account_id(cfg)}/media"), data=params),
                         "Instagram: preparazione del reel")["id"]
    for _ in range(max_polls):
        time.sleep(poll_s)
        s = _status(cfg, tok, container)
        if s.get("status_code") == "FINISHED":
            return container
        if s.get("status_code") in ("ERROR", "EXPIRED"):
            raise ApiError(f"Instagram ha rifiutato il video: {s.get('status')}")
    raise ApiError("Instagram: il video non è pronto dopo 13 minuti")


def release(cfg, container, caption, synthetic=False, tok=None):
    """Publish a prepared container. Returns {"id", "url"}; if the same reel is already on the profile nothing is published
    and the result carries "already_out"."""
    tok = tok or token()
    twin = already_out(cfg, caption, tok)
    if twin:
        return twin
    try:
        media_id = api_json(request("POST", _url(cfg, f"{account_id(cfg)}/media_publish"),
                                    data={"creation_id": container, "access_token": tok}),
                            "Instagram: pubblicazione")["id"]
    except ApiError:
        # the answer can get lost after the reel went out: look before calling it a failure
        if _status(cfg, tok, container).get("status_code") == "PUBLISHED":
            out = already_out(cfg, caption, tok)
            if out:
                return {"id": out["id"], "url": out["url"]}
        raise
    fields = "permalink,timestamp" + (",is_ai_generated" if synthetic else "")
    r = request("GET", _url(cfg, media_id), params={"fields": fields, "access_token": tok})
    if synthetic and r.status_code != 200:          # the reel is already out: never fail on the label check alone
        r = request("GET", _url(cfg, media_id), params={"fields": "permalink,timestamp", "access_token": tok})
    info = api_json(r, "Instagram: link del reel")
    out = {"id": media_id, "url": info.get("permalink", "")}
    if synthetic:
        out["ai_label"] = info.get("is_ai_generated", "non letto")
    return out


def publish(cfg, video_url, caption, cover_url=None, poll_s=20, max_polls=40, synthetic=False):
    """prepare() and release() in one go."""
    tok = token()
    return release(cfg, prepare(cfg, video_url, caption, cover_url, poll_s, max_polls, synthetic, tok), caption, synthetic, tok)


def insights(cfg, media_id, tok=None):
    """Reel numbers. Unknown metrics are skipped one by one instead of failing the whole call."""
    tok = tok or token()

    def query(metrics):
        return request("GET", _url(cfg, f"{media_id}/insights"), params={"metric": ",".join(metrics), "access_token": tok})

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
    if raw.get("reels_skip_rate") is not None:  # % of views that left in the first 3 seconds
        out["skip_pct"] = round(float(raw["reels_skip_rate"]), 1)
    return {k: v for k, v in out.items() if v is not None}
