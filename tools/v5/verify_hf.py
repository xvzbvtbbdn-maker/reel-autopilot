"""Checks a finished HyperFrames reel (23/12/2026): length, loudness, one frame per beat, the HyperFrames check report,
the recogniser on the final mix, and whether every whoosh peaks on a picture cut (`hyperframes measure events`).

python3 verify_hf.py <spec.py> <video.mp4>
"""
import glob
import importlib.util
import json
import os
import subprocess
import sys

sys.path.insert(0, "/home/claude/v5")
from render5 import SFX_PEAK, cut_time  # noqa: E402

spec_path, video = sys.argv[1], sys.argv[2]
sp = importlib.util.spec_from_file_location("spec", spec_path)
m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
S = m.SPEC
work = S["work"]
tim = json.load(open(os.path.join(work, "timing.json")))
rid = S["file"]

dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                     video], text=True))
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", video, "-af", "ebur128=peak=true", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
tail = r[r.rindex("Summary:"):]
I = float(tail.split("I:")[1].split("LUFS")[0]); TP = float(tail.split("Peak:")[1].split("dBFS")[0])
print(f"{rid}: {dur:.2f} s, {I:.1f} LUFS, picco {TP:.1f} dBTP")

# one frame per beat (middle of its first piece + 0.5 s) and the first frame
from PIL import Image  # noqa: E402
ts = [0.0] + [min(b["t1"], b["pieces"][0]["t0"] + 0.6) for b in tim["beats"]] + [dur - 0.1]
ims = []
for t in ts:
    p = f"/tmp/vf_{rid}_{t:05.2f}.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", "-vf",
                    "scale=270:480", p], check=True)
    ims.append(Image.open(p).convert("RGB"))
cols = 6
rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (cols * 274, rows * 484), "white")
for k, im in enumerate(ims):
    sheet.paste(im, ((k % cols) * 274, (k // cols) * 484))
sheet.save(f"/tmp/verify_{rid}.jpg", quality=85)
print(f"fotogrammi: /tmp/verify_{rid}.jpg ({len(ims)})")

# HyperFrames check report
chk = max(glob.glob(os.path.join(work, "hf", ".hyperframes", "artifacts", "checks", "*.json")), key=os.path.getmtime)
rep = json.load(open(chk))
from collections import Counter  # noqa: E402
c = Counter()
for sec in ("lint", "runtime", "layout", "motion", "contrast", "craft", "audio"):
    for x in ((rep.get(sec) or {}).get("findings") or []):
        c[f"{x.get('severity')}:{x.get('code')}"] += 1
        if x.get("code") not in ("line_unread",):
            print("  check:", x.get("severity"), x.get("code"), "|", (x.get("message") or "")[:150])
print("check:", dict(c) or "nessun avviso")

# whooshes on the cuts
env = dict(os.environ, DO_NOT_TRACK="1", HYPERFRAMES_NO_TELEMETRY="1")
mo = subprocess.run(["npx", "hyperframes", "measure", "events", os.path.abspath(video), "--map", "-o",
                     os.path.join(work, "measure")], cwd="/home/claude/hf", env=env, capture_output=True, text=True)
try:
    ev = json.loads(mo.stdout)
    cuts = [s["start"] for s in ev["shots"][1:]]
    want = [cut_time(b, i) for i, b in enumerate(tim["beats"]) if i > 0]
    off = []
    for w in want:
        near = min(cuts, key=lambda x: abs(x - w)) if cuts else None
        off.append(None if near is None else round(near - w, 3))
    print("tagli visti:", [round(x, 2) for x in cuts])
    print("tagli voluti (picco del whoosh):", [round(x, 2) for x in want])
    print("scarto taglio-picco (s):", off)
except Exception as e:  # noqa: BLE001
    print("measure non riuscito:", e, mo.stderr[-500:])

# recogniser on the final mix
a = subprocess.run(["python3", "/home/claude/v5/asr_check.py", spec_path, video], capture_output=True, text=True)
print(a.stdout[-2500:], a.stderr[-800:] if a.returncode else "")
