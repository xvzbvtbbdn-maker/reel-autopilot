"""Synthesized sound effects and a short original chiptune loop (48 kHz mono float32)."""
import numpy as np, wave, os

SR = 48000
OUT = "/home/claude/assets/sfx"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)


def t_axis(d):
    return np.arange(int(d * SR)) / SR


def norm(x, peak=0.9):
    m = np.max(np.abs(x)) + 1e-9
    return (x / m * peak).astype(np.float32)


def fade(x, a=0.003, b=0.01):
    n1, n2 = int(a * SR), int(b * SR)
    if n1: x[:n1] *= np.linspace(0, 1, n1)
    if n2: x[-n2:] *= np.linspace(1, 0, n2)
    return x


def save(name, x):
    x = np.clip(x, -1, 1)
    with wave.open(f"{OUT}/{name}.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def svf_bandpass(x, fc, q=1.2):
    """State-variable band-pass with per-sample cutoff array fc."""
    y = np.zeros_like(x); low = band = 0.0
    for i in range(len(x)):
        f = 2 * np.sin(np.pi * min(fc[i], SR / 6) / SR)
        high = x[i] - low - band / q
        band += f * high
        low += f * band
        y[i] = band
    return y


def onepole_lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.zeros_like(x); s = 0.0
    for i in range(len(x)):
        s = (1 - a) * x[i] + a * s
        y[i] = s
    return y


def highpass(x, fc):
    return x - onepole_lp(x, fc)


def polyblep(t, dt):
    dt = np.broadcast_to(dt, t.shape)
    y = np.zeros_like(t)
    m = t < dt
    tt = t[m] / dt[m]; y[m] = tt + tt - tt * tt - 1
    m2 = t > 1 - dt
    tt = (t[m2] - 1) / dt[m2]; y[m2] = tt * tt + tt + tt + 1
    return y


def osc_square(freq, d, duty=0.5):
    n = int(d * SR)
    f = np.full(n, freq) if np.isscalar(freq) else freq
    ph = np.cumsum(f / SR) % 1.0
    dt = f / SR
    sq = np.where(ph < duty, 1.0, -1.0)
    sq += polyblep(ph, dt)
    sq -= polyblep((ph + 1 - duty) % 1.0, dt)
    return sq


def osc_saw(freq, d):
    n = int(d * SR)
    f = np.full(n, freq) if np.isscalar(freq) else freq
    ph = np.cumsum(f / SR) % 1.0
    return 2 * ph - 1 - polyblep(ph, f / SR)


def osc_tri(freq, d):
    t = t_axis(d)
    ph = (t * freq) % 1.0
    return 4 * np.abs(ph - 0.5) - 1


def sine_sweep(f, d):
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph)


# ---------------------------------------------------------------- effects
def whoosh(d=0.45, f0=350, f1=3200, peak_at=0.6):
    t = t_axis(d); n = len(t)
    x = rng.standard_normal(n)
    u = t / d
    fc = np.where(u < peak_at, f0 * (f1 / f0) ** (u / peak_at), f1 * (f0 * 1.6 / f1) ** ((u - peak_at) / (1 - peak_at)))
    y = svf_bandpass(x, fc, q=1.6)
    env = np.where(u < peak_at, (u / peak_at) ** 2, (1 - (u - peak_at) / (1 - peak_at)) ** 1.5)
    return fade(norm(y * env, 0.8))


def boom(d=1.3):
    t = t_axis(d)
    f = 46 + 130 * np.exp(-t / 0.06)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t / 0.5)
    octave = np.sin(2 * ph) * 0.45 * np.exp(-t / 0.22)   # audible on phone speakers
    click = highpass(rng.standard_normal(len(t)), 1500) * np.exp(-t / 0.006) * 0.6
    y = body + octave + click
    y = np.tanh(3.0 * y) / np.tanh(3.0)
    return fade(norm(y, 0.95), 0.0005, 0.05)


def pop(d=0.1):
    t = t_axis(d)
    f = 280 + 1000 * np.exp(-t / 0.01)
    return fade(norm(sine_sweep(f, d) * np.exp(-t / 0.028), 0.7), 0.0005, 0.01)


def bell(f0, d=1.2, amp=1.0):
    t = t_axis(d)
    parts = [(1, 1, 1.1), (2.0, .45, .7), (3.0, .22, .45), (4.2, .12, .3), (5.4, .07, .2)]
    y = sum(a * np.sin(2 * np.pi * f0 * r * t) * np.exp(-t / dec) for r, a, dec in parts)
    y *= 1 - np.exp(-t / 0.002)
    return y * amp


def ding():
    return fade(norm(bell(1568, 1.3), 0.7))


def sparkle():
    d = 1.2; y = np.zeros(int(d * SR))
    notes = [1047, 1319, 1568, 2093, 2637, 3136]
    for k, f in enumerate(notes):
        b = bell(f, 0.6, 0.8 - k * 0.08)
        s = int(k * 0.05 * SR); y[s:s + len(b)] += b[:len(y) - s]
    t = t_axis(d)
    shimmer = highpass(rng.standard_normal(len(t)), 6000) * np.exp(-t / 0.35) * 0.15
    return fade(norm(y + shimmer, 0.6))


def tick(f=2600):
    d = 0.035; t = t_axis(d)
    y = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.004) + highpass(rng.standard_normal(len(t)), 2000) * np.exp(-t / 0.002) * 0.5
    return fade(norm(y, 0.6), 0.0003, 0.005)


def beep(f=1000, d=0.5, amp=0.5):
    t = t_axis(d)
    y = np.sin(2 * np.pi * f * t) * amp
    return fade(y.astype(np.float32), 0.004, 0.006)


def countdown_beep(final=False):
    return beep(1760 if final else 880, 0.42 if final else 0.16, 0.5)


def alarm():
    y = np.zeros(int(0.62 * SR))
    for k in range(3):
        b = osc_square(2093, 0.09, 0.5) * 0.25
        b = onepole_lp(b, 5000)
        b = fade(b, 0.003, 0.01)
        s = int(k * 0.17 * SR); y[s:s + len(b)] += b
    return norm(y, 0.6)


def snare_hit(amp=1.0):
    d = 0.18; t = t_axis(d)
    noise = highpass(rng.standard_normal(len(t)), 1800) * np.exp(-t / 0.05)
    tone = np.sin(2 * np.pi * 185 * t) * np.exp(-t / 0.04) * 0.6
    return (noise + tone) * amp


def drumroll(d=1.0):
    y = np.zeros(int((d + 0.2) * SR)); t = 0.0
    while t < d:
        u = t / d
        h = snare_hit(0.25 + 0.75 * u ** 1.5)
        s = int(t * SR); y[s:s + len(h)] += h[:len(y) - s]
        t += 1 / 22 + rng.uniform(-0.004, 0.004)
    return fade(norm(y, 0.55), 0.002, 0.05)


def crash(d=1.8):
    t = t_axis(d)
    n = highpass(highpass(rng.standard_normal(len(t)), 3500), 3500) * np.exp(-t / 0.55) * (1 - np.exp(-t / 0.003))
    kick = sine_sweep(45 + 90 * np.exp(-t / 0.03), d) * np.exp(-t / 0.18)
    return fade(norm(n * 0.8 + kick * 0.9, 0.9), 0.0005, 0.1)


def boing(d=0.7):
    t = t_axis(d)
    f = 210 * (1 + 0.35 * t) * (1 + 0.28 * np.exp(-t / 0.3) * np.sin(2 * np.pi * 15 * t))
    y = sine_sweep(f, d) + 0.25 * sine_sweep(2 * f, d)
    return fade(norm(y * np.exp(-t / 0.3) * (1 - np.exp(-t / 0.004)), 0.6))


def slide_whistle(d=0.5, f0=480, f1=1900):
    t = t_axis(d); u = t / d
    f = f0 * (f1 / f0) ** u * (1 + 0.012 * np.sin(2 * np.pi * 6 * t))
    y = sine_sweep(f, d) + 0.15 * sine_sweep(2 * f, d)
    y += onepole_lp(rng.standard_normal(len(t)), 3000) * 0.04
    env = np.minimum(1, u / 0.12) * np.minimum(1, (1 - u) / 0.15)
    return fade(norm(y * env, 0.45))


def sad_trombone():
    notes = [(233.08, .42), (220.0, .42), (207.65, .42), (196.0, 1.25)]
    out = []
    for k, (f, d) in enumerate(notes):
        t = t_axis(d)
        vib = 1 + (0.025 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / 0.3) if k == 3 else 0)
        x = osc_saw(f * vib, d)
        u = t / d
        cut = 350 + 1700 * np.sin(np.pi * np.minimum(1, u * (1.6 if k < 3 else 0.9))) ** 1.2
        y = np.zeros_like(x); s = 0.0
        for i in range(len(x)):
            a = np.exp(-2 * np.pi * cut[i] / SR)
            s = (1 - a) * x[i] + a * s
            y[i] = s
        env = np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.06)
        out.append(y * env)
    return fade(norm(np.concatenate(out), 0.6))


def shutter():
    y = np.zeros(int(0.15 * SR))
    for s0, a in ((0, 1.0), (0.055, 0.7)):
        d = 0.02; t = t_axis(d)
        c = highpass(rng.standard_normal(len(t)), 2500) * np.exp(-t / 0.004) * a
        s = int(s0 * SR); y[s:s + len(c)] += c
    return norm(y, 0.6)


def riser(d=0.9):
    t = t_axis(d); u = t / d
    tone = sine_sweep(180 * (900 / 180) ** u, d) * 0.4
    noise = svf_bandpass(rng.standard_normal(len(t)), 600 * (6000 / 600) ** u, 1.0)
    y = (tone + noise * 0.6) * u ** 2
    return fade(norm(y, 0.6), 0.01, 0.01)


def rewind_whine(d=0.7):
    t = t_axis(d); u = t / d
    y = osc_saw(900 + 1800 * u, d) * 0.3 + svf_bandpass(rng.standard_normal(len(t)), 2500 + 2000 * u, 2.0)
    y = onepole_lp(y, 5000)
    return fade(norm(y * np.minimum(1, u / 0.1), 0.4), 0.01, 0.03)


# ---------------------------------------------------------------- chiptune (original)
def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def chiptune(bars=4, bpm=152):
    e = 60 / bpm / 2  # eighth note
    C5, D5, E5, F5, G5, A5, B5, C6, D6, E6 = 72, 74, 76, 77, 79, 81, 83, 84, 86, 88
    lead = [C5, E5, G5, C6, G5, E5, C5, E5,
            D5, F5, A5, D6, A5, F5, D5, F5,
            E5, G5, B5, E6, B5, G5, E5, G5,
            F5, A5, G5, B5, C6, None, G5, None]
    bass = [48, 48, 43, 43, 50, 50, 45, 45, 52, 52, 47, 47, 53, 53, 43, 43]
    total = int(bars * 8 * e * SR) + SR
    y = np.zeros(total)
    for i in range(bars * 8):
        n = lead[i % len(lead)]
        if n is None: continue
        d = e * 0.92; t = t_axis(d)
        tone = osc_square(midi(n), d, 0.25) * 0.22 * np.exp(-t / 0.35)
        tone = fade(tone, 0.002, 0.01)
        s = int(i * e * SR); y[s:s + len(tone)] += tone
        # echo
        s2 = s + int(e * 0.75 * SR); y[s2:s2 + len(tone)] += tone[:len(y) - s2] * 0.3
    for i in range(bars * 4):
        n = bass[i % len(bass)]
        d = 2 * e * 0.95
        tone = fade(osc_tri(midi(n), d) * 0.35, 0.002, 0.02)
        s = int(i * 2 * e * SR); y[s:s + len(tone)] += tone
    for i in range(bars * 8):
        s = int(i * e * SR)
        if i % 4 == 0:  # kick
            d = 0.16; t = t_axis(d)
            k = sine_sweep(50 + 110 * np.exp(-t / 0.025), d) * np.exp(-t / 0.08) * 0.55
            y[s:s + len(k)] += k
        if i % 4 == 2:  # snare
            h = snare_hit(0.28); y[s:s + len(h)] += h
        hh_d = 0.03; t = t_axis(hh_d)
        hh = highpass(rng.standard_normal(len(t)), 7000) * np.exp(-t / 0.008) * (0.12 if i % 2 else 0.07)
        y[s:s + len(hh)] += hh
    y = y[:int(bars * 8 * e * SR)]
    return fade(norm(y, 0.8), 0.005, 0.2)


if __name__ == "__main__":
    items = {
        "whoosh": whoosh(), "whoosh_short": whoosh(0.28, 500, 4000, 0.5), "boom": boom(), "pop": pop(),
        "ding": ding(), "sparkle": sparkle(), "tick": tick(2600), "tock": tick(1700), "censor": beep(1000, 0.5, 0.55),
        "cd_beep": countdown_beep(False), "cd_go": countdown_beep(True), "alarm": alarm(), "drumroll": drumroll(1.0),
        "crash": crash(), "boing": boing(), "slide_up": slide_whistle(), "sad_trombone": sad_trombone(),
        "shutter": shutter(), "riser": riser(), "rewind_whine": rewind_whine(), "chiptune": chiptune(4),
    }
    for k, v in items.items():
        save(k, v)
        print(f"{k:14s} {len(v)/SR:5.2f}s peak={np.max(np.abs(v)):.2f} rms={np.sqrt(np.mean(v**2)):.3f}")
