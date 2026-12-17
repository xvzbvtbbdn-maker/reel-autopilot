"""Ricerca video virali (17/12/2026): Short di YouTube recenti con più visualizzazioni e interazioni, per scegliere
lo schema da ricreare in ogni reel (Emmanuele 17/12 02:33: «voglio che i video virali li ricerchi te, con più
visualizzazzioni e interazioni possibili»). Solo letture.

Uso: python -m autopilot.virali  (workflow «Ricerca video virali»; input QUERIES = ricerche separate da «;»,
ognuna «testo|IT|it» o «testo|US|en»; DAYS = pubblicati negli ultimi N giorni; MAXDUR = durata massima in secondi).
Scrive out/virali/virali.json e le copertine out/virali/<id>.jpg (artefatto del workflow).
Quota API: 100 unità per ricerca (massimo 8 ricerche), 1 unità ogni 50 video per i numeri.
"""
import datetime as dt
import json
import os
import re

from .common import api_json, log, request
from .youtube import API, _headers, access_token

OUT = "out/virali"


def _dur(iso):
    m = re.fullmatch(r"P(?:\d+D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return 0
    h, mi, s = (int(x or 0) for x in m.groups())
    return h * 3600 + mi * 60 + s


def main():
    token = access_token()
    queries = [q.strip() for q in os.environ.get("QUERIES", "").split(";") if q.strip()][:8]
    days = int(os.environ.get("DAYS") or 60)
    maxdur = int(os.environ.get("MAXDUR") or 90)
    after = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    found = {}
    for q in queries:
        text, region, lang = (q.split("|") + ["IT", "it"])[:3]
        r = api_json(request("GET", f"{API}/search", headers=_headers(token), params={
            "part": "snippet", "type": "video", "videoDuration": "short", "order": "viewCount", "q": text,
            "regionCode": region, "relevanceLanguage": lang, "publishedAfter": after, "maxResults": 25}),
            f"YouTube: ricerca «{text}»")
        for it in r.get("items", []):
            vid = it["id"]["videoId"]
            found.setdefault(vid, {"query": text, "region": region})
        log(f"ricerca «{text}» ({region}/{lang}): {len(r.get('items', []))} risultati")
    ids = list(found)
    rows = []
    for i in range(0, len(ids), 50):
        r = api_json(request("GET", f"{API}/videos", headers=_headers(token), params={
            "part": "snippet,statistics,contentDetails", "id": ",".join(ids[i:i + 50])}), "YouTube: numeri")
        for v in r.get("items", []):
            st, sn = v.get("statistics", {}), v.get("snippet", {})
            d = _dur(v.get("contentDetails", {}).get("duration"))
            if not d or d > maxdur:
                continue
            views = int(st.get("viewCount", 0))
            likes, comm = int(st.get("likeCount", 0)), int(st.get("commentCount", 0))
            rows.append({"id": v["id"], "url": f"https://www.youtube.com/shorts/{v['id']}", "title": sn.get("title"),
                         "channel": sn.get("channelTitle"), "published": sn.get("publishedAt", "")[:10],
                         "lang": sn.get("defaultAudioLanguage") or sn.get("defaultLanguage"), "dur": d,
                         "views": views, "likes": likes, "comments": comm,
                         "eng": round(100 * (likes + comm) / views, 2) if views else 0,
                         "comm_per_k": round(1000 * comm / views, 2) if views else 0,
                         "query": found[v["id"]]["query"], "desc": (sn.get("description") or "")[:300],
                         "thumb": (sn.get("thumbnails", {}).get("high") or sn.get("thumbnails", {}).get("default")
                                   or {}).get("url")})
    rows.sort(key=lambda x: -x["views"])
    os.makedirs(OUT, exist_ok=True)
    with open(f"{OUT}/virali.json", "w") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    log(f"VIDEO TROVATI (≤{maxdur} s, ultimi {days} giorni): {len(rows)}")
    for x in rows[:40]:
        log(f"{x['views']:>11,} viste  {x['likes']:>9,} mi piace  {x['comments']:>7,} commenti  "
            f"{x['eng']:>5}%  {x['dur']:>3}s  {x['published']}  {x['channel'][:22]:22}  {x['title'][:70]}  {x['url']}")
    for x in rows[:24]:                                   # copertine, per vedere il primo fotogramma
        if not x["thumb"]:
            continue
        try:
            img = request("GET", x["thumb"])
            with open(f"{OUT}/{x['id']}.jpg", "wb") as f:
                f.write(img.content)
        except Exception as e:  # noqa: BLE001
            log(f"copertina {x['id']}: {e}")


if __name__ == "__main__":
    main()
