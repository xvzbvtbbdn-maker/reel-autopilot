"""fake voice + timing for layout tests before the real takes arrive"""
import importlib.util, json, os, sys
import numpy as np, soundfile as sf
sys.path.insert(0, "/home/claude/v5")
from voice5 import pieces_of, norm_words
sp = importlib.util.spec_from_file_location("spec", sys.argv[1]); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
S = m.SPEC; os.makedirs(S["work"], exist_ok=True)
caps = S.get("caps", {})
t, beats = 0.04, []
for key, line in S["lines"].items():
    pcs = pieces_of(line); cp = pieces_of(caps[key]) if key in caps else pcs
    pieces = []
    for i, (p, punch) in enumerate(pcs):
        d = 0.33 * len(norm_words(p)) + 0.1
        pieces.append(dict(text=p, cap=cp[i][0], punch=punch, t0=round(t, 3), t1=round(t + d, 3))); t += d
    beats.append(dict(key=key, t0=pieces[0]["t0"], t1=round(t, 3), pieces=pieces, words=[])); t += 0.16
sr = 48000
v = (np.random.randn(int(t * sr)) * 0.05).astype(np.float32)
sf.write(os.path.join(S["work"], "voice.wav"), v, sr)
json.dump(dict(duration=round(t, 3), beats=beats), open(os.path.join(S["work"], "timing.json"), "w"), ensure_ascii=False, indent=1)
for b in beats: print(b["key"], b["t0"], b["t1"], [round(p["t0"] - b["t0"], 2) for p in b["pieces"]])
print("total", round(t, 2))
