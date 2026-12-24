"""Original suspense score for the modern story series (25/12/2026): a dark D-minor pad, sparse low piano notes in a
long reverb, and a heartbeat that comes in at a chosen moment and grows; everything stops dead on the last word.
music(dur, sr, hb_start=None, stop_at=None) -> mono float32, peak 0.9."""
import numpy as np
from scipy.signal import fftconvolve

NOTE = {"A1": 55.0, "D2": 73.42, "F2": 87.31, "A2": 110.0, "C3": 130.81, "D3": 146.83, "E3": 164.81, "F3": 174.61,
        "G3": 196.0, "A3": 220.0, "Bb3": 233.08, "C4": 261.63, "D4": 293.66}


def onepole(x, fc, sr):
    a = np.exp(-2 * np.pi * fc / sr)
    y = np.empty_like(x)
    acc = 0.0
    # vectorised enough for 40 s: process in blocks with scipy lfilter
    from scipy.signal import lfilter
    return lfilter([1 - a], [1, -a], x).astype(np.float32)


def pad(dur, sr):
    t = np.arange(int(dur * sr)) / sr
    out = np.zeros_like(t)
    for f, g in ((NOTE["D2"], 1.0), (NOTE["A2"], 0.7), (NOTE["F3"], 0.45), (NOTE["D3"], 0.5)):
        for det in (-0.12, 0.13):
            ff = f * (1 + det / 100)
            ph = 2 * np.pi * ff * t
            saw = sum(np.sin(k * ph) / k for k in range(1, 9))
            out += g * saw
    lfo = 0.75 + 0.25 * np.sin(2 * np.pi * 0.07 * t)
    out = onepole(out * lfo, 420, sr)
    fade = np.clip(t / 2.0, 0, 1)
    return (out * fade).astype(np.float32)


def piano_note(f, sr, dur=4.0, vel=1.0):
    t = np.arange(int(dur * sr)) / sr
    B = 0.0004
    x = np.zeros_like(t)
    for k in range(1, 8):
        fk = k * f * np.sqrt(1 + B * k * k)
        x += (1 / k ** 1.35) * np.exp(-t * (0.9 + 0.55 * k)) * np.sin(2 * np.pi * fk * t)
    att = np.clip(t / 0.006, 0, 1)
    ham = np.random.default_rng(int(f)).normal(0, 1, len(t)) * np.exp(-t * 60) * 0.06
    return ((x * att + ham) * vel).astype(np.float32)


def heartbeat(sr):
    def thump(f, ms, g):                     # fundamental plus 2nd/3rd harmonics, so phone speakers hear it too
        t = np.arange(int(ms / 1000 * sr)) / sr
        ph = 2 * np.pi * f * t * (1 - 0.35 * t / t[-1])
        x = np.sin(ph) + 0.55 * np.sin(2 * ph) * np.exp(-t * 18) + 0.25 * np.sin(3 * ph) * np.exp(-t * 30)
        return g * x / 1.4 * np.exp(-t * 26)
    lub, dub = thump(62, 170, 1.0), thump(54, 140, 0.75)
    beat = np.zeros(int(0.85 * sr))
    beat[:len(lub)] += lub
    s = int(0.20 * sr)
    beat[s:s + len(dub)] += dub
    return beat.astype(np.float32)


def music(dur, sr, hb_start=None, stop_at=None, seed=7):
    n = int(dur * sr)
    rng = np.random.default_rng(seed)
    out = 0.32 * pad(dur, sr)[:n]
    if hb_start is not None and hb_start < dur:          # the pad thins out when the heartbeat comes in
        t_ = np.arange(n) / sr
        out = out * (1 - 0.65 * np.clip((t_ - hb_start) / 1.5, 0, 1)).astype(np.float32)
    seq = ["D3", "F3", "A2", "E3", "D3", "C3", "A2", "F3", "Bb3", "A3", "D3", "A2"]
    t, i = 0.35, 0
    pn = np.zeros(n, np.float32)
    while t < dur:
        note = piano_note(NOTE[seq[i % len(seq)]], sr, vel=0.9 + 0.2 * rng.random())
        s = int(t * sr)
        e = min(n, s + len(note))
        pn[s:e] += note[:e - s]
        if i % 3 == 2:                                  # a lower octave answer now and then
            low = piano_note(NOTE[seq[i % len(seq)]] / 2, sr, vel=0.6)
            e2 = min(n, s + len(low))
            pn[s:e2] += low[:e2 - s]
        t += 2.2 + 0.5 * rng.random()
        i += 1
    ir_t = np.arange(int(2.6 * sr)) / sr
    ir = rng.normal(0, 1, len(ir_t)) * np.exp(-ir_t * 2.4)
    ir[0] = 6.0
    wet = fftconvolve(pn, ir.astype(np.float32))[:n]
    wet = wet / (np.max(np.abs(wet)) + 1e-9)
    out += 0.55 * wet
    from scipy.signal import butter, sosfilt
    out = sosfilt(butter(2, 85, btype="high", fs=sr, output="sos"), out).astype(np.float32)   # room for the heartbeat
    out = out * (0.5 / (np.percentile(np.abs(out), 99.5) + 1e-9))     # level set by the bed, not by the beats
    if hb_start is not None and hb_start < dur:
        hb = heartbeat(sr)
        k = int(hb_start * sr)
        end = int((stop_at if stop_at else dur) * sr)
        while k < min(n, end):
            g = 0.35 + 0.65 * (k - hb_start * sr) / max(1, end - hb_start * sr)
            e = min(n, k + len(hb))
            out[k:e] += 1.10 * g * hb[:e - k]
            k += int(0.85 * sr * (1 - 0.15 * (k - hb_start * sr) / max(1, end - hb_start * sr)))
    if stop_at is not None:
        s = int(stop_at * sr)
        f = int(0.03 * sr)
        if s < n:
            out[s:s + f] *= np.linspace(1, 0, min(f, n - s))
            out[s + f:] = 0
    out = np.tanh(out * 1.1) * 0.9                                     # gentle soft clip on the loudest beats
    return out.astype(np.float32)


def phone_buzz(sr):
    """two short vibration pulses (a phone on a desk): 170 Hz buzz with a rattle"""
    seg = []
    for dur in (0.38, 0.38):
        t = np.arange(int(dur * sr)) / sr
        x = np.sign(np.sin(2 * np.pi * 170 * t)) * 0.5 + np.sin(2 * np.pi * 340 * t) * 0.3
        x = onepole(x.astype(np.float32), 1800, sr) * np.clip(t / 0.01, 0, 1) * np.clip((dur - t) / 0.02, 0, 1)
        seg += [x, np.zeros(int(0.22 * sr), np.float32)]
    y = np.concatenate(seg)
    return (y / np.max(np.abs(y)) * 0.8).astype(np.float32)


if __name__ == "__main__":
    import soundfile as sf
    sr = 48000
    m = music(40, sr, hb_start=17, stop_at=38.5)
    sf.write("/tmp/suspense_test.wav", m, sr)
    sf.write("/home/claude/v5/sfx_medieval/out/phone_buzz.wav", phone_buzz(sr), sr)
    print("ok", len(m) / sr)
