"""Voice for a reel (rebuilt 23/12/2026): takes of the «vivace» voice from GitHub -> recogniser score + liveliness ->
best take per line -> trimmed, levelled voice track at 48 kHz with the time of every caption piece and word.

python3 voice5.py <spec.py> <takes_dir>   writes <work>/voice.wav, <work>/timing.json, <work>/takes_report.txt
"""
import difflib
import importlib.util
import json
import os
import re
import subprocess
import sys

import numpy as np
import soundfile as sf
from num2words import num2words

SR = 48000
GAP = 0.12  # silence between lines (s)
M = "/home/claude/models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8/"
_REC = None


def rec():
    global _REC
    if _REC is None:
        import sherpa_onnx
        _REC = sherpa_onnx.OfflineRecognizer.from_transducer(
            encoder=M + "encoder.int8.onnx", decoder=M + "decoder.int8.onnx", joiner=M + "joiner.int8.onnx",
            tokens=M + "tokens.txt", num_threads=2, model_type="nemo_transducer", decoding_method="greedy_search")
    return _REC


def load(path, sr=SR):
    x, s = sf.read(path, dtype="float32", always_2d=False)
    if x.ndim > 1:
        x = x.mean(1)
    if s != sr:
        import librosa
        x = librosa.resample(x, orig_sr=s, target_sr=sr)
    return x.astype(np.float32)


def asr_words(x, sr=SR):
    """[(word, t0, t1)] from the recogniser (16 kHz inside)."""
    import librosa
    y = librosa.resample(x, orig_sr=sr, target_sr=16000) if sr != 16000 else x
    r = rec()
    st = r.create_stream()
    st.accept_waveform(16000, np.concatenate([np.zeros(3200, np.float32), y, np.zeros(4800, np.float32)]))
    r.decode_stream(st)
    res = st.result
    words, cur, t0 = [], "", None
    for tok, ts in zip(res.tokens, res.timestamps):
        ts -= 0.2
        if tok.startswith("▁") or tok.startswith(" ") or cur == "":
            if cur:
                words.append([cur, t0, ts])
            cur, t0 = tok.lstrip("▁ "), ts
        else:
            cur += tok
    if cur:
        words.append([cur, t0, t0 + 0.3])
    for i in range(len(words) - 1):
        words[i][2] = min(words[i][2], words[i + 1][1]) if words[i][2] > words[i][1] else words[i + 1][1]
    return [(w, max(0.0, a), max(0.0, b)) for w, a, b in words if w.strip()]


def norm_words(text):
    """lowercase words without punctuation; digits and % spelled out in Italian; elisions split."""
    t = text.lower().replace("’", "'").replace("%", " per cento ")
    t = re.sub(r"(?<![\d.])(\d{1,3}(?:\.\d{3})+)(?![\d.,])", lambda m: m.group(1).replace(".", ""), t)  # 10.000
    t = re.sub(r"(\d+)[.,](\d+)", r"\1 virgola \2", t)
    t = re.sub(r"\d+", lambda m: " " + num2words(int(m.group()), lang="it") + " ", t)
    t = re.sub(r"([a-zàèéìòù]+)'", r"\1 ", t)
    t = re.sub(r"[^a-zàèéìòù ]+", " ", t)
    return t.split()


def wer(ref, hyp):
    sm = difflib.SequenceMatcher(a=ref, b=hyp, autojunk=False)
    match = sum(b.size for b in sm.get_matching_blocks())
    return 1.0 - match / max(1, len(ref)), sm


def pitch_traits(x, sr=SR):
    """(liveliness in semitones, median pitch in Hz)"""
    import librosa
    y = librosa.resample(x, orig_sr=sr, target_sr=16000)
    f0, vf, _ = librosa.pyin(y, fmin=70, fmax=500, sr=16000, frame_length=1024)
    f = f0[vf & ~np.isnan(f0)]
    if len(f) < 10:
        return 0.0, 0.0
    st = 12 * np.log2(f / np.median(f))
    return float(np.percentile(st, 90) - np.percentile(st, 10)), float(np.median(f))


def liveliness(x, sr=SR):
    return pitch_traits(x, sr)[0]


def syllables(text):
    return len(re.findall(r"[aeiouàèéìòù]+", " ".join(norm_words(text))))


def talk_time(x, sr=SR):
    """seconds of speech without the pauses of 0.15 s or more (the pace is syllables per talk second)"""
    hop = int(0.01 * sr)
    n = len(x) // hop
    db = 20 * np.log10(np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) for i in range(n)]) + 1e-6)
    sp = db > db.max() - 35
    idx = np.where(sp)[0]
    s, cur, gaps = sp[idx[0]:idx[-1] + 1], 0, 0.0
    for v in s:
        if not v:
            cur += 1
        else:
            if cur >= 15:
                gaps += cur * 0.01
            cur = 0
    return len(s) * 0.01 - gaps


def trim(x, sr=SR, lead=0.04, tail=0.16, fade=0.05):
    hop = int(0.02 * sr)
    n = len(x) // hop
    r = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(n)])
    p95 = float(np.percentile(r, 95))
    loud = np.nonzero(r > 0.15 * p95)[0]
    if not len(loud):
        return x, 0.0
    s, e = int(loud[0]), int(loud[-1]) + 1
    while s > 0 and r[s - 1] > 0.05 * p95:     # soft onset
        s -= 1
    lim = min(n, e + 15)                         # follow the decay of the last syllable (max 0.3 s)
    while e < lim and r[e] > 0.05 * p95:
        e += 1
    a = max(0, s * hop - int(lead * sr))
    y = x[a:min(len(x), e * hop + int(tail * sr))].copy()
    k = int(fade * sr)
    y[-k:] *= np.linspace(1, 0, k)
    y[:int(0.005 * sr)] *= np.linspace(0, 1, int(0.005 * sr))
    return y, a / sr


def compress_pauses(y, sr=SR, max_pause=0.30, keep=0.14):
    """shorten silences inside a take to max_pause (no speed change): long gaps after «?» made reels drag."""
    hop = int(0.01 * sr)
    n = len(y) // hop
    r = np.array([np.sqrt(np.mean(y[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(n)])
    thr = 0.06 * np.percentile(r, 95)
    sil = r < thr
    out, i, last = [], 0, 0
    xf = int(0.01 * sr)
    while i < n:
        if sil[i]:
            j = i
            while j < n and sil[j]:
                j += 1
            if (j - i) * 0.01 > max_pause and i > 0 and j < n:
                a = i * hop + int(keep * sr)                 # keep the first part of the pause
                b = j * hop - int((max_pause - keep) * sr)   # and the last part
                seg = y[last:a].copy()
                if out:
                    seg[:xf] *= np.linspace(0, 1, xf)
                seg[-xf:] *= np.linspace(1, 0, xf)
                out.append(seg)
                last = b
            i = j
        else:
            i += 1
    seg = y[last:].copy()
    if out:
        seg[:xf] *= np.linspace(0, 1, xf)
    out.append(seg)
    return np.concatenate(out).astype(np.float32)


def stretch(y, tempo, sr=SR, pitch=1.0):
    """same formants, tempo x and pitch x (rubberband); done per take so the onsets stay clean."""
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        a, b = os.path.join(td, "a.wav"), os.path.join(td, "b.wav")
        sf.write(a, y, sr)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-af",
                        f"rubberband=tempo={tempo}:pitch={pitch:.5f}:transients=smooth:formant=preserved:pitchq=quality:"
                        "window=standard",
                        "-ar", str(sr), "-ac", "1", b], check=True)
        z, _ = sf.read(b, dtype="float32")
    return z


def squash(words):
    """letters only, without the silent h: «con grassa» = «congrassa», «ha» = «a»."""
    return "".join(w[1:] if w.startswith("h") else w for w in words)


def level(x, target_db=-20.0):
    act = x[np.abs(x) > 0.02 * np.abs(x).max()]
    rms = np.sqrt(np.mean(act ** 2) + 1e-12)
    return x * (10 ** (target_db / 20) / rms)


def pieces_of(line):
    out = []
    for p in line.split("|"):
        p = p.strip()
        if p:
            out.append((p.lstrip("^").strip(), p.startswith("^")))
    return out


def choose(choice, keys, target):
    """liveliest correct take per line, then swap to shorter takes (least liveliness lost per second saved) until
    the voice fits the target length (Emmanuele, 22/12: reels of 25-30 s on average)."""
    pick = {k: 0 for k in keys}
    gaps = 0.04 + GAP * (len(keys) - 1) + 0.12

    def total():
        return gaps + sum(choice[k][pick[k]]["dur"] for k in keys)
    while total() > target:
        best = None
        for k in keys:
            cur = choice[k][pick[k]]
            for j, o in enumerate(choice[k]):
                saved = cur["dur"] - o["dur"]
                # never trade a question's intonation or a lively take (more than 6 st flatter) for time
                if saved > 0.05 and o["q"] >= cur["q"] and cur["lv"] - o["lv"] <= 6.0:
                    cost = max(0.0, cur["lv"] - o["lv"]) / saved
                    if best is None or cost < best[0]:
                        best = (cost, k, j)
        if best is None:
            break
        pick[best[1]] = best[2]
    return pick, total()


def brightness(y, sr=SR):
    """median spectral centroid of the voiced frames (Hz), measured as when the voices were compared (16 kHz)"""
    import librosa
    x = librosa.resample(y, orig_sr=sr, target_sr=16000)
    hop = 160
    db = 20 * np.log10(librosa.feature.rms(y=x, frame_length=400, hop_length=hop)[0] + 1e-6)
    cent = librosa.feature.spectral_centroid(y=x, sr=16000, hop_length=hop)[0]
    m = min(len(db), len(cent))
    return float(np.median(cent[:m][db[:m] > db.max() - 35]))


def chain_a(y):
    """voice A (23/12): the same finish as the sample Emmanuele picked: a little more body, highs softened only as
    much as the take needs (same rule as then), gentle compression."""
    b = brightness(y)
    tre = -4.0 if b > 1600 else (-2.0 if b > 1480 else 0.0)
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af",
                        f"bass=g=2.5:f=170:w=0.8,treble=g={tre}:f=3000:w=0.7,"
                        "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120",
                        "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"],
                       input=y.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).copy()


def silences(y, sr=SR, rel=-32.0, min_s=0.06):
    """silences inside the speech (sample ranges) plus where the speech starts and ends"""
    hop = int(0.01 * sr)
    n = len(y) // hop
    db = 20 * np.log10(np.array([np.sqrt(np.mean(y[i * hop:(i + 1) * hop] ** 2)) for i in range(n)]) + 1e-7)
    sil = db < db.max() + rel
    sp = np.where(~sil)[0]
    iv, i = [], sp[0]
    while i <= sp[-1]:
        if sil[i]:
            j = i
            while j <= sp[-1] and sil[j]:
                j += 1
            if (j - i) * 0.01 >= min_s:
                iv.append((i * hop, j * hop))
            i = j
        else:
            i += 1
    return iv, sp[0] * hop, (sp[-1] + 1) * hop


def shape_pauses(y, ws, line, sr=SR, comma=0.28, stop=0.32, inner=0.10):
    """voice A (Emmanuele 23/12: «anche la cadenza, anche le pause ... come quella della voce A»). In the sample he
    picked, every punctuation mark gets about 0.3 s of silence (0.28-0.31) and a phrase never stops in the middle.
    Each pause in the take is set that way (after a comma or colon 0.28 s, after . ? ! 0.32 s, elsewhere at most
    0.10 s) and the take is cut to its speech: build() adds the pause between lines the same way."""
    exp, punct = [], []
    for tk in line.replace("|", " ").replace("^", "").split():
        nw = norm_words(tk)
        m = re.search(r"([,:;.?!…])\W*$", tk)
        for j, w in enumerate(nw):
            exp.append(w)
            punct.append(m.group(1) if (m and j == len(nw) - 1) else "")
    hyp, owner = [], []
    for k, (w, _, _) in enumerate(ws):
        for nw in norm_words(w):
            hyp.append(nw)
            owner.append(k)
    _, sm = wer(exp, hyp)
    h2e = {}
    for blk in sm.get_matching_blocks():
        for j in range(blk.size):
            h2e[blk.b + j] = blk.a + j
    first = {}
    for h, k in enumerate(owner):
        first.setdefault(k, h)
    def punct_before(k):           # punctuation in the script before recognised word k ("" if none or unknown)
        if k in first and first[k] in h2e and h2e[first[k]] > 0:
            return punct[h2e[first[k]] - 1]
        return ""
    iv, s0, s1 = silences(y, sr)
    edits, done = [], set()
    for a, b in iv:
        p = ""
        # the word after the silence: the first one that starts after the silence begins (the recogniser gives
        # start times only, and a short word can be stamped a little early, inside the silence)
        k = next((q for q in range(len(ws)) if ws[q][1] >= a / sr - 0.03), None)
        if k is not None and k > 0:
            p = punct_before(k)
            done.add(k)
        cur = (b - a) / sr
        edits.append((a, b, (stop if p in ".?!…" else comma) if p else min(cur, inner)))
    # a punctuation mark the take ran through: the pause goes in the quietest 10 ms just before the next word
    hop = int(0.01 * sr)
    for k in range(1, len(ws)):
        p = punct_before(k)
        if not p or k in done:
            continue
        lo, hi = int((ws[k][1] - 0.10) * sr), int((ws[k][1] + 0.03) * sr)
        lo, hi = max(lo, s0), min(hi, s1)
        if hi - lo < 2 * hop:
            continue
        e = [np.mean(y[i:i + hop] ** 2) for i in range(lo, hi - hop, hop // 2)]
        c = lo + int(np.argmin(e)) * (hop // 2) + hop // 2
        if any(a <= c <= b for a, b, _ in edits):
            continue
        edits.append((c, c, stop if p in ".?!…" else comma))
    edits.sort()
    out, pos = [], s0
    fade = int(0.008 * sr)
    for a, b, tgt in edits:
        n = int(tgt * sr)
        if a == b:                                   # inserted pause: short fades on both sides of the cut
            left = y[pos:a].copy()
            left[-fade:] *= np.linspace(1, 0, min(fade, len(left)), dtype=np.float32)[-len(left[-fade:]):]
            out += [left, np.zeros(n, np.float32)]
            nxt = y[a:a + fade].copy()
            nxt *= np.linspace(0, 1, len(nxt), dtype=np.float32)
            out.append(nxt)
            pos = a + len(nxt)
            continue
        seg = y[a:b]
        if n <= len(seg):
            h = n // 2
            seg = np.concatenate([seg[:h], seg[len(seg) - (n - h):]])
        else:
            mid = len(seg) // 2
            seg = np.concatenate([seg[:mid], np.zeros(n - len(seg), np.float32), seg[mid:]])
        out += [y[pos:a], seg]
        pos = b
    out.append(y[pos:s1])
    z = np.concatenate(out).astype(np.float32)
    f = int(0.01 * sr)
    z[:f] *= np.linspace(0, 1, f, dtype=np.float32)
    z[-f:] *= np.linspace(1, 0, f, dtype=np.float32)
    return z


_ENC = None


def a_likeness(y, ref_path, sr=SR):
    """speaker similarity (Resemblyzer, weights inside its pip package) between a take and voice A's sample"""
    global _ENC
    import librosa
    os.environ.setdefault("TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD", "1")   # the package's own pre-2020 weights file
    from resemblyzer import VoiceEncoder
    if _ENC is None:
        _ENC = (VoiceEncoder("cpu", verbose=False), {})
    enc, refs = _ENC

    def emb(x):
        x = x / (np.max(np.abs(x)) + 1e-9) * 0.9
        return enc.embed_utterance(x)
    if ref_path not in refs:
        refs[ref_path] = emb(librosa.load(ref_path, sr=16000)[0])
    return float(np.dot(refs[ref_path], emb(librosa.resample(y, orig_sr=sr, target_sr=16000))))


def eq_match(y, ref_path, sr=SR, max_db=6.0, f_max=11000.0):
    """tonal balance of the voice matched to a reference recording (long-term spectrum, 1/3-octave smoothed, at
    most ±max_db, linear phase so the word timings do not move)"""
    import librosa
    from scipy import signal
    a = librosa.load(ref_path, sr=sr)[0]
    f, pa = signal.welch(a, fs=sr, nperseg=4096, noverlap=3072)
    _, pb = signal.welch(y, fs=sr, nperseg=4096, noverlap=3072)
    r = 10 * np.log10((pa + 1e-12) / (pb + 1e-12))
    r -= np.median(r[(f > 300) & (f < 3000)])
    sm = np.array([np.mean(r[(f >= fc / 2 ** (1 / 6)) & (f <= fc * 2 ** (1 / 6))]) if fc > 20 else 0.0 for fc in f])
    sm = np.clip(np.nan_to_num(sm), -max_db, max_db)
    sm[f < 90] = 0.0
    hi = f > 11000
    sm[hi] *= np.clip((14000 - f[hi]) / 3000, 0, 1)
    sm[f > f_max] *= np.clip(1 - (f[f > f_max] - f_max) / 1000, 0, 1)
    fir = signal.firwin2(2049, f / (sr / 2), 10 ** (sm / 20))
    z = signal.fftconvolve(y, fir)[1024:1024 + len(y)].astype(np.float32)
    return z * (np.max(np.abs(y)) / (np.max(np.abs(z)) + 1e-9))


_HEARD = next((p for p in ("/home/claude/reel-autopilot/voci/vito_a_ref_sentita.wav",
                            "/home/claude/prova_metodo/voci_nuove/R2_s31_ritmo.wav") if os.path.exists(p)),
              "/home/claude/reel-autopilot/voci/vito_a_ref_sentita.wav")
# 23/12/2026 21:38, Emmanuele on test 4: «PERFETTA BRAVISSIMO». Voice A for every reel from 27/12: takes cloned from
# voci/vito_a_ref_pulita.wav (vivace.yml, voice "a3", 4 «precisa» + 4 «viva» per line: jobs_a3.py), then these rules.
VOICE_A3 = dict(
    voice_chain="a",                     # same finish as the sample he chose (more body, gentle compression)
    ref_hz=115.7, band=(-3.0, 3.5),      # pitch of the sample; livelier takes run a little higher
    sim_ref=_HEARD, rank="lively_close", sim_margin=0.025,   # liveliest among the takes closest to the sample
    lv_max=22,                           # wider pitch range than that = tracking glitch or strained take
    rate_target=6.5, tempo_tol=0.04,     # its natural pace is ~6.5-6.8 syllables/s: no time stretch (metallic)
    pause_shape=True, pause_comma=0.24, pause_stop=0.28,     # a pause at every punctuation mark, none mid-phrase
)


def measured(path, y, sim_ref):
    """words, liveliness, pitch and likeness of a take; kept on disk (30/12/2026), so changing a pause or a choice does not
    cost ten minutes again"""
    import hashlib
    st = os.stat(path)
    ck = f"/home/claude/v5/cache/takes/{hashlib.sha1(f'{path}|{st.st_mtime}|{st.st_size}|{sim_ref}'.encode()).hexdigest()}.json"
    if os.path.exists(ck):
        d = json.load(open(ck))
        return [tuple(w) for w in d["ws"]], d["lv"], d["hz"], d["sim"]
    ws = asr_words(y)
    lv, hz = pitch_traits(y)
    sim = a_likeness(y, sim_ref) if sim_ref else 0.0
    os.makedirs(os.path.dirname(ck), exist_ok=True)
    json.dump(dict(ws=[[w, float(a), float(b)] for w, a, b in ws], lv=float(lv), hz=float(hz or 0.0), sim=float(sim)), open(ck, "w"))
    return ws, lv, hz, sim


def build(spec_path, takes_dir, target=None):
    sp = importlib.util.spec_from_file_location("spec", spec_path)
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    S = m.SPEC
    if S.get("voice") == "a3":
        for k, v in VOICE_A3.items():
            S.setdefault(k, v)
    work = S["work"]; os.makedirs(work, exist_ok=True)
    caps = S.get("caps", {})
    target = target or S.get("voice_target", 31.2)
    report, choice = [], {}
    keys = list(S["lines"])
    for key in keys:
        line = S["lines"][key]
        spoken = re.sub(r"\s+", " ", line.replace("|", " ").replace("^", "")).strip()
        ref = norm_words(spoken)
        pre = f"{S['stem']}__{key}"          # «t1» must not pick up the takes of «t10», «t11»...
        cands = sorted(f for f in os.listdir(takes_dir) if f.endswith(".wav") and (f == pre + ".wav" or f.startswith(pre + "_")))
        opts = []
        for f in cands:
            x = load(os.path.join(takes_dir, f))
            y, off = trim(x)
            y = compress_pauses(y)
            ws, lv, hz, sim = measured(os.path.join(takes_dir, f), y, S.get("sim_ref"))
            hyp = norm_words(" ".join(w for w, _, _ in ws))
            e, _ = wer(ref, hyp)
            ok = 1.0 if squash(ref) == squash(hyp) else round(1 - e, 2)
            st = 12 * np.log2(hz / S["ref_hz"]) if S.get("ref_hz") and hz else 0.0
            report.append(f"{key:5s} {f:40s} {len(y)/SR:5.2f}s  corretto {ok:4.0%}  vivacità {lv:4.1f} st  "
                          f"altezza {hz:5.1f} Hz ({st:+.1f} st) | {' '.join(w for w,_,_ in ws)}")
            heard = " ".join(w for w, _, _ in ws)
            q = -abs(line.count("?") - heard.count("?"))   # a «?» not heard = flat question; one too many = an answer that sounds like a question (30/12)
            if S.get("sim_ref"):
                report[-1] += f"  somiglianza A {sim:.3f}"
            opts.append(dict(f=f, y=y, ws=ws, ok=ok, lv=lv, dur=len(y) / SR, q=q, hz=hz, st=st,
                             talk=talk_time(y), syl=syllables(spoken), sim=sim))
        top = max(o["ok"] for o in opts)
        opts = [o for o in opts if o["ok"] == top]
        if S.get("ref_hz"):     # voice A: a take pitched far from the chosen voice sounds like someone else
            lo, hi = S.get("band", (-3.0, 2.5))
            inside = [o for o in opts if lo <= o["st"] <= hi]
            if not inside:
                inside = [min(opts, key=lambda o: abs(o["st"]))]
                report.append(f"  !! {key}: nessuna take vicina all'altezza della voce A, tengo la più vicina")
            opts = inside
        if S.get("lv_max"):     # a pitch range out of the ordinary is a tracking glitch or a strained take
            opts = [o for o in opts if o["lv"] <= S["lv_max"]] or opts
        if S.get("sim_floor"):  # a take that sounds less like voice A than the others is left out
            close = [o for o in opts if o["sim"] >= S["sim_floor"]]
            opts = close or [max(opts, key=lambda o: o["sim"])]
        if S.get("rank") == "lively_close":   # among the takes closest to voice A, the liveliest
            top = max(o["sim"] for o in opts)
            opts = [o for o in opts if o["sim"] >= top - S.get("sim_margin", 0.025)]
            opts.sort(key=lambda o: (o["q"], int(o["lv"]), o["sim"]), reverse=True)
        elif S.get("rank_sim"):   # voice A: the take that sounds most like the sample first, then the liveliest
            opts.sort(key=lambda o: (o["q"], round(o["sim"], 2), int(o["lv"] // 2), -o["dur"]), reverse=True)
        else:
            opts.sort(key=lambda o: (o["q"], int(o["lv"] // 2), -o["dur"]), reverse=True)
        choice[key] = opts
    base = S.get("tempo_base", 1.0)

    def pace_base(pk):        # one tempo for the whole voice so its pace (syllables per talk second) hits the target
        rate = sum(choice[k][pk[k]]["syl"] for k in keys) / sum(choice[k][pk[k]]["talk"] for k in keys)
        return round(min(1.25, max(1.0, S["rate_target"] / rate)), 3), rate
    if S.get("rate_target"):
        base, _ = pace_base({k: 0 for k in keys})
    pick, tot = choose(choice, keys, target * base)
    if S.get("rate_target"):
        base, rate0 = pace_base(pick)
        report.append(f"ritmo naturale {rate0:.2f} sillabe/s -> obiettivo {S['rate_target']:.2f}: tempo x{base}")
    for k, fname in S.get("force", {}).items():   # a take chosen by hand after listening/checking the final mix
        for j, o in enumerate(choice[k]):
            if o["f"] == fname:
                pick[k] = j
    tot = 0.04 + GAP * (len(keys) - 1) + 0.12 + sum(choice[k][pick[k]]["dur"] for k in keys) / base
    report.append(f"scelta per stare entro {target:.1f} s: {tot:.2f} s")
    tempo = base
    if S.get("tempo_tol") and abs(tempo - 1.0) < S["tempo_tol"]:
        tempo = 1.0       # the phase vocoder dulls the voice even at x1.001 (harmonicity 12.05 -> 11.35 dB): skip it
        report.append("tempo lasciato naturale (differenza sotto la tolleranza)")
    ratio = 1.0
    if S.get("pitch_match") and S.get("ref_hz"):   # one shift for the whole voice: the lines keep their differences
        hz = [choice[k][pick[k]]["hz"] for k in keys if choice[k][pick[k]]["hz"]]
        shift = 12 * np.log2(S["ref_hz"] / float(np.exp(np.mean(np.log(hz))))) if hz else 0.0
        shift = max(-2.0, min(2.0, shift))
        if abs(shift) >= 0.3:
            ratio = 2 ** (shift / 12)
            report.append(f"altezza portata a quella della voce A: {shift:+.1f} semitoni su ogni take")
    if tot > S.get("tempo_above", 29.9):        # a touch faster (max 4%, pitch and formants kept) to stay in 25-30 s
        tempo = round(base * min(1.04, tot / S.get("tempo_to", 29.6)), 3)
    if tempo != 1.0:
        report.append(f"tempo x{tempo} su ogni take")
    track, beats, t = [np.zeros(int(0.04 * SR), np.float32)], [], 0.04
    for key in keys:
        line = S["lines"][key]
        o = choice[key][pick[key]]
        f, y, ws = o["f"], o["y"], o["ws"]
        if tempo != 1.0 or ratio != 1.0:
            y = stretch(y, tempo, pitch=ratio)
        if S.get("voice_chain") == "a":
            y = chain_a(y)
        if tempo != 1.0 or ratio != 1.0 or S.get("voice_chain"):
            ws = asr_words(y)
        if S.get("pause_shape"):
            y = shape_pauses(y, ws, line, comma=S.get("pause_comma", 0.28), stop=S.get("pause_stop", 0.32))
            ws = asr_words(y)
        y = level(y)
        report.append(f"  -> {key}: {f} ({o['dur']:.2f} s, vivacità {o['lv']:.1f}, corretto {o['ok']:.0%})")
        pcs = pieces_of(line)
        cap_pcs = pieces_of(caps[key]) if key in caps else pcs
        exp, owner = [], []
        for i, (p, _) in enumerate(pcs):
            for w in norm_words(p):
                exp.append(w); owner.append(i)
        hyp, ht = [], []
        for w, a, b in ws:
            for nw in norm_words(w):
                hyp.append(nw); ht.append((a, b))
        _, sm = wer(exp, hyp)
        times = [None] * len(exp)
        for blk in sm.get_matching_blocks():
            for j in range(blk.size):
                times[blk.a + j] = ht[blk.b + j]
        dur = len(y) / SR
        known = [i for i, v in enumerate(times) if v]
        for i in range(len(times)):              # fill unmatched words by interpolation
            if times[i] is None:
                lo = max([k for k in known if k < i], default=None)
                hi = min([k for k in known if k > i], default=None)
                a = times[lo][1] if lo is not None else 0.05
                b = times[hi][0] if hi is not None else dur - 0.1
                n_gap = (hi if hi is not None else len(times)) - (lo if lo is not None else -1) - 1
                pos = i - (lo if lo is not None else -1)
                step = (b - a) / max(1, n_gap)
                times[i] = (a + step * (pos - 1), a + step * pos)
        pieces = []
        for i, (p, punch) in enumerate(pcs):
            idx = [k for k, o2 in enumerate(owner) if o2 == i]
            p0 = times[idx[0]][0] if idx else 0.0
            p1 = times[idx[-1]][1] if idx else dur
            cap = cap_pcs[i][0] if i < len(cap_pcs) else p
            pieces.append(dict(text=p, cap=cap, punch=punch, t0=round(t + p0, 3), t1=round(t + p1, 3)))
        words = [dict(w=exp[k], t0=round(t + times[k][0], 3), t1=round(t + times[k][1], 3)) for k in range(len(exp))]
        beats.append(dict(key=key, t0=round(t, 3), t1=round(t + dur, 3), take=f, pieces=pieces, words=words,
                          correct=o["ok"], lv=round(o["lv"], 1)))
        track.append(y.astype(np.float32))
        gap = GAP if key != keys[-1] else 0.12
        if S.get("pause_shape") and key != keys[-1]:     # the take is cut to its speech: the whole pause is here
            gap = S.get("pause_stop", 0.32) if re.search(r"[.?!…]\W*$", line.strip()) else S.get("pause_comma", 0.28)
        gap = S.get("gap_after", {}).get(key, gap)   # 26/12: a beat of silence before a series' closing block
        track.append(np.zeros(int(gap * SR), np.float32))
        t += dur + gap
    v = np.concatenate(track)
    if S.get("eq_match"):
        v = eq_match(v, S["eq_match"], max_db=S.get("eq_max_db", 6.0), f_max=S.get("eq_fmax", 11000.0))
        report.append(f"timbro tonale allineato a {os.path.basename(S['eq_match'])}")
    dst = os.path.join(work, "voice.wav")
    sf.write(dst, v, SR)
    extra = {"last_hold": S["last_hold"]} if S.get("last_hold") else {}    # how long the closing line stays (film_end)
    json.dump(dict(duration=round(len(v) / SR, 3), tempo=tempo, beats=beats, **extra),
              open(os.path.join(work, "timing.json"), "w"), ensure_ascii=False, indent=1)
    open(os.path.join(work, "takes_report.txt"), "w").write("\n".join(report))
    print("\n".join(report))
    print(f"voce: {len(v)/SR:.2f} s, battute {len(beats)}; corrette al 100%: "
          f"{sum(b['correct'] == 1.0 for b in beats)}/{len(beats)}")


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
