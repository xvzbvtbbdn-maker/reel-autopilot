"""Sound effects with an open licence from Openverse (CC0 and public domain only), for the reels' mix.
Reads QUERIES (JSON list of {"name", "q", "max_s"}) from the environment; writes sfx/<name>/<id>.wav (48 kHz mono,
silence trimmed, peak -1 dBFS) and sfx/credits.json. Used by .github/workflows/sfx.yml."""
import json
import os
import subprocess
import time
import urllib.parse
import urllib.request

API = "https://api.openverse.org/v1/audio/"
UA = "reel-autopilot/1.0 (+https://github.com/xvzbvtbbdn-maker/reel-autopilot)"
OUT = "sfx"


def get(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json, audio/*, */*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def main():
    queries = json.loads(os.environ["QUERIES"])
    os.makedirs(OUT, exist_ok=True)
    cred_path = os.path.join(OUT, "credits.json")
    credits = json.load(open(cred_path)) if os.path.exists(cred_path) else {}
    for qd in queries:
        name, q, max_s = qd["name"], qd["q"], float(qd.get("max_s", 2.0))
        params = dict(q=q, license="cc0,pdm", page_size=20)
        if qd.get("category"):
            params["category"] = qd["category"]
        url = API + "?" + urllib.parse.urlencode(params)
        try:
            data = json.loads(get(url))
        except Exception as e:  # noqa: BLE001
            print(f"[{name}] ricerca fallita: {e}")
            continue
        res = data.get("results", [])
        print(f"[{name}] {q!r}: {data.get('result_count')} risultati, {len(res)} in pagina")
        if not res:
            print("   risposta:", json.dumps(data)[:600])
        kept = 0
        os.makedirs(os.path.join(OUT, name), exist_ok=True)
        for r in res:
            if kept >= int(qd.get("n", 6)):
                break
            dur = (r.get("duration") or 0) / 1000.0
            if r.get("license") not in ("cc0", "pdm") or not r.get("url"):
                continue
            if dur and dur > max(4.0, max_s * 4):
                continue
            src = os.path.join(OUT, name, f"{r['id']}.src")
            dst = os.path.join(OUT, name, f"{r['id']}.wav")
            try:
                open(src, "wb").write(get(r["url"], timeout=40))
            except Exception as e:  # noqa: BLE001
                print(f"   - {r['id']} download fallito: {e}")
                continue
            af = ("silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.01,"
                  "areverse,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.05,areverse,"
                  f"atrim=0:{max_s},afade=t=out:st={max(0.0, max_s - 0.05)}:d=0.05")
            p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", af, "-ac", "1", "-ar", "48000", dst])
            os.remove(src)
            if p.returncode != 0 or not os.path.exists(dst) or os.path.getsize(dst) < 4000:
                if os.path.exists(dst):
                    os.remove(dst)
                continue
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", dst, "-af", "loudnorm=I=-20:TP=-1:LRA=11",
                            "-ar", "48000", dst + ".n.wav"])
            if os.path.exists(dst + ".n.wav"):
                os.replace(dst + ".n.wav", dst)
            credits[f"{name}/{r['id']}.wav"] = {
                "title": r.get("title"), "creator": r.get("creator"), "license": r.get("license"),
                "license_version": r.get("license_version"), "license_url": r.get("license_url"),
                "source": r.get("source"), "provider": r.get("provider"),
                "landing": r.get("foreign_landing_url"), "url": r.get("url"), "duration_s": dur, "query": q}
            kept += 1
            print(f"   + {r['id']} {r.get('title')!r} {dur:.2f}s {r.get('license')} ({r.get('source')})")
        time.sleep(int(os.environ.get("PAUSE_S", "20")))
    json.dump(credits, open(cred_path, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
