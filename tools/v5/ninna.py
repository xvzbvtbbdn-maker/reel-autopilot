"""La ninna nanna di Elena (puntate 11 e 12): melodia originale nostra in fa maggiore, 3/4, suonata da un carillon.
Nella 11 si ferma sul mi, la sensibile, quando le portano via il bambino: resta sospesa. Nella 12 risolve sul fa.
python3 ninna.py OUT.wav --bpm 84 [--stop SECONDI] [--sospesa]"""
import argparse

import numpy as np
import soundfile as sf
from scipy.signal import fftconvolve

SR = 48000
N = {"D3": 146.83, "E3": 164.81, "F3": 174.61, "G3": 196.0, "A3": 220.0, "Bb3": 233.08, "C4": 261.63, "D4": 293.66, "E4": 329.63,
     "F4": 349.23, "G4": 392.0, "A4": 440.0, "Bb4": 466.16, "C5": 523.25, "D5": 587.33}
# (note, beats): eight bars, a rocking third that climbs once and comes home
MEL = [("A4", 2), ("C5", 1), ("Bb4", 2), ("G4", 1), ("A4", 2), ("F4", 1), ("G4", 3),
       ("A4", 2), ("C5", 1), ("D5", 2), ("Bb4", 1), ("A4", 1), ("G4", 1), ("E4", 1), ("F4", 3)]
# one bar each: F, Gm, F/Dm, C7, F, Bb, C7, F
BASS = [("F3", "C4"), ("G3", "D4"), ("D3", "A3"), ("E3", "C4"), ("F3", "C4"), ("Bb3", "D4"), ("C4", "Bb3"), ("F3", "C4")]


def tine(f, dur=2.6, vel=1.0, rnd=None):
    """a steel tine clamped at one end (partials 1 : 6.27 : 17.55), plucked by a pin; the octave up, as in a small comb"""
    f = f * 2
    t = np.arange(int(dur * SR)) / SR
    x = np.exp(-t * 2.3) * np.sin(2 * np.pi * f * t)
    x += 0.32 * np.exp(-t * 3.4) * np.sin(2 * np.pi * f * 2.003 * t + 0.4)          # the wood of the box answers an octave up
    if f * 6.27 < 16000:
        x += 0.10 * np.exp(-t * 14) * np.sin(2 * np.pi * f * 6.27 * t)
    if f * 17.55 < 18000:
        x += 0.03 * np.exp(-t * 40) * np.sin(2 * np.pi * f * 17.55 * t)
    x *= np.clip(t / 0.0015, 0, 1)
    n = int(0.012 * SR)
    x[:n] += (rnd or np.random.default_rng(1)).normal(0, 1, n) * np.exp(-np.arange(n) / SR * 420) * 0.05          # the pin
    return (x * vel).astype(np.float32)


def ninna(bpm=84, sospesa=False, stop=None, seed=3):
    rnd = np.random.default_rng(seed)
    b = 60.0 / bpm
    beats = sum(d for _, d in MEL)
    n = int((beats * b + 3.0) * SR)
    out = np.zeros(n, np.float32)

    def put(f, t, v):
        s = int(max(0, t + rnd.normal(0, 0.006)) * SR)                               # a spring motor is never a metronome
        x = tine(f, vel=v * (1 + rnd.normal(0, 0.05)), rnd=rnd)[:n - s]
        out[s:s + len(x)] += x
    t = 0.0
    last = len(MEL) - 1
    for i, (nm, d) in enumerate(MEL):
        if sospesa and i == last:
            break
        slow = 1.0 + 0.10 * max(0.0, (t / b - 18) / 6)                               # the spring runs down in the last bars
        put(N[nm], t, 1.0 if d > 1 else 0.86)
        t += d * b * slow
    t_end = t
    t = 0.0
    for i, (lo, hi) in enumerate(BASS):
        if sospesa and i == 7:
            break
        slow = 1.0 + 0.10 * max(0.0, (t / b - 18) / 6)
        put(N[lo], t, 0.34)
        put(N[hi], t + b * slow, 0.24)
        put(N[hi], t + 2 * b * slow, 0.20)
        t += 3 * b * slow
    ir_t = np.arange(int(0.9 * SR)) / SR
    ir = rnd.normal(0, 1, len(ir_t)) * np.exp(-ir_t * 7.5) * 0.05
    ir[0] = 1.0
    out = fftconvolve(out, ir.astype(np.float32))[:n].astype(np.float32)
    if stop is not None:                                                             # a hand closes the lid
        s = int(stop * SR); k = int(0.05 * SR)
        out[s:s + k] *= np.linspace(1, 0, len(out[s:s + k])); out[s + k:] = 0
        out = out[:s + k]
    return out / np.max(np.abs(out)) * 0.8, t_end


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("out"); p.add_argument("--bpm", type=float, default=84); p.add_argument("--stop", type=float)
    p.add_argument("--sospesa", action="store_true")
    a = p.parse_args()
    x, t_end = ninna(a.bpm, a.sospesa, a.stop)
    sf.write(a.out, x, SR)
    print(f"{a.out}: {len(x) / SR:.2f} s, ultima nota finisce a {t_end:.2f} s")
