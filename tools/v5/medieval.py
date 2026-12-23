"""Medieval theme (23/12/2026, «Il veleno del re»): original music bed and picture grading.

Emmanuele: «grafiche in stile medioevale ... cambiare in base all'argomento anche l'impostazione del video».
Music: plucked strings (Karplus-Strong, like a lute) over a soft bowed drone and a frame drum, in D minor, slow and
mysterious; made here from scratch, so it is ours. Sound effects come from earshot (sfx_medieval/out).
"""
import functools
import os

import numpy as np
from scipy import signal

SR = 48000
SFX_DIR = "/home/claude/v5/sfx_medieval/out"
NOTE = {"C": -9, "C#": -8, "D": -7, "Eb": -6, "E": -5, "F": -4, "F#": -3, "G": -2, "Ab": -1, "A": 0, "Bb": 1, "B": 2}


def hz(name):
    """'D3' -> frequency"""
    n, o = name[:-1], int(name[-1])
    return 440.0 * 2 ** ((NOTE[n] + 12 * (o - 4)) / 12)


def pluck(f, dur=2.4, bright=0.55, damp=0.996, seed=0):
    """Karplus-Strong plucked string as one IIR filter (feedback comb with a two-point average)."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    N = max(2, int(round(SR / f)))
    burst = rng.uniform(-1, 1, N).astype(np.float64)
    burst = signal.lfilter([1 - bright], [1, -bright], burst)       # softer attack = darker string
    x = np.zeros(n)
    x[:N] = burst
    a = np.zeros(N + 2)
    a[0] = 1.0
    a[N] = -damp / 2
    a[N + 1] = -damp / 2
    y = signal.lfilter([1.0], a, x)
    env = np.minimum(1.0, np.linspace(0, dur, n) / 0.004)
    return (y * env).astype(np.float32)


def drone(dur, notes=("D2", "A2"), amp=0.5):
    """soft bowed drone: band-limited saws, low-passed, slow swell and a little vibrato"""
    t = np.arange(int(dur * SR)) / SR
    out = np.zeros_like(t)
    for i, nm in enumerate(notes):
        f = hz(nm)
        ph = 2 * np.pi * np.cumsum(f * (1 + 0.003 * np.sin(2 * np.pi * (4.7 + i) * t))) / SR
        saw = np.zeros_like(t)
        for k in range(1, 14):
            saw += np.sin(k * ph) / k
        out += saw * (0.6 if i else 1.0)
    b, a = signal.butter(2, 650 / (SR / 2))
    out = signal.lfilter(b, a, out)
    swell = 0.75 + 0.25 * np.sin(2 * np.pi * t / 9.0 - 1.2)
    return (out / (np.abs(out).max() + 1e-9) * amp * swell).astype(np.float32)


@functools.lru_cache(maxsize=32)
def sample(name):
    import soundfile as sf
    x, sr = sf.read(os.path.join(SFX_DIR, name + ".wav"), dtype="float32")
    if x.ndim > 1:
        x = x.mean(1)
    if sr != SR:
        import librosa
        x = librosa.resample(x, orig_sr=sr, target_sr=SR)
    return x.astype(np.float32)


def music(dur, bpm=72, seed=3):
    """D minor, chords Dm | C | Bb | C (Aeolian), lute arpeggios in eighths with rests, frame drum on 1 and 3"""
    rng = np.random.default_rng(seed)
    n = int(dur * SR) + SR
    out = np.zeros(n, np.float32)
    beat = 60.0 / bpm
    bar = 4 * beat
    chords = [("D3", "F3", "A3", "D4"), ("C3", "E3", "G3", "C4"), ("Bb2", "D3", "F3", "Bb3"), ("C3", "E3", "G3", "C4")]
    pattern = [0, 2, 1, 3, 2, 1, None, 2]                  # chord tone per eighth (None = rest)
    t, k = 0.0, 0
    while t < dur:
        ch = chords[k % 4]
        for e, idx in enumerate(pattern):
            if idx is None or (k % 8 == 7 and e > 3):      # every 8th bar breathes
                continue
            s = int((t + e * beat / 2 + rng.normal(0, 0.006)) * SR)
            if s >= n:
                break
            p = pluck(hz(ch[idx]), 2.2, bright=0.5 + 0.1 * rng.random(), seed=int(rng.integers(1 << 30)))
            g = (0.55 if e % 2 == 0 else 0.4) * (1.1 if e == 0 else 1.0)
            out[s:s + len(p)] += p[:n - s] * g
        if k % 2 == 1:                                     # a high answer every other bar
            mel = ("A4", "G4", "F4", "E4") if k % 4 == 1 else ("F4", "E4", "D4", "C#4")
            for j, nm in enumerate(mel[:3]):
                s = int((t + (5 + j) * beat / 2) * SR)
                if s < n:
                    p = pluck(hz(nm), 1.6, bright=0.6, seed=int(rng.integers(1 << 30)))
                    out[s:s + len(p)] += p[:n - s] * 0.32
        for b_ in (0, 2):                                  # frame drum
            s = int((t + b_ * beat) * SR)
            d = sample("frame_drum")
            if s < n:
                out[s:s + len(d)] += d[:n - s] * (0.9 if b_ == 0 else 0.6)
        t += bar
        k += 1
    out = out[:int(dur * SR)]
    out += drone(dur, amp=0.22)[:len(out)]
    fire = sample("fire")                                  # a quiet fire in the hearth under everything
    reps = int(np.ceil(len(out) / len(fire)))
    out += np.tile(fire, reps)[:len(out)] * 0.35
    b, a = signal.butter(1, 7000 / (SR / 2))
    out = signal.lfilter(b, a, out).astype(np.float32)
    return out / (np.abs(out).max() + 1e-9) * 0.9


def grade(fr, t, flicker=0.03, seed=7):
    """warm candle grade, flicker and fine grain on a uint8 RGB frame (in place)"""
    import cv2
    lut = _lut()
    cv2.LUT(fr, lut, dst=fr)
    k = 1.0 + flicker * (np.sin(2 * np.pi * 7.3 * t) * 0.5 + np.sin(2 * np.pi * 11.1 * t + 1.3) * 0.3
                         + np.sin(2 * np.pi * 2.3 * t) * 0.2)
    cv2.convertScaleAbs(fr, dst=fr, alpha=k, beta=0)
    g = _grain(int(t * 24) % 8)
    cv2.add(fr, g, dst=fr)
    return fr


@functools.lru_cache(maxsize=1)
def _lut():
    x = np.arange(256, dtype=np.float32) / 255
    r = np.clip(x * 1.04 + 0.015, 0, 1)
    g = np.clip(x * 0.99 + 0.005, 0, 1)
    b = np.clip(x * 0.90, 0, 1)
    s = lambda c: (c * c * (3 - 2 * c)) * 0.25 + c * 0.75     # a little contrast
    lut = np.stack([s(r), s(g), s(b)], 1)
    return (lut * 255).astype(np.uint8).reshape(256, 1, 3)


@functools.lru_cache(maxsize=8)
def _grain(i, W=1080, H=1920):
    rng = np.random.default_rng(100 + i)
    q = rng.integers(0, 9, (H // 2, W // 2), dtype=np.uint8)
    import cv2
    q = cv2.resize(q, (W, H), interpolation=cv2.INTER_NEAREST)
    return cv2.merge([q, q, q])


if __name__ == "__main__":
    import soundfile as sf
    m = music(30.0)
    sf.write("/tmp/medieval_music.wav", m, SR)
    print("ok", len(m) / SR)
