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



# ---------------------------------------------------------------- story shots (24/12/2026)
# A shot is one picture with a camera going from one framing to another. A framing is (fx, fy, Z): the point of the
# picture (0-1) put in the middle of the frame, and the zoom (1 = the whole 9:16 picture fills the frame). Shots start
# on the voice's phrases: on the same picture the camera glides to who or what is named; a new picture cross-fades in.
# Pictures are read at 3x (Real-ESRGAN, upscale5.py) and kept at a few sizes so close-ups stay sharp.
LEVELS = (1.15, 1.6, 2.2, 3.0)
SHOT_GLIDE = 0.55


@functools.lru_cache(maxsize=40)
def pic_level(path, L):
    im = cv2.imread(path, cv2.IMREAD_COLOR)[:, :, ::-1]
    h, w = im.shape[:2]
    c = max(W / w, H / h) * L
    size = (int(round(w * c)), int(round(h * c)))
    return np.ascontiguousarray(cv2.resize(im, size, interpolation=cv2.INTER_AREA if c < 1 else cv2.INTER_CUBIC))


def cam_geom(path, f):
    """level picture, warp scale and clamped centre (picture px) for the framing f = (fx, fy, Z)"""
    fx, fy, Z = f
    L = next((lv for lv in LEVELS if lv >= Z / 1.15), LEVELS[-1])
    A = pic_level(path, L)
    k = Z / L
    Ah, Aw = A.shape[:2]
    hw, hh = W / (2 * k), H / (2 * k)
    ax = min(max(fx * Aw, hw), Aw - hw) if Aw > 2 * hw else Aw / 2
    ay = min(max(fy * Ah, hh), Ah - hh) if Ah > 2 * hh else Ah / 2
    return A, k, ax, ay


def cam_frame(path, f):
    A, k, ax, ay = cam_geom(path, f)
    M = np.float32([[k, 0, W / 2 - k * ax], [0, k, H / 2 - k * ay]])
    return cv2.warpAffine(A, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def cam_point(path, f, px, py):
    """where the picture point (px, py) (0-1) is on the frame"""
    A, k, ax, ay = cam_geom(path, f)
    return W / 2 + k * (px * A.shape[1] - ax), H / 2 + k * (py * A.shape[0] - ay)


def smooth(k):
    k = min(1.0, max(0.0, k))
    return k * k * (3 - 2 * k)


def lerp_f(a, b, e):
    return (a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e, a[2] * (b[2] / a[2]) ** e)


def story_shots(S, timing):
    if "_shots" in S:
        return S["_shots"]
    beats, out = timing["beats"], []
    for i, b in enumerate(beats):
        for sh in S["shots"][b["key"]]:
            pi, pic, f0, f1 = sh[:4]
            t = 0.0 if (i == 0 and pi == 0) else (cut_time(b, i) if pi == 0 else b["pieces"][pi]["t0"] - 0.10)
            out.append(dict(t=t, pic=pic or out[-1]["pic"], f0=f0, f1=f1, x=sh[4] if len(sh) > 4 else {}))
    end = film_end(timing)
    for j, sh in enumerate(out):
        sh["t1"] = out[j + 1]["t"] if j + 1 < len(out) else end
    S["_shots"] = out
    return out


def shot_cam(sh, t):
    return lerp_f(sh["f0"], sh["f1"], smooth((t - sh["t"]) / max(0.5, sh["t1"] - sh["t"])))


def shot_pic(S, sh, f, t):
    """the shot's picture at the framing f; with x["puzzle"] the torn photo that comes together or flies apart"""
    path = S["pics"][sh["pic"]]
    pz = sh["x"].get("puzzle")
    if not pz:
        return cam_frame(path, f)
    from puzzle import ricompone
    if pz["mode"] == "turn":                                                     # from pz["front"] (mirrored) to this pic
        return ricompone.turn(f, t - sh["t"], pz,
                              lambda ff: cam_frame(S["pics"][pz["front"]], (1 - ff[0], ff[1], ff[2])), lambda ff: cam_frame(path, ff))
    if pz["mode"] in ("flip2", "dissolve"):                                      # any print that turns / melts into this pic
        return getattr(ricompone, pz["mode"])(f, t - sh["t"], pz, lambda ff: cam_frame(S["pics"][pz["front"]], ff),
                                              lambda ff: cam_frame(path, ff))
    if pz["mode"] == "flip":                                                     # from the front (pz["front"]) to this pic
        return ricompone.flip(f, t - sh["t"], pz, lambda ff: cam_frame(S["pics"][pz["front"]], ff),
                              lambda ff: cam_frame(path, ff))
    return ricompone.frame(f, t - sh["t"], pz, lambda ff: cam_frame(path, ff))


def shots_frame(S, timing, t):
    shots = story_shots(S, timing)
    j = max([i for i, sh in enumerate(shots) if sh["t"] <= t] or [0])
    sh = shots[j]
    f = shot_cam(sh, t)
    prev = shots[j - 1] if j > 0 else None
    since = t - sh["t"]
    glide = S.get("glide", SHOT_GLIDE)
    cut = sh["x"].get("cut", False)                                              # same picture, but no glide into it
    if prev is not None and prev["pic"] == sh["pic"] and not cut and since < glide:          # glide to the new framing
        f = lerp_f(shot_cam(prev, sh["t"]), f, smooth(since / glide))
    fr = shot_pic(S, sh, f, t)
    xf = S.get("xfade", 0.30)
    if prev is not None and (prev["pic"] != sh["pic"] or cut) and since < xf:   # a new picture cross-fades in
        old = shot_pic(S, prev, shot_cam(prev, sh["t"]), sh["t"])
        fr = cv2.addWeighted(old, 1 - since / xf, fr, since / xf, 0)
    return fr, sh, f


@functools.lru_cache(maxsize=2)
def glint_sprite(n=257):
    y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j].astype(np.float32)
    u, v = (x + y) * 0.7071, (x - y) * 0.7071
    r = np.sqrt(x * x + y * y)
    i = (np.exp(-np.abs(y) / 0.02) * np.exp(-np.abs(x) / 0.42) + np.exp(-np.abs(x) / 0.02) * np.exp(-np.abs(y) / 0.42)
         + 0.4 * (np.exp(-np.abs(u) / 0.015) * np.exp(-np.abs(v) / 0.16)
                  + np.exp(-np.abs(v) / 0.015) * np.exp(-np.abs(u) / 0.16))
         + np.exp(-(r / 0.10) ** 2) + 0.55 * np.exp(-(r / 0.30) ** 2) + 0.25 * np.exp(-(r / 0.70) ** 2))
    i = np.clip(i, 0, 1.6) / 1.6
    return (i[..., None] * np.array([255, 238, 180], np.float32)).astype(np.uint8)


def draw_glint(fr, X, Y, size, a, rot=0.0):
    """a gold glint added to the frame (light adds, so it never darkens what is under it)"""
    sp = glint_sprite()
    n = sp.shape[0]
    s = int(size) + 2
    M = cv2.getRotationMatrix2D((n / 2, n / 2), rot, size / n)
    M[0, 2] += s / 2 - n / 2
    M[1, 2] += s / 2 - n / 2
    g = cv2.warpAffine(sp, M, (s, s), flags=cv2.INTER_LINEAR)
    if a < 1:
        g = cv2.convertScaleAbs(g, alpha=a)
    x0, y0 = int(X - s / 2), int(Y - s / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + s), min(H, y0 + s)
    if xa < xb and ya < yb:
        fr[ya:yb, xa:xb] = cv2.add(fr[ya:yb, xa:xb], g[ya - y0:yb - y0, xa - x0:xb - x0])


MARK_RED, MARK_LIGHT = (232, 46, 40), (255, 238, 186)


def _blend_layer(fr, draw, alpha):
    """draws on a copy and blends it in (cv2 has no per-shape alpha)"""
    if alpha <= 0:
        return
    lay = fr.copy()
    draw(lay)
    cv2.addWeighted(lay, alpha, fr, 1 - alpha, 0, dst=fr)


def draw_marks(S, sh, f, fr, u):
    """«investigation» marks on a story shot (25/12/2026, puntata 2): rings around faces and a dashed line that draws
    itself from one face to another. Picture coordinates, so they follow the camera. Each mark:
      ("ring", px, py, r, colour, t_on)                    r = radius as a fraction of the picture width
      ("line", px1, py1, px2, py2, colour, t_on, dur)      draws from 1 to 2 in dur seconds, then a small dot at 2
      ("under", px1, py1, px2, py2, colour, t_on, dur)     a solid pen stroke under a word
    t_on is in seconds from the start of the shot; a negative t_on means «already there»."""
    path = S["pics"][sh["pic"]]
    for m in sh["x"].get("marks", ()):
        if m[0] == "ring":
            _, px, py, r, col, t_on = m
            k = smooth((u - t_on) / 0.22) if t_on >= 0 else 1.0
            if k <= 0:
                continue
            X, Y = cam_point(path, f, px, py)
            X2, _ = cam_point(path, f, px + r, py)
            R = abs(X2 - X) * (1.0 + 0.35 * (1 - k))
            c = (int(X * 16), int(Y * 16))
            rr = int(R * 16)

            def ring(lay, c=c, rr=rr, col=col):
                cv2.circle(lay, c, rr, (10, 10, 12), 15, cv2.LINE_AA, 4)
                cv2.circle(lay, c, rr, col, 8, cv2.LINE_AA, 4)
            _blend_layer(fr, ring, k)
        elif m[0] == "under":                                                    # a pen stroke under a word (28/12/2026)
            _, px1, py1, px2, py2, col, t_on, dur = m
            e = smooth((u - t_on) / dur) if t_on >= 0 else 1.0
            if e <= 0:
                continue
            A, B = np.float32(cam_point(path, f, px1, py1)), np.float32(cam_point(path, f, px2, py2))
            n = 24
            k = np.linspace(0, e, n)[:, None]
            pts = A * (1 - k) + B * k
            pts[:, 1] += 0.010 * np.linalg.norm(B - A) * np.sin(np.linspace(0, e, n) * math.pi)      # slightly bowed
            pts = [np.int32(pts * 16)]

            def under(lay, pts=pts, col=col):
                cv2.polylines(lay, pts, False, (10, 10, 12), 16, cv2.LINE_AA, 4)
                cv2.polylines(lay, pts, False, col, 9, cv2.LINE_AA, 4)
            _blend_layer(fr, under, 1.0)
        elif m[0] == "line":
            _, px1, py1, px2, py2, col, t_on, dur = m
            e = smooth((u - t_on) / dur) if t_on >= 0 else 1.0
            if e <= 0:
                continue
            X1, Y1 = cam_point(path, f, px1, py1)
            X2, Y2 = cam_point(path, f, px2, py2)
            L = math.hypot(X2 - X1, Y2 - Y1)
            if L < 1:
                continue
            ux, uy = (X2 - X1) / L, (Y2 - Y1) / L
            pad = 0.0
            for mm in sh["x"].get("marks", ()):           # start and end outside the rings
                if mm[0] == "ring":
                    RX, RY = cam_point(path, f, mm[1], mm[2])
                    RR = abs(cam_point(path, f, mm[1] + mm[3], mm[2])[0] - RX)
                    if math.hypot(RX - X1, RY - Y1) < 2:
                        X1, Y1 = X1 + ux * (RR + 10), Y1 + uy * (RR + 10)
                    if math.hypot(RX - X2, RY - Y2) < 2:
                        pad = RR + 10
            L = math.hypot(X2 - X1, Y2 - Y1) - pad
            if L <= 0:
                continue
            seg, gap = 26.0, 16.0
            drawn = L * e

            def line(lay, X1=X1, Y1=Y1, ux=ux, uy=uy, drawn=drawn, col=col):
                d = 0.0
                while d < drawn:
                    a, b = d, min(d + seg, drawn)
                    p1 = (int((X1 + ux * a) * 16), int((Y1 + uy * a) * 16))
                    p2 = (int((X1 + ux * b) * 16), int((Y1 + uy * b) * 16))
                    cv2.line(lay, p1, p2, (10, 10, 12), 14, cv2.LINE_AA, 4)
                    cv2.line(lay, p1, p2, col, 7, cv2.LINE_AA, 4)
                    d += seg + gap
                if drawn >= L - 1:                       # arrived: a small arrow head
                    tip = (X1 + ux * L, Y1 + uy * L)
                    for sgn in (1, -1):
                        bx = tip[0] - ux * 30 + sgn * uy * 18
                        by = tip[1] - uy * 30 - sgn * ux * 18
                        cv2.line(lay, (int(tip[0] * 16), int(tip[1] * 16)), (int(bx * 16), int(by * 16)),
                                 (10, 10, 12), 14, cv2.LINE_AA, 4)
                        cv2.line(lay, (int(tip[0] * 16), int(tip[1] * 16)), (int(bx * 16), int(by * 16)),
                                 col, 7, cv2.LINE_AA, 4)
            _blend_layer(fr, line, min(1.0, 0.25 + e))


def shot_fx(S, sh, f, fr, t):
    x, u = sh["x"], t - sh["t"]
    if x.get("desat"):                           # «impallidisce»: the colour drains out (desat0: already drained)
        k0 = x.get("desat0", 0.0)
        k = k0 + (x["desat"] - k0) * smooth((u - x.get("desat_on", 0.0)) / 0.5)
        g = cv2.cvtColor(cv2.cvtColor(fr, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB)
        g = cv2.add(g, np.full_like(g, 14))
        cv2.addWeighted(fr, 1 - k, g, k, 0, dst=fr)
    if x.get("glint"):
        px, py, size = x["glint"]
        a = smooth((u - 0.10) / 0.25)
        if a > 0:
            X, Y = cam_point(S["pics"][sh["pic"]], f, px, py)
            tw = 0.85 + 0.15 * math.sin(2 * math.pi * 3.1 * t)
            draw_glint(fr, X, Y, size * (0.55 + 0.45 * a) * tw, a, rot=25 * t)
    if x.get("marks"):                           # drawn last: the marks keep their colour on a drained picture
        draw_marks(S, sh, f, fr, u)
    if x.get("dim"):                             # 26/12/2026 series end card: the picture darkens under it
        k0 = x.get("dim0", 0.0)
        k = k0 + (x["dim"] - k0) * smooth(u / 0.45)
        if k > 0:
            cv2.addWeighted(fr, 1.0 - k, fr, 0.0, 0, dst=fr)
    for path, cx, cy, t_on, pop in x.get("cards", []):     # (png, centre x, centre y, start s, pop): t_on < 0 = on
        draw_card(fr, path, cx, cy, 99.0 if t_on < 0 else u - t_on, pop)


@functools.lru_cache(maxsize=8)
def card_img(path):
    return Image.open(path).convert("RGBA")


def draw_card(fr, path, cx, cy, v, pop=False):
    """a piece of the end card (outro_card.py): it fades in rising 28 px, or pops in (the follow button)"""
    if v < 0:
        return
    im = card_img(path)
    dy = 0
    if pop:
        s = 0.80 + 0.20 * ease_back(v / 0.30)
        al = smooth(v / 0.10)
        if abs(s - 1.0) > 1e-3:
            im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
    else:
        al = smooth(v / 0.40)
        dy = int(round(28 * (1 - ease_out(v / 0.40))))
    blend(fr, im, int(cx - im.width / 2), int(cy - im.height / 2 + dy), al)


@functools.lru_cache(maxsize=24)
def cutout_img(path, h):
    """a cut-out figure (RGBA PNG; feet from anchors.json next to it) at height h, with its soft shadow"""
    im = Image.open(path).convert("RGBA")
    k = h / im.height
    anc = json.load(open(os.path.join(os.path.dirname(path), "anchors.json"))).get(os.path.basename(path)[:-4], {})
    fx = anc.get("feet_x", im.width / 2) * k
    im = im.resize((max(1, round(im.width * k)), h), Image.LANCZOS)
    pad = max(8, h // 16)
    q = cv2.copyMakeBorder(np.asarray(im.getchannel("A")), pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
    q = cv2.GaussianBlur(q, (0, 0), h / 40)
    return im, fx, q, pad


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
        self.over = []                           # cut-out figures drawn straight on the frame (frame pixels)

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

    def cutout(self, path, x, y, height, alpha=1.0, shadow=True):
        """a cut-out figure (Gemini's Vito poses) on the frame, feet at (x, y) frame pixels: no rescaling of the
        scene layer, so it stays sharp"""
        im, fx, q, pad = cutout_img(path, max(8, int(round(height))))
        self.over.append((im, int(round(x - fx)), int(round(y - im.height)), alpha, q if shadow else None, pad))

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
        end = max(end, last_group_t0(timing) - 0.06 + timing.get("last_hold", 1.4))  # loop; 25-30 s on average;
                                                  # a story's closing line may ask for 2 s: spec last_hold)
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
    mod = spec.get("theme") == "moderno"

    def at(ref):                                 # (beat key, piece, offset s) -> time on the film
        if not ref:
            return None
        k_, j_, off_ = ref
        for bb in timing["beats"]:
            if bb["key"] == k_:
                return bb["pieces"][j_]["t0"] + off_
        return None
    if med:                                      # original lute, drone and frame drum, with a quiet fire
        import medieval as MV
        m = MV.music(n / SR + 0.5, bpm=spec.get("bpm", 72))[:n]
        m = np.pad(m, (0, max(0, n - len(m))))
    elif mod:                                    # 25/12/2026 story series: original suspense score (suspense.py)
        import suspense as SU
        m = SU.music(n / SR + 0.1, SR, hb_start=at(spec.get("heartbeat_at")), stop_at=at(spec.get("music_stop")))[:n]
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
    custom = {}                                  # (beat, piece) -> [(offset, name, gain), ...]: several per piece
    for k, i, off, name, g in spec.get("sfx", []):
        custom.setdefault((k, i), []).append((off, name, g))
    for i, b in enumerate(beats):
        if i > 0 and b["key"] not in spec.get("trans_off", ()):      # transition: the whoosh peaks on the cut and is gone by the voice
            name = spec.get("trans_sfx") or ("whoosh_low" if med else ("whoosh" if i % 2 else "swipe"))
            w = sfx(name).copy()
            pk_ = SFX_PEAK.get(name, float(np.argmax(np.abs(w)) / SR))
            t_start = cut_time(b, i) - pk_
            keep = int((b["t0"] - 0.03 - t_start) * SR)          # fade the tail out before the first syllable
            fade = int(0.10 * SR)
            if keep < len(w):
                k0 = max(0, keep - fade)
                w[k0:keep] *= np.linspace(1.0, 0.0, keep - k0, dtype=np.float32)
                w[keep:] = 0.0
            add(w, max(0, t_start), spec.get("trans_gain", 0.16 if med else 0.32))
        for j, p in enumerate(b["pieces"]):
            if (b["key"], j) in custom:
                for off, name, g in custom[(b["key"], j)]:
                    if off == "punch":           # on the boxed word, when it is said
                        toks, times = token_time(p, words)
                        bx = boxed(toks, True)
                        k = bx.index(True) if True in bx else len(toks) - 1
                        add(sfx(name), max(p["t0"], times[k] - 0.02), g)
                    else:
                        add(sfx(name), p["t0"] + off, g)
            elif p["punch"] and "punch_sfx" in spec and not spec["punch_sfx"]:
                pass                             # this film puts its own accents (custom sfx) instead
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
    shot = None
    if S.get("shots"):                           # story shots: the camera follows the voice (see story_shots)
        fr, shot, fcam = shots_frame(S, timing, t)
    elif S.get("story"):                         # full-screen illustrations, one per beat, with a slow camera move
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
    if shot is not None:
        shot_fx(S, shot, fcam, fr, t)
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
    if bi > 0 and ue < 0.24 and S.get("scene_pop", True):   # entrance of a new beat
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
    for im, ox, oy, al, q, pad in ctx.over:      # cut-out figures, each on its own soft shadow
        if q is not None:
            sx, sy = ox - pad + 6, oy - pad + 9
            hq, wq = q.shape
            xa, ya, xb, yb = max(0, sx), max(0, sy), min(W, sx + wq), min(H, sy + hq)
            if xa < xb and ya < yb:
                sub = q[ya - sy:yb - sy, xa - sx:xb - sx].astype(np.uint16)
                keep = cv2.merge([(255 - sub * int(120 * al) // 255).astype(np.uint8)] * 3)
                fr[ya:yb, xa:xb] = cv2.multiply(fr[ya:yb, xa:xb], keep, scale=1 / 255)
        blend(fr, im, ox, oy, al)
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
