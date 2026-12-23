"""Voice lines (Kokoro 'af_heart', Apache-2.0) + extra SFX + an original light-pop music loop."""
import json, os, sys, wave
import numpy as np
import sherpa_onnx

sys.path.insert(0, "/home/claude/scripts")
import sfx as S

OUT = "/home/claude/reel/audio"
os.makedirs(OUT, exist_ok=True)
SR = 48000
K = "/home/claude/models/kokoro-multi-lang-v1_0"

LINES = {
    "intro": "Red flag, or green flag?",
    "s1": "He calls all his exes crazy.",
    "s2": "He remembers your coffee order.",
    "s3": "He's rude to the waiter.",
    "s4": "He gave his car a name.",
    "s5": "He sends you TikToks all day.",
    "s6": "He gets along with your friends.",
    "s7": "He says you're not like other girls.",
    "v_red": "Red flag!",
    "v_green": "Green flag!",
    "v_beige": "Beige flag! Weird... but harmless.",
    "outro": "How many did you get right? Comment your score... and send this to him.",
}


def save(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def trim(x, sr, thr=0.012, pad=0.03):
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0:
        return x
    a = max(0, idx[0] - int(pad * sr)); b = min(len(x), idx[-1] + int(pad * sr))
    return x[a:b]


def resample(x, sr_in, sr_out):
    n = int(round(len(x) * sr_out / sr_in))
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)


def tts_lines():
    cfg = sherpa_onnx.OfflineTtsConfig(
        model=sherpa_onnx.OfflineTtsModelConfig(
            kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(
                model=f"{K}/model.onnx", voices=f"{K}/voices.bin", tokens=f"{K}/tokens.txt",
                data_dir=f"{K}/espeak-ng-data", lexicon=f"{K}/lexicon-us-en.txt", dict_dir=f"{K}/dict"),
            num_threads=2, provider="cpu"),
        max_num_sentences=2)
    tts = sherpa_onnx.OfflineTts(cfg)
    meta = {}
    for k, txt in LINES.items():
        a = tts.generate(txt, sid=3, speed=1.08)
        x = np.array(a.samples, np.float32)
        x = trim(x, a.sample_rate)
        x = resample(x, a.sample_rate, SR)
        x = x / (np.max(np.abs(x)) + 1e-9) * 0.9
        save(f"{OUT}/{k}.wav", x)
        meta[k] = round(len(x) / SR, 3)
        print(f"{k:8s} {meta[k]:5.2f}s  {txt}", flush=True)
    json.dump(meta, open(f"{OUT}/durations.json", "w"), indent=1)


# ------------------------------------------------------------ extra SFX
def buzzer(d=0.38):
    t = S.t_axis(d)
    y = S.osc_square(118, d, 0.5) + S.osc_square(124, d, 0.5) + 0.5 * S.osc_saw(59, d)
    y = S.onepole_lp(y, 1800)
    env = np.minimum(1, t / 0.005) * np.exp(-t / 0.5) * (t < d - 0.02)
    return S.fade(S.norm(y * env, 0.7), 0.002, 0.03)


def chime2():
    d = 0.9; y = np.zeros(int(d * SR))
    for k, f in enumerate((1046.5, 1568.0)):
        b = S.bell(f, 0.8, 1.0 - 0.2 * k)
        s = int(k * 0.085 * SR); y[s:s + len(b)] += b[:len(y) - s]
    return S.fade(S.norm(y, 0.6))


def stamp():
    d = 0.25; t = S.t_axis(d)
    thump = S.sine_sweep(140 * np.exp(-t / 0.05) + 55, d) * np.exp(-t / 0.07)
    slap = S.onepole_lp(S.rng.standard_normal(len(t)), 2500) * np.exp(-t / 0.018)
    return S.fade(S.norm(thump + 0.8 * slap, 0.8), 0.0005, 0.02)


# ------------------------------------------------------------ original light-pop loop
def pluck(f, d=0.55, amp=1.0):
    t = S.t_axis(d)
    y = sum((1 / k ** 1.3) * np.sin(2 * np.pi * k * f * t) * np.exp(-t / (0.32 / k ** 0.8)) for k in range(1, 7))
    return y * (1 - np.exp(-t / 0.002)) * amp


def music(bars=8, bpm=112):
    beat = 60 / bpm; e = beat / 2
    n = int(bars * 4 * beat * SR) + SR
    y = np.zeros(n)
    mid = lambda m: 440 * 2 ** ((m - 69) / 12)
    prog = [(60, [60, 64, 67, 72]), (55, [59, 62, 67, 71]), (57, [57, 60, 64, 69]), (53, [57, 60, 65, 69])]  # C G Am F
    arp = [0, 1, 2, 3, 2, 1, 2, 3]
    for b in range(bars):
        root, ch = prog[b % 4]
        t0 = b * 4 * beat
        for i, k in enumerate(arp):
            p = pluck(mid(ch[k] + 12), 0.5, 0.18 if i % 2 == 0 else 0.13)
            s = int((t0 + i * e) * SR); y[s:s + len(p)] += p[:n - s]
        for i, off in enumerate((0, 1.5, 2, 3.5)):   # bass
            d = beat * (1.4 if i % 2 == 0 else 0.45); t = S.t_axis(d)
            f = mid(root - 24 + (12 if i == 3 else 0))
            bs = np.tanh(1.6 * np.sin(2 * np.pi * f * t)) * np.minimum(1, t / 0.006) * np.exp(-t / 0.5) * 0.30
            s = int((t0 + off * beat) * SR); y[s:s + len(bs)] += S.fade(bs, 0.002, 0.02)[:n - s]
        pad_d = 4 * beat; t = S.t_axis(pad_d)
        pad = sum(np.sin(2 * np.pi * mid(m) * t) for m in ch[:3]) * 0.025
        pad *= np.minimum(1, t / 0.4) * np.minimum(1, (pad_d - t) / 0.3)
        s = int(t0 * SR); y[s:s + len(pad)] += pad[:n - s]
        for q in range(4):  # drums
            s = int((t0 + q * beat) * SR)
            if q in (0, 2):
                d = 0.22; t = S.t_axis(d)
                kk = S.sine_sweep(48 + 90 * np.exp(-t / 0.03), d) * np.exp(-t / 0.12) * 0.5
                y[s:s + len(kk)] += kk[:n - s]
            else:
                clap = np.zeros(int(0.2 * SR))
                for j in range(3):
                    tt = S.t_axis(0.2 - j * 0.011)
                    burst = S.highpass(S.rng.standard_normal(len(tt)), 1200) * np.exp(-tt / (0.012 if j < 2 else 0.09))
                    clap[int(j * 0.011 * SR):int(j * 0.011 * SR) + len(burst)] += burst
                y[s:s + len(clap)] += clap[:n - s] * 0.16
            for h in range(2):
                hs = int((t0 + q * beat + h * e + (0.02 if h else 0)) * SR)
                tt = S.t_axis(0.04)
                hh = S.highpass(S.rng.standard_normal(len(tt)), 7000) * np.exp(-tt / 0.01) * (0.05 if h else 0.035)
                y[hs:hs + len(hh)] += hh[:n - hs]
    y = y[:int(bars * 4 * beat * SR)]
    return S.fade(S.norm(y, 0.8), 0.01, 0.05)


if __name__ == "__main__":
    for name, fn in (("buzzer", buzzer), ("chime2", chime2), ("stamp", stamp)):
        save(f"{OUT}/{name}.wav", fn())
    m = music()
    save(f"{OUT}/music.wav", m)
    print("music", round(len(m) / SR, 2), "s")
    if "--no-tts" not in sys.argv:
        tts_lines()
