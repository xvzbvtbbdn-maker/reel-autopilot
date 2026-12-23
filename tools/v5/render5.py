"""Reel renderer v5 (rebuilt 23/12/2026 after the workspace reset), with the look Emmanuele approved for the reels
from 25/12: an illustrated set behind the scene (blurred, tinted, slow push-in and parallax), smoother Vito, vignette
and a calmer bottom third under white captions, source in a dark pill, original music and light effects, -14 LUFS.

python3 render5.py <spec.py> [--test t1,t2,...] [--audio-only]
needs <work>/voice.wav and <work>/timing.json from voice5.py.
"""
import functools
import importlib.util
import json
import math
import os
import subprocess
import sys

import cv2
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import props5 as P  # noqa: E402
import vito5  # noqa: E402

W, H, FPS, SR = 1080, 1920, 30, 48000
SW, SH = 1080, 1100
# Layout v5.1 (23/12/2026): TikTok, Reels and Shorts cover the top ~290 px, the bottom ~660 px and a right column
# with their own buttons and text (HyperFrames safe areas). Scene drawn at 1080x1100, shown at 82% and centred.
# layout v5.3 (23/12): every word inside the area TikTok, Reels and Shorts all leave clear (y 288-1248, x 120-888,
# x <= 780 below y 840: the action rails are on the right), so the scene is centred on x 504, not 540
SCENE_S = 0.76
SCENE_CX = 504
SCENE_X, SCENE_Y = int(SCENE_CX - SW * SCENE_S / 2), 350
YELLOW, WHITE, INK = (255, 210, 63), (255, 255, 255), (24, 14, 56)
CAP_Y = 1203          # caption centre for the old PIL path; HyperFrames anchors the bottom at 1243
TITLE_Y, PILL_Y = 350, 318


def ease_back(k, s=1.7):
    k = min(1.0, max(0.0, k)) - 1.0
    return 1.0 + k * k * ((s + 1.0) * k + s)


def ease_out(k):
    k = min(1.0, max(0.0, k))
    return 1 - (1 - k) ** 3


def hex2rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ---------------------------------------------------------------- background
@functools.lru_cache(maxsize=32)
def set_image(path, tint_top, tint_bot, sharp=False):
    im = Image.open(path).convert("RGB")
    W2, H2 = int(W * 1.12), int(H * 1.12)
    k = max(W2 / im.width, H2 / im.height)
    im = im.resize((int(im.width * k + 0.5), int(im.height * k + 0.5)), Image.LANCZOS)
    x0, y0 = (im.width - W2) // 2, (im.height - H2) // 2
    a = np.array(im.crop((x0, y0, x0 + W2, y0 + H2)), np.float32)
    if sharp:                                    # the illustration IS the scene: no blur, no tint
        return a.astype(np.uint8)
    a = cv2.GaussianBlur(a, (0, 0), 2.2)
    yv = np.linspace(0, 1, H2, dtype=np.float32)[:, None, None]
    tint = np.array(tint_top, np.float32) * (1 - yv) + np.array(tint_bot, np.float32) * yv
    return np.clip(a * 0.85 + tint * 0.15, 0, 255).astype(np.uint8)


CAM = {"in": ((1.00, 0, 0), (1.12, 0, 0)), "out": ((1.12, 0, 0), (1.00, 0, 0)),
       "left": ((1.08, 40, 0), (1.08, -40, 0)), "right": ((1.08, -40, 0), (1.08, 40, 0)),
       "up": ((1.08, 0, 50), (1.08, 0, -50)), "down": ((1.08, 0, -50), (1.08, 0, 50)),
       "push": ((1.02, 0, 0), (1.22, 0, -30))}


def story_frame(A, move, prog):
    """Ken Burns: from one framing to another over the whole beat, eased; A is the picture at 1.12 x the frame"""
    (z0, x0, y0), (z1, x1, y1) = CAM.get(move, CAM["in"])
    e = prog * prog * (3 - 2 * prog)
    z, px, py = z0 + (z1 - z0) * e, x0 + (x1 - x0) * e, y0 + (y1 - y0) * e
    z = z / 1.06                                 # the picture is 1.12 x the frame: room for the moves
    M = cv2.getRotationMatrix2D((A.shape[1] / 2, A.shape[0] / 2), 0.0, z)
    M[0, 2] += (W - A.shape[1]) / 2 + px
    M[1, 2] += (H - A.shape[0]) / 2 + py
    return cv2.warpAffine(A, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def set_frame(A, t, bi, prog):
    z, px, py = ((1.0, 0, 0), (1.045, -30, -16), (1.02, 28, 12))[bi % 3]
    z *= 1.0 + 0.03 * prog
    M = cv2.getRotationMatrix2D((A.shape[1] / 2, A.shape[0] / 2), 0.0, z)
    M[0, 2] += (W - A.shape[1]) / 2 + px + 12 * math.sin(2 * math.pi * t / 4.3)
    M[1, 2] += (H - A.shape[0]) / 2 + py + 8 * math.sin(2 * math.pi * t / 5.1)
    return cv2.warpAffine(A, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


@functools.lru_cache(maxsize=1)
def polish_mask():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.45) / (H * 0.66)) ** 2)
    vig = 1.0 - 0.17 * np.clip((r - 0.55) / 0.65, 0, 1) ** 1.5
    bottom = 1.0 - 0.22 * np.clip((yy / H - 0.62) / 0.38, 0, 1) ** 1.1
    top = 1.0 - 0.12 * np.clip((0.10 - yy / H) / 0.10, 0, 1)
    m = np.clip(vig * bottom * top * 255, 0, 255).astype(np.uint8)
    return cv2.merge([m, m, m])


def blend(fr, img, x, y, alpha=1.0):
    """alpha-composite an RGBA PIL image onto the uint8 RGB frame at (x, y)."""
    a = np.asarray(img)
    h, w = a.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x0 >= x1 or y0 >= y1:
        return
    sub = a[y0 - y:y1 - y, x0 - x:x1 - x]
    al = (sub[..., 3:4].astype(np.float32) / 255.0) * alpha
    reg = fr[y0:y1, x0:x1].astype(np.float32)
    fr[y0:y1, x0:x1] = (reg * (1 - al) + sub[..., :3].astype(np.float32) * al).astype(np.uint8)


# ---------------------------------------------------------------- scene context
class Ctx:
    MEM, CALL = {}, [None, 0]

    def __init__(self, spec, key, u, t, talking, frame_idx):
        self.spec, self.key, self.u, self.t, self.talking, self.fi = spec, key, u, t, talking, frame_idx
        self.img = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))

    def pop(self, t0, dur=0.28):
        return ease_back((self.u - t0) / dur) if self.u >= t0 else 0.0

    def put(self, im, cx, cy, s=1.0, rot=0.0, alpha=1.0):
        if s <= 0.01 or alpha <= 0.01:
            return
        if s != 1.0 or rot:
            im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
            if rot:
                im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
        if alpha < 1.0:
            a = im.getchannel("A").point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
        self.img.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

    def text(self, t, cx, cy, size=64, fill=WHITE, s=1.0, stroke=8, max_w=900):
        self.put(P.text(t, size, fill, stroke, INK, max_w), cx, cy, s)

    def vito(self, x, y, pose="talk", mood="smile", flip=False, height=380, talk=True):
        if Ctx.CALL[0] != (self.key, self.u):
            Ctx.CALL[0], Ctx.CALL[1] = (self.key, self.u), 0
        else:
            Ctx.CALL[1] += 1
        mk = (self.key, Ctx.CALL[1])
        m = Ctx.MEM.get(mk)
        if m is None or self.u < m[3] - 1e-6:
            m = [pose, pose, -9.0, self.u]
        elif pose != m[1]:
            m = [m[1], pose, self.u, self.u]
        m[3] = self.u
        Ctx.MEM[mk] = m
        since = self.u - m[2]
        k = min(1.0, max(0.0, since / 0.24))
        prev = m[0] if k < 1.0 else None
        n = int(self.t / 2.9)
        tb = self.t - n * 2.9 - ((n * 37) % 10) * 0.11
        blink = 0.0 <= tb < 0.12
        open_m = bool(talk and self.talking and mood != "shock")
        tail = float(round(7.0 * math.sin(2 * math.pi * 0.8 * self.t - 0.9)))
        fig = vito5.figure(pose, mood, open_m, blink, int(height), bool(flip), prev, round(k * 12) / 12, tail)
        bob = 5 * math.sin(self.t * 5.0)
        # anchor: point between the shoes = (159.5, 401) sheet units in a 320 x 350 canvas starting at y 70
        sc = fig.width / 320.0
        ax = (320 - 159.5) * sc if flip else 159.5 * sc
        self.img.alpha_composite(fig, (int(x - ax), int(y - (401 - 70) * sc + bob)))


# ---------------------------------------------------------------- captions, title, source
@functools.lru_cache(maxsize=128)
def caption_img(t, punch):
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    size, maxw = 76, 960
    words = t.split()
    while True:
        f = P.font(size)
        lines, cur = [], ""
        for w in words:
            test = (cur + " " + w).strip()
            if probe.textlength(test, font=f) <= maxw:
                cur = test
            else:
                lines.append(cur); cur = w
        lines.append(cur)
        if len(lines) <= 2 or size <= 52:
            break
        size -= 4
    stroke = 9
    lh = int(size * 1.18)
    im = Image.new("RGBA", (W, lh * len(lines) + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, ln in enumerate(lines):
        d.text((W / 2, 14 + lh * i + lh / 2), ln, font=f, anchor="mm", fill=YELLOW if punch else WHITE,
               stroke_width=stroke, stroke_fill=(10, 6, 24))
    return im


@functools.lru_cache(maxsize=8)
def title_img(l1, l2, accent):
    a = P.text(l1, 92, WHITE, 11, INK, 980)
    b = P.text(l2, 92, accent, 11, INK, 980)
    im = Image.new("RGBA", (W, a.height + b.height + 10), (0, 0, 0, 0))
    im.alpha_composite(a, ((W - a.width) // 2, 0))
    im.alpha_composite(b, ((W - b.width) // 2, a.height + 4))
    return im


@functools.lru_cache(maxsize=4)
def source_img(t):
    f = P.font(30)
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    tw = probe.textlength(t, font=f)
    while tw > 960 and f.size > 20:
        f = P.font(f.size - 2); tw = probe.textlength(t, font=f)
    w, h = int(tw + 44), 52
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=h // 2, fill=(20, 12, 40, 170))
    d.text((w / 2, h / 2 + 1), t, font=f, fill=(236, 232, 255), anchor="mm")
    return im


# ---------------------------------------------------------------- audio
SFX_DIR = "/home/claude/v5/sfx_lib/sfx"
# CC0 sound effects from Openverse (Freesound), picked by looking at waveform and spectrogram (sfx_sheet.py)
SFX_LIB = {'whoosh': 'whoosh/f1dc6045-7965-41de-87f8-4731d2583fd2.wav', 'swipe': 'whoosh/b7ae7822-8ec5-4a82-b6f8-d539b51caa61.wav', 'pop': 'pop/784e2334-bc3b-4a35-9c27-36906e632560.wav', 'ding': 'ding/8e30b688-e42b-4e26-9202-96541ed81972.wav', 'cash': 'cash/4999927c-74ba-46db-96ba-5b023c5f50a1.wav', 'coin': 'coin/ef74b76b-805f-46d1-9683-a457a99b5da5.wav', 'wrong': 'wrong/85ada84a-2535-4fe5-8227-da677d22b231.wav', 'correct': 'correct/59594111-13c9-44c0-b440-622f0a64300e.wav', 'boing': 'boing/52bfa506-9f51-4a6d-aa37-8425731d8351.wav', 'click': 'click/d3ab488b-dee1-4c40-89ab-67837664b616.wav', 'paper': 'paper/72646164-3012-44d3-82e5-7a4eff094811.wav', 'trash': 'trash/e585ebbb-28be-495f-b675-5932e8ffd79c.wav', 'tick': 'tick/df939781-adb5-4a90-9bd7-a4e377bb3a90.wav', 'riser': 'riser/96a9062b-be8d-42ae-aacc-f64d3a34294a.wav'}


def sfx(name):
    import functools  # noqa: F401
    if name not in _SFX_CACHE:
        path = (os.path.join(SFX_DIR, SFX_LIB[name]) if name in SFX_LIB
                else os.path.join("/home/claude/v5/sfx_medieval/out", name + ".wav"))   # earshot set (medieval)
        x, sr = sf.read(path, dtype="float32")
        if x.ndim > 1:
            x = x.mean(1)
        if sr != SR:
            import librosa
            x = librosa.resample(x, orig_sr=sr, target_sr=SR)
        _SFX_CACHE[name] = x.astype(np.float32)
    return _SFX_CACHE[name]


_SFX_CACHE = {}


CUT_LEAD = 0.15      # s: a new beat's picture arrives this long before its first word, with the whoosh's peak on it
SFX_PEAK = {"whoosh": 0.07, "swipe": 0.059}   # s from the start of the file to its loudest point (sfx_sheet.py)


def cut_time(b, i):
    return b["t0"] - (CUT_LEAD if i > 0 else 0.0)


def film_end(timing):
    """end of the film: 0.3 s after the voice, and the last caption line on screen at least 2.05 s."""
    last = timing["beats"][-1]["pieces"][-1]["t0"]
    end = max(timing["duration"] + 0.3, last + 2.05)
    try:                                         # the text layer may cut the last line later than the script did:
        from hf5 import last_group_t0             # its last group still gets 1.4 s (a long silent tail loses the
        end = max(end, last_group_t0(timing) - 0.06 + 1.4)   # loop; 25-30 s on average)
    except Exception:  # noqa: BLE001
        pass
    return round(end, 3)


def mix(spec, work, timing):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import audio_assets as A
    import sfx as S
    v, _ = sf.read(os.path.join(work, "voice.wav"), dtype="float32")
    n = int(film_end(timing) * SR) + 1
    med = spec.get("theme") == "medievale"
    if med:                                      # original lute, drone and frame drum, with a quiet fire
        import medieval as MV
        m = MV.music(n / SR + 0.5, bpm=spec.get("bpm", 72))[:n]
        m = np.pad(m, (0, max(0, n - len(m))))
    else:
        m = A.music(bars=16, bpm=spec.get("bpm", 112))
        reps = int(np.ceil(n / len(m))) + 1
        m = np.tile(m, reps)[:n].astype(np.float32)
    env = np.abs(np.pad(v, (0, n - len(v))))
    k = int(0.01 * SR)
    env = np.convolve(env, np.ones(k) / k, mode="same")
    rel = int(0.25 * SR)                         # slow release
    env = np.maximum.accumulate(env[::-1].reshape(-1)[::-1]) * 0 + np.convolve(env, np.ones(rel) / rel, mode="same")
    envn = np.clip(env / (np.percentile(env[env > 1e-4], 95) + 1e-9), 0, 1)
    music = m * spec.get("music_gain", 0.16 if med else 0.10) * (1 - spec.get("duck", 0.7 if med else 0.85) * envn ** 0.7)
    out = np.pad(v, (0, n - len(v))) + music
    fx = np.zeros(n, np.float32)

    def add(sig, t, g):
        s = int(t * SR)
        if s >= n:
            return
        sig = sig[:n - s] * g
        fx[s:s + len(sig)] += sig
    beats = timing["beats"]
    from hf5 import boxed, token_time        # the text layer decides which word is boxed and when it is said
    words = [w for bb in beats for w in bb["words"]]
    custom = {(k, i): (off, name, g) for k, i, off, name, g in spec.get("sfx", [])}
    for i, b in enumerate(beats):
        if i > 0:                                # transition: the whoosh peaks on the cut and is gone by the voice
            name = ("whoosh_low" if med else ("whoosh" if i % 2 else "swipe"))
            w = sfx(name).copy()
            pk_ = SFX_PEAK.get(name, float(np.argmax(np.abs(w)) / SR))
            t_start = cut_time(b, i) - pk_
            keep = int((b["t0"] - 0.03 - t_start) * SR)          # fade the tail out before the first syllable
            fade = int(0.10 * SR)
            if keep < len(w):
                k0 = max(0, keep - fade)
                w[k0:keep] *= np.linspace(1.0, 0.0, keep - k0, dtype=np.float32)
                w[keep:] = 0.0
            add(w, max(0, t_start), 0.16 if med else 0.32)
        for j, p in enumerate(b["pieces"]):
            if (b["key"], j) in custom:
                off, name, g = custom[(b["key"], j)]
                add(sfx(name), p["t0"] + off, g)
            elif p["punch"]:                     # on the word that gets the yellow box, when it is said
                toks, times = token_time(p, words)
                bx = boxed(toks, True)
                k = bx.index(True) if True in bx else len(toks) - 1
                snd = "timpani" if med else ("ding" if any(ch.isdigit() for ch in p["cap"]) else "pop")
                add(sfx(snd), max(p["t0"], times[k] - 0.02), 0.30 if med else 0.34)
    out = out + fx
    pre = os.path.join(work, "mix_pre.wav")
    sf.write(pre, out / max(1.0, np.abs(out).max() * 1.05), SR)

    def measure(af):
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", pre, "-af", af + "loudnorm=I=-14:TP=-2.0:LRA=11:print_format=json",
                            "-f", "null", "-"], capture_output=True, text=True).stderr
        return json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    js = measure("")
    gain = -14.0 - float(js["input_i"])
    lim = ""
    if float(js["input_tp"]) + gain > -2.5:      # peaks would pass -1.5 dBTP: lookahead limiter first (delay compensated)
        lim_db = -3.0 - gain
        lim = f"alimiter=limit={max(0.0625, 10 ** (lim_db / 20)):.4f}:attack=3:release=60:level=false:latency=true,"
        js = measure(lim)
    af = (lim + f"loudnorm=I=-14:TP=-2.0:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
          f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    dst = os.path.join(work, "mix.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pre, "-af", af, "-ar", str(SR), dst], check=True)
    return dst


def loudness(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    tail = r[r.rindex("Summary:"):]
    I = float(tail.split("I:")[1].split("LUFS")[0]); TP = float(tail.split("Peak:")[1].split("dBFS")[0])
    return I, TP


# ---------------------------------------------------------------- frames
def load_spec(path):
    sp = importlib.util.spec_from_file_location("spec", path)
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m


def frame_at(mod, S, timing, A, t, rms, thr, fi, text=True):
    beats = timing["beats"]
    bi = 0
    for i, b in enumerate(beats):
        if cut_time(b, i) - 0.02 <= t:
            bi = i
    b = beats[bi]
    ue = t - cut_time(b, bi)                     # time since the cut (entrance animation)
    u = max(0.0, t - b["t0"])
    prog = min(1.0, u / max(0.5, b["t1"] - b["t0"]))
    if S.get("story"):                           # full-screen illustrations, one per beat, with a slow camera move
        moves = list(CAM)
        def pic(i, pr):
            bb_ = beats[i]
            mv = S.get("cam", {}).get(bb_["key"], moves[i % len(moves)])
            return story_frame(A.get(bb_["key"], A["_default"]), mv, pr)
        p_cut = cut_time(b, bi)
        span = max(0.5, (beats[bi + 1]["t0"] if bi + 1 < len(beats) else b["t1"] + 1.0) - p_cut)
        fr = pic(bi, min(1.0, max(0.0, (t - p_cut) / span)))
        xf = S.get("xfade", 0.32)
        if bi > 0 and t - p_cut < xf:
            prev = pic(bi - 1, 1.0)
            k = (t - p_cut) / xf
            fr = cv2.addWeighted(prev, 1 - k, fr, k, 0)
    else:
        if isinstance(A, dict):                  # story series: each beat has its own place
            A = A.get(b["key"], A["_default"])
        fr = set_frame(A, t, bi, prog)
    cv2.multiply(fr, polish_mask(), dst=fr, scale=1 / 255)
    if S.get("theme") == "medievale":
        import medieval as MV
        MV.grade(fr, t, flicker=S.get("flicker", 0.03))
    talking = rms[min(fi, len(rms) - 1)] > thr and (fi % 3 != 2)
    ctx = Ctx(S, b["key"], u, t, talking, fi)
    ctx.p = [p["t0"] - b["t0"] for p in b["pieces"]]
    ctx.dur = b["t1"] - b["t0"]
    ctx.bi = bi
    mod.scene(b["key"], u, ctx)
    sc = ctx.img
    if bi > 0 and ue < 0.24:                     # entrance of a new beat
        s = 0.93 + 0.07 * ease_back(max(0.0, ue) / 0.22)
        al = max(0.0, min(1.0, ue / 0.07))
        sc2 = sc.resize((int(SW * s), int(SH * s)), Image.BILINEAR)
        tmp = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
        tmp.alpha_composite(sc2, ((SW - sc2.width) // 2, (SH - sc2.height) // 2))
        sc = tmp
        if al < 1:
            sc.putalpha(sc.getchannel("A").point(lambda v: int(v * al)))
    if SCENE_S != 1.0:
        sc = sc.resize((int(SW * SCENE_S), int(SH * SCENE_S)), Image.BILINEAR)
    sw, sh = sc.size
    bb = sc.getbbox()
    if bb:                                       # soft dark halo behind the scene, computed at quarter size
        x0, y0 = max(0, bb[0] - 40), max(0, bb[1] - 40)
        x1, y1 = min(sw, bb[2] + 40), min(sh, bb[3] + 40)
        a = np.asarray(sc.getchannel("A"))[y0:y1, x0:x1]
        q = cv2.resize(a, ((x1 - x0) // 4 + 1, (y1 - y0) // 4 + 1), interpolation=cv2.INTER_AREA)
        q = cv2.GaussianBlur(q, (0, 0), 4)
        halo = cv2.resize(q, (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR)
        keep = cv2.merge([255 - (halo.astype(np.uint16) * 102 // 255).astype(np.uint8)] * 3)
        ys, xs = slice(SCENE_Y + y0, SCENE_Y + y1), slice(SCENE_X + x0, SCENE_X + x1)
        fr[ys, xs] = cv2.multiply(fr[ys, xs], keep, scale=1 / 255)
        crop = sc.crop((bb[0], bb[1], bb[2], bb[3]))
        blend(fr, crop, SCENE_X + bb[0], SCENE_Y + bb[1])
    if not text:
        return fr
    # title on the hook
    hook = beats[0]
    if t < hook["t1"] + 0.25:
        al = 1.0 if t < hook["t1"] else 1 - (t - hook["t1"]) / 0.25
        ti = title_img(S["title"][0], S["title"][1], hex2rgb(S.get("accent", "#FFD23F")))
        blend(fr, ti, 0, TITLE_Y, al)
    # source pill
    si = source_img(S["src"])
    blend(fr, si, (W - si.width) // 2, PILL_Y - si.height // 2)
    # caption piece
    cur = beats[0]["pieces"][0]                  # the first caption is on screen from the first frame
    for bb in beats:
        for p in bb["pieces"]:
            if p["t0"] - 0.06 <= t:
                cur = p
    if cur is not None:
        ci = caption_img(cur["cap"], cur["punch"])
        k = (t - cur["t0"] + 0.06) / 0.12
        if k < 1 and cur is not beats[0]["pieces"][0]:
            s = 0.86 + 0.14 * ease_back(k)
            ci = ci.resize((int(ci.width * s), int(ci.height * s)), Image.BILINEAR)
        blend(fr, ci, (W - ci.width) // 2, CAP_Y - ci.height // 2)
    return fr


def render(spec_path, test=None, audio_only=False, base=False):
    mod = load_spec(spec_path)
    S = mod.SPEC
    work = S["work"]
    timing = json.load(open(os.path.join(work, "timing.json")))
    pal = S.get("tint", ("#2a1d5c", "#0e0a24"))
    sharp = bool(S.get("story"))
    A = set_image(S["set"], hex2rgb(pal[0]), hex2rgb(pal[1]), sharp)
    if S.get("sets"):                            # {beat key: background image} for stories
        A = {"_default": A, **{k: set_image(p, hex2rgb(pal[0]), hex2rgb(pal[1]), sharp) for k, p in S["sets"].items()}}
    v, _ = sf.read(os.path.join(work, "voice.wav"), dtype="float32")
    hop = SR // FPS
    rms = np.array([np.sqrt(np.mean(v[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(len(v) // hop + 1)])
    thr = 0.30 * np.percentile(rms[rms > 1e-4], 90)
    if test:
        tdir = os.path.join(work, "test")
        os.makedirs(tdir, exist_ok=True)
        for old in os.listdir(tdir):
            if old.startswith("t_") and old.endswith(".png"):
                os.remove(os.path.join(tdir, old))
        outs = []
        for t in test:
            fi = int(t * FPS)
            fr = frame_at(mod, S, timing, A, t, rms, thr, fi, text=not base)
            p = os.path.join(work, "test", f"t_{t:05.2f}.png"); Image.fromarray(fr).save(p); outs.append(p)
        return outs
    audio = mix(S, work, timing)
    if audio_only:
        return audio
    dur = film_end(timing)
    nfr = int(dur * FPS)
    if base:                                    # picture only, for the HyperFrames composition (hf5.py)
        out = os.path.join(work, "base.mp4")
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
               "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
               "-movflags", "+faststart", out + ".part.mp4"]
    else:
        os.makedirs(S["out_dir"], exist_ok=True)
        out = os.path.join(S["out_dir"], S["file"] + ".mp4")
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
               "-i", "-", "-i", audio, "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out + ".part.mp4"]
    tmp = out + ".part.mp4"
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    Ctx.MEM.clear()
    for fi in range(nfr):
        pr.stdin.write(frame_at(mod, S, timing, A, fi / FPS, rms, thr, fi, text=not base).tobytes())
    pr.stdin.close(); pr.wait()
    if pr.returncode == 0:
        os.replace(tmp, out)
    if base:
        print(f"{out}: {nfr / FPS:.2f} s (solo immagine)")
        return out
    I, TP = loudness(out)
    print(f"{out}: {nfr / FPS:.2f} s, {I:.1f} LUFS, picco {TP:.1f} dBTP")
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    spec = a[0]
    if "--test" in a:
        ts = [float(x) for x in a[a.index("--test") + 1].split(",")]
        print("\n".join(render(spec, test=ts)))
    else:
        render(spec, audio_only="--audio-only" in a, base="--base" in a)
