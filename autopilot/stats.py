"""Collect the numbers of every published reel into stats/ (history.csv, latest.csv, README.md)."""
import csv
import os
import sys

from . import instagram, youtube
from .common import STATS, commit, config, load_items, log, now_utc, scrub

FIELDS = ["reel", "platform", "published", "views", "engaged_views", "engaged_pct", "reach", "avg_view_s", "avg_view_pct",
          "minutes_watched", "skip_pct", "likes", "comments", "shares", "saves", "subs_gained", "cover", "format", "title_scheme",
          "privacy", "url"]
LABELS = {"youtube": "YouTube", "instagram": "Instagram"}


def published_items():
    return [it for _, it in load_items() if it.get("status")]


def collect(cfg):
    items = published_items()
    yt_list = [(it["status"]["youtube"]["id"], it["status"]["youtube"]["published_at"][:10])
               for it in items if "youtube" in it["status"]]
    yt = {}
    if yt_list:
        try:
            yt = youtube.stats(yt_list)
        except Exception as e:  # noqa: BLE001 - keep Instagram numbers even if YouTube fails
            yt = None
            log(f"YouTube statistiche: {scrub(e)}")
    rows = []
    for it in items:
        duration = it.get("duration_s")
        for platform, st in it["status"].items():
            if platform == "youtube":
                if yt is None:
                    continue  # no empty rows when YouTube did not answer
                m = dict(yt.get(st["id"], {}))
            else:
                continue
            if duration and m.get("avg_view_s") is not None and "avg_view_pct" not in m:
                m["avg_view_pct"] = round(100 * m["avg_view_s"] / duration, 1)
            v = it.get("variant") or {}
            row = {"reel": it["id"], "platform": platform,
                   "published": st.get("published_at", "")[:16].replace("T", " "), "url": st.get("url", ""),
                   "cover": v.get("cover", ""), "format": v.get("format", ""), "title_scheme": v.get("title_scheme", "")}
            row.update({k: v for k, v in m.items() if k in FIELDS})
            rows.append(row)
    rows += instagram_rows(cfg)
    rows.sort(key=lambda r: (r["published"], r["platform"]), reverse=True)
    return rows


def instagram_rows(cfg):
    """Every reel on the Instagram profile, whoever published it. The queue file is found by the id or by the first line of
    the caption, and gives the name and the length."""
    if not os.environ.get("IG_TOKEN", "").strip():
        return []
    try:
        reels = [m for m in instagram.recent(cfg, pages=8) if m.get("media_product_type") == "REELS"]
    except Exception as e:  # noqa: BLE001 - keep YouTube numbers even if Instagram fails
        log(f"Instagram statistiche: {scrub(e)}")
        return []
    by_id, by_line = {}, {}
    for _, it in load_items():
        by_id[((it.get("status") or {}).get("instagram") or {}).get("id")] = it
        by_line[instagram.first_line((it.get("instagram") or {}).get("caption"))] = it
    rows = []
    for m in reels:
        line = instagram.first_line(m.get("caption"))
        it = by_id.get(m["id"]) or (by_line.get(line) if line else None) or {}
        try:
            n = instagram.insights(cfg, m["id"])
        except Exception as e:  # noqa: BLE001
            log(f"Instagram {m['id']}: {scrub(e)}")
            continue
        if it.get("duration_s") and n.get("avg_view_s") is not None:
            n["avg_view_pct"] = round(100 * n["avg_view_s"] / it["duration_s"], 1)
        v = it.get("variant") or {}
        name = it.get("id") or (m.get("caption") or m["id"]).splitlines()[0].split(" (")[0][:60]
        row = {"reel": name, "platform": "instagram", "published": m["timestamp"][:16].replace("T", " "),
               "url": m.get("permalink", ""), "cover": v.get("cover", ""), "format": v.get("format", ""),
               "title_scheme": v.get("title_scheme", "")}
        row.update({k: x for k, x in n.items() if k in FIELDS})
        rows.append(row)
    return rows


def _fmt(v, suffix=""):
    if v is None or v == "":
        return "–"
    if isinstance(v, float):
        return f"{v:.1f}{suffix}"
    if isinstance(v, int) and v >= 1000:
        return f"{v:,}".replace(",", ".") + suffix
    return f"{v}{suffix}"


def write(rows, stamp):
    STATS.mkdir(exist_ok=True)
    hist = STATS / "history.csv"
    if hist.exists():  # new columns: rewrite the old file once with the new header, values kept
        with hist.open(newline="", encoding="utf-8") as f:
            rd = csv.DictReader(f)
            old_fields, old_rows = rd.fieldnames, list(rd)
        if old_fields != ["at"] + FIELDS:
            with hist.open("w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=["at"] + FIELDS)
                w.writeheader()
                for r in old_rows:
                    w.writerow({k: r.get(k, "") for k in ["at"] + FIELDS})
    new = not hist.exists()
    with hist.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["at"] + FIELDS)
        if new:
            w.writeheader()
        for r in rows:
            w.writerow({"at": stamp, **r})
    with (STATS / "latest.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    lines = [
        "# Numeri dei reel", "",
        f"Aggiornato: {stamp} (UTC). Si aggiorna da solo due volte al giorno.", "",
        "«Coinvolte» = chi ha guardato oltre i primi secondi, senza ripetizioni: sono quelle che YouTube conta per "
        "il Programma partner. «% via in 3 s» = chi ha saltato il reel nei primi 3 secondi (lo dice solo Instagram). «Prova» = prima immagine (A titolo, B prima frase), formato e schema del titolo.", "",
        "| Reel | Dove | Pubblicato | Visualizz. | Coinvolte | % coinvolte | Visione media | % visto | % via in 3 s | Like "
        "| Commenti | Condiv. | Salvati | Prova |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for r in rows:
        name = f"[{r['reel']}]({r['url']})" if r.get("url") else r["reel"]
        lines.append(" | ".join([
            f"| {name}", LABELS.get(r["platform"], r["platform"]), r["published"], _fmt(r.get("views")),
            _fmt(r.get("engaged_views")), _fmt(r.get("engaged_pct"), "%"),
            _fmt(r.get("avg_view_s"), " s"), _fmt(r.get("avg_view_pct"), "%"), _fmt(r.get("skip_pct"), "%"),
            _fmt(r.get("likes")),
            _fmt(r.get("comments")), _fmt(r.get("shares")), _fmt(r.get("saves")),
            " ".join(x for x in (r.get("cover"), r.get("format"), r.get("title_scheme")) if x) or "–"]) + " |")
    if not rows:
        lines.append("| ancora nessun reel pubblicato | | | | | | | | | | | | | |")
    hidden = [r for r in rows if r.get("privacy") and r["privacy"] != "public"]
    if hidden:
        lines += ["", "**Attenzione, video non pubblici:** " + ", ".join(f"{r['reel']} ({r['privacy']})" for r in hidden)]
    (STATS / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return [hist, STATS / "latest.csv", STATS / "README.md"]


def main():
    cfg = config()
    if not published_items():
        log("Ancora nessun reel pubblicato: niente da aggiornare.")
        return 0
    stamp = now_utc().strftime("%Y-%m-%d %H:%M")
    rows = collect(cfg)
    if not rows:
        log("Nessun numero scaricato: lancia «Controllo collegamenti» per vedere quale collegamento non va.")
        return 1
    paths = write(rows, stamp)
    commit(f"numeri dei reel {stamp}", paths)
    log(f"Salvati i numeri di {len(rows)} pubblicazioni.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
