"""Suoni delle puntate 4-9 (earshot, registrazioni di pubblico dominio ricalcolate): python3 serie49.py [nome ...]"""
import json
import subprocess
import sys

import numpy as np
import soundfile as sf

D, O = "/home/claude/contenuti/castello_if/suoni/", "/home/claude/v5/sfx_medieval/out/"
L = lambda s, **k: dict(sound=s, **k)
N = lambda **k: dict(source="noise", **k)
R = {
    # 5
    "paglia": ("a body laid down on straw", "room", [L("step/leaves", pitch=-3, at=0.0, gain=-2), L("cloth/rustle", pitch=-3, at=0.05, gain=-4), L("thump/soft", pitch=-3, at=0.22, gain=0), L("step/leaves", seed=1, pitch=-2, at=0.42, gain=-7)]),
    "pergamena": ("an old parchment unrolled", "room", [L("paper/page", pitch=-3, at=0.0), L("paper/crumple", pitch=-2, at=0.25, cut=[0, 0.55], gain=-9, fade_out=0.2)]),
    # 6
    "tela": ("coarse sackcloth moving close to the ear", "booth", [L("cloth/rustle", pitch=-4, at=0.0), L("cloth/rustle", seed=1, pitch=-5, at=0.55, gain=-3), L("cloth/rustle", seed=2, pitch=-4, at=1.15, gain=-6)]),
    "scale": ("two guards going down stone stairs with a weight", "hall", [L("step/concrete", seed=k, pitch=-5 - 0.3 * (k % 3), at=0.52 * k, lowpass=2600 - 180 * k, gain=-1.0 * (k % 2) - 0.8 * k) for k in range(6)]),
    "bufera": ("wind and sea at night on a rock", "dry", [L("wind/mountain", dur=9, gain=-2), L("waves/rocks", dur=9, lowpass=2600, gain=-3)]),
    "palla": ("an iron ball and its chain dropped on rock", "hall", [L("chain/rattle", pitch=-5, at=0.0, gain=-3), L("metal/drop", pitch=-9, at=0.62, gain=0), L("step/stone", pitch=-10, at=0.62, gain=-2)]),
    "caduta": ("falling through the wind", "dry", [L("wind/mountain", dur=2.4, pitch=4, swell=2.0, gain=0), L("cloth/flag", pitch=-2, at=0.5, gain=-8), L("cloth/flag", seed=1, pitch=-1, at=1.3, gain=-6)]),
    "tuffo": ("a heavy body falling into deep water, then under it", "dry", [L("splash/big", pitch=-4, at=0.0), L("underwater/deep", dur=3.2, at=0.45, gain=-7, fade_in=0.4, fade_out=1.2), L("bubble/rise", at=0.9, pitch=-4, gain=-9), L("bubble/rise", seed=1, at=1.6, pitch=-2, gain=-10)]),
    # 7
    "sottacqua": ("under water, bubbles going up", "dry", [L("underwater/deep", dur=6.0, gain=-2, fade_out=1.0), L("bubble/rise", at=0.4, pitch=-3, gain=-6), L("bubble/rise", seed=1, at=1.7, pitch=-5, gain=-7), L("bubble/rise", seed=2, at=3.1, pitch=-2, gain=-8)]),
    "strappo": ("a knife tearing sackcloth", "booth", [L("cloth/tear", pitch=-4, at=0.0), L("cloth/tear", seed=1, pitch=-2, at=0.75, gain=-3)]),
    "riemerge": ("a man breaking the surface and breathing in", "dry", [L("splash/small", pitch=-3, at=0.0), L("splash/plunge", pitch=-4, at=0.08, gain=-3), L("gasp/breath", pitch=-4, at=0.30, gain=-2), L("waves/rocks", dur=3.0, at=0.2, gain=-12, fade_in=0.4, fade_out=1.2)]),
    "barca": ("a small wooden boat on a calm sea", "dry", [L("waves/sand", dur=6.0, gain=-4, fade_out=1.2), L("door/creak", pitch=-7, at=0.6, cut=[0.2, 1.4], gain=-10, fade_out=0.4), L("door/creak", seed=1, pitch=-8, at=3.0, cut=[0.2, 1.3], gain=-11, fade_out=0.4)]),
    "masso": ("a boulder levered aside", "hall", [N(color="brown", dur=1.7, lowpass=420, gain=-4, fade_in=0.15, decay=1.4, spin=dict(rate=13, depth=0.6)), L("break/rock", pitch=-12, at=0.0, lowpass=1700, gain=-1), L("break/rock", seed=1, pitch=-14, at=1.05, lowpass=1400, gain=0), L("step/gravel", at=1.5, gain=-10)]),
    "legno": ("a pick hitting a buried wooden chest", "room", [L("step/gravel", at=0.0, pitch=-3, gain=-5), L("door/knock", pitch=-9, at=0.42, gain=0), L("step/wood", pitch=-7, at=0.42, gain=-4)]),
    "forziere": ("a rusty lock broken and a heavy lid lifted", "hall", [L("metal/drop", pitch=-3, at=0.0, cut=[0, 0.5], gain=-2, fade_out=0.2), L("lock/latch", pitch=-7, at=0.10, gain=-3), L("door/creak", pitch=-5, at=0.62, cut=[0.1, 1.5], gain=-3, fade_out=0.3)]),
    "oro": ("two hands full of old coins", "hall", [L("coins/handful", pitch=-2, at=0.0), L("coins/floor", pitch=-2, at=0.55, gain=-4), L("coin/drop", pitch=-1, at=1.0, gain=-10)]),
    # 8
    "salone": ("voices in a ballroom", "hall", [L("cafe/busy", dur=9.0, lowpass=1500, gain=0, fade_in=0.4, fade_out=2.0)]),
    "ventaglio": ("a folding fan falling on marble", "hall", [L("cloth/flag", pitch=5, at=0.0, cut=[0, 0.35], gain=-12, fade_out=0.2), L("paper/card", pitch=-2, at=0.34, gain=0), L("tock/wood", pitch=2, at=0.36, gain=-2), L("tock/wood", seed=1, pitch=4, at=0.52, gain=-8)]),
    # 9
    "sigillo": ("a seal pressed on wax", "room", [L("stamp/press", pitch=-6, at=0.0), L("thump/soft", pitch=-2, at=0.03, gain=-3)]),
    "cassaforte": ("the heavy door of an old safe", "hall", [L("gate/metal", pitch=-7, at=0.0, cut=[0, 1.6], gain=0, fade_out=0.6), L("lock/latch", pitch=-9, at=0.05, gain=-4)]),
    "tribunale": ("a gavel in a crowded courtroom", "hall", [L("cafe/busy", dur=4.0, lowpass=1700, gain=-9, fade_in=0.2, fade_out=1.5), L("gavel/strike", pitch=-3, at=0.15), L("gavel/strike", seed=1, pitch=-3, at=0.62, gain=-1), L("gavel/strike", seed=2, pitch=-3, at=1.10)]),
    "vela": ("a sail filling with wind", "dry", [L("cloth/flag", pitch=-8, at=0.0), L("cloth/flag", seed=1, pitch=-7, at=0.9, gain=-4), L("waves/sand", dur=5.0, gain=-9, fade_in=0.3, fade_out=1.5), L("door/creak", pitch=-8, at=1.4, cut=[0.2, 1.2], gain=-13, fade_out=0.4)]),
}
for n in sys.argv[1:] or R:
    says, space, layers = R[n]
    json.dump(dict(name=n, says=says, space=space, layers=layers), open(D + n + ".json", "w"), ensure_ascii=False)
    r = subprocess.run(["earshot", "make", "--recipe", D + n + ".json", "-o", D + n + ".wav"], capture_output=True, text=True)
    if r.returncode:
        print(n, "ERRORE", (r.stderr or r.stdout)[:200]); continue
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", D + n + ".wav", "-ar", "48000", "-ac", "1", "/tmp/s49.wav"], check=True)
    x, sr = sf.read("/tmp/s49.wav"); x = x / abs(x).max() * 0.85; sf.write(O + n + ".wav", x, 48000)
    X = np.abs(np.fft.rfft(x)) ** 2; f = np.fft.rfftfreq(len(x), 1 / sr)
    print(r.stdout.split("\n")[0].split("(", 1)[1][:60], "| sopra 500 Hz %.0f%%" % (100 * X[f > 500].sum() / X.sum()), n)
