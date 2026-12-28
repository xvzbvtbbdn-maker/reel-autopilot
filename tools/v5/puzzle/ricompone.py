"""La foto strappata che si ricompone (puntata 4, 27/12/2026): i sette pezzi di taglia.py cadono sul tavolo e scivolano al
loro posto quando la voce dice «ricomposta» (mode «join»); con mode «break» la foto intera si strappa di nuovo.
Quando è intera, il fotogramma è quello di cam_frame."""
import functools
import math

import cv2
import numpy as np

W, H = 1080, 1920
NPZ = "/home/claude/v5/puzzle/foto4.npz"
# scattered state, per piece: shift in picture widths (x) and heights (y), rotation in degrees; order = taglia.py's
SCATTER = {0: (0.075, -0.070, 15), 1: (-0.060, -0.085, -13), 2: (0.000, -0.045, 5), 3: (-0.085, -0.010, 17),
           4: (0.085, 0.022, -10), 5: (-0.045, 0.075, 8), 6: (0.080, 0.095, -17)}
ORDER = [5, 3, 1, 6, 0, 4, 2]                          # they slide home one after the other: her face goes last
ZORD = [5, 6, 0, 1, 3, 4, 2]                           # drawing order
GROUP = 0.90                                           # the scattered set is a little smaller, so every piece is on screen


@functools.lru_cache(maxsize=1)
def data():
    d = np.load(NPZ)
    n = int(d["n"])
    P = []
    for i in range(n):
        a = d[f"a{i}"]
        rgb = d[f"rgb{i}"].astype(np.uint16) * a[..., None] // 255              # premultiplied
        pad = 40
        q = np.zeros((a.shape[0] + 2 * pad, a.shape[1] + 2 * pad), np.uint8)
        q[pad:-pad, pad:-pad] = a
        sh = cv2.GaussianBlur(q, (0, 0), 13)
        P.append(dict(rgba=np.dstack([rgb.astype(np.uint8), a]), sh=sh, pad=pad, box=d["box"][i], c=d["c"][i]))
    return d["table"], P, tuple(int(v) for v in d["size"])


def ease(k):
    k = min(1.0, max(0.0, k))
    return k * k * (3 - 2 * k)


def ease_out(k):
    k = min(1.0, max(0.0, k))
    return 1 - (1 - k) ** 3


def _warp(img, M, flags=cv2.INTER_LINEAR):
    return cv2.warpAffine(img, M, (W, H), flags=flags, borderMode=cv2.BORDER_CONSTANT, borderValue=0)


def frame(f, u, cfg, whole):
    """f = framing (x, y, Z); u = seconds from the start of the shot; cfg: t_go (first piece starts), step, dur;
    whole(f) draws the intact picture"""
    brk = cfg.get("mode") == "break"                    # «l'ha strappata»: the whole photo flies apart at t_go
    t_go, step, dur = cfg["t_go"], cfg.get("step", 0.012 if brk else 0.085), cfg.get("dur", 0.42 if brk else 0.50)
    t_end = t_go + step * (len(ORDER) - 1) + dur
    if (brk and u <= t_go) or (not brk and u >= t_end + 0.12):
        return whole(f)
    T, P, (SW, SH) = data()
    fx, fy, Z = f
    kc = Z * W / SW                                    # sprite px -> frame px
    fx = min(max(fx, 0.5 / Z), 1 - 0.5 / Z)
    fy = min(max(fy, 0.5 / Z), 1 - 0.5 / Z)
    ox, oy = W / 2 - kc * fx * SW, H / 2 - kc * fy * SH
    fr = cv2.warpAffine(T, np.float32([[kc, 0, ox], [0, kc, oy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    land = 1.0 if brk else ease_out(u / 0.42)          # they drop on the table at the start
    g_all = 1 - ease_out((u - t_go) / dur) if brk else ease((u - t_go) / (t_end - t_go))
    G = GROUP + (1 - GROUP) * g_all
    gx, gy = 0.50 * SW, 0.505 * SH
    for i in ZORD:
        p = P[i]
        k = (u - t_go - step * ORDER.index(i)) / dur
        k = 1 - ease_out(k) if brk else ease(k)
        dx, dy, rot = SCATTER[i]
        drift = 1 + 0.03 * max(0.0, u - (t_go if brk else 0.0))        # alive while they wait
        s = 1 - k
        X = p["c"][0] + dx * SW * s * drift * (1 + 0.55 * (1 - land))
        Y = p["c"][1] + dy * SH * s * drift * (1 + 0.55 * (1 - land))
        ang = math.radians(rot * s * (1 + 0.6 * (1 - land)))
        sc = G * (1 + 0.16 * (1 - land) + 0.035 * math.sin(math.pi * k))       # lifted a little while it slides
        X, Y = gx + (X - gx) * G, gy + (Y - gy) * G
        c, d = math.cos(ang) * sc * kc, math.sin(ang) * sc * kc
        x0, y0 = p["box"][0] - p["c"][0], p["box"][1] - p["c"][1]               # sprite corner from its centroid
        tx, ty = ox + kc * X, oy + kc * Y
        M = np.float32([[c, -d, tx + c * x0 - d * y0], [d, c, ty + d * x0 + c * y0]])
        lift = 10 + 26 * (1 - land) + 16 * math.sin(math.pi * k)                 # shadow offset
        Ms = M.copy()
        Ms[:, 2] += -p["pad"] * (Ms[:, 0] + Ms[:, 1]) + np.float32([lift * 0.5, lift])
        sh = _warp(p["sh"], Ms)
        im = _warp(p["rgba"], M)
        dark = (sh.astype(np.uint16) * 150 // 255)
        inv = (255 - dark).astype(np.uint8)
        fr = cv2.multiply(fr, cv2.merge([inv, inv, inv]), scale=1 / 255.0)
        a = im[:, :, 3]
        ia = cv2.merge([255 - a] * 3)
        fr = cv2.add(cv2.multiply(fr, ia, scale=1 / 255.0), im[:, :, :3])
    if not brk and u > t_end:                          # the last touch: dissolve into the intact picture
        a = (u - t_end) / 0.12
        fr = cv2.addWeighted(fr, 1 - a, whole(f), a, 0)
    return fr


# --- «Poi l'ho girata»: the photo turns over on its long axis (Gemini's R21 note: front and back share tears and table) -----
FRONT = "/home/claude/assets/sconosciuto/hi/ep04_s1_ricomposta_x.jpg"
BACK = "/home/claude/assets/sconosciuto/hi/ep04_s2_retro_x.jpg"
QF = np.float32([(0.036, 0.146), (0.900, 0.122), (0.964, 0.853), (0.104, 0.880)])       # photo corners: TL, TR, BR, BL
QB = np.float32([(0.040, 0.148), (0.902, 0.124), (0.962, 0.849), (0.102, 0.879)])


@functools.lru_cache(maxsize=2)
def side(path, back):
    """the photo alone (premultiplied RGBA) in sprite pixels: the table is cut away, also inside the tears"""
    _, _, (SW, SH) = data()
    im = cv2.resize(cv2.imread(path), (SW, SH), interpolation=cv2.INTER_AREA)
    b, r, v = im[:, :, 0].astype(np.int16), im[:, :, 2].astype(np.int16), im.max(axis=2)
    wood = ((b - r > 4) & (v < 130)).astype(np.uint8)
    q = (QB if back else QF) * np.float32([SW, SH])
    m = np.zeros((SH, SW), np.uint8)
    cv2.fillPoly(m, [np.int32(np.round(q))], 255)
    m[wood > 0] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    m = cv2.GaussianBlur(m, (0, 0), 1.2)
    rgb = (im[:, :, ::-1].astype(np.uint16) * m[..., None] // 255).astype(np.uint8)
    return np.dstack([rgb, m]), q


def flip(f, u, cfg, whole_front, whole_back):
    """t_go: start of the turn, dur: its length; before it the front lies on the table, after it the back"""
    t_go, dur = cfg["t_go"], cfg.get("dur", 0.46)
    k = (u - t_go) / dur
    if k <= 0:
        return whole_front(f)
    if k >= 1:
        return whole_back(f)
    T, _, (SW, SH) = data()
    fx, fy, Z = f
    kc = Z * W / SW
    fx, fy = min(max(fx, 0.5 / Z), 1 - 0.5 / Z), min(max(fy, 0.5 / Z), 1 - 0.5 / Z)
    ox, oy = W / 2 - kc * fx * SW, H / 2 - kc * fy * SH
    e = ease(k)
    th = math.pi * e
    back = th > math.pi / 2
    im, q = side(BACK if back else FRONT, back)
    c = q.mean(axis=0)
    up = (q[0] + q[1] - q[2] - q[3]) / 2; up /= np.linalg.norm(up)               # long axis of the photo
    rt = np.float32([-up[1], up[0]])
    if rt[0] < 0:
        rt = -rt
    lift = math.sin(th)
    out = []
    for p in q:
        a, b_ = float((p - c) @ rt), float((p - c) @ up)
        ca = math.cos(th) * (-1 if back else 1)                                   # the back is already the mirrored view
        depth = a * math.sin(th) * (1 if back else -1)                            # one long side comes towards us
        s = (1 + 0.10 * lift) / (1 - depth / (2.6 * SW))
        out.append(c + rt * a * ca * s + up * b_ * s + np.float32([0, -0.012 * SH * lift]))
    dst = np.float32(out) * kc + np.float32([ox, oy])
    M = cv2.getPerspectiveTransform(q.astype(np.float32), dst.astype(np.float32))
    fr = cv2.warpAffine(T, np.float32([[kc, 0, ox], [0, kc, oy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    w = cv2.warpPerspective(im, M, (W, H), flags=cv2.INTER_LINEAR)
    sh = cv2.resize(w[:, :, 3], (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    sh = cv2.GaussianBlur(sh, (0, 0), 3 + 7 * lift)
    sh = cv2.warpAffine(cv2.resize(sh, (W, H)), np.float32([[1, 0, 6 + 26 * lift], [0, 1, 12 + 46 * lift]]), (W, H))
    inv = 255 - (sh.astype(np.uint16) * int(150 - 40 * lift) // 255).astype(np.uint8)
    fr = cv2.multiply(fr, cv2.merge([inv] * 3), scale=1 / 255.0)
    shade = 1.0 - 0.34 * lift                                                     # the paper turns away from the lamp
    col = cv2.convertScaleAbs(w[:, :, :3], alpha=shade)
    fr = cv2.add(cv2.multiply(fr, cv2.merge([255 - w[:, :, 3]] * 3), scale=1 / 255.0), col)
    d = 0.14                                                                      # soft joints with the still pictures
    if k < d:
        fr = cv2.addWeighted(whole_front(f), 1 - k / d, fr, k / d, 0)
    elif k > 1 - d:
        a = (k - 1 + d) / d
        fr = cv2.addWeighted(fr, 1 - a, whole_back(f), a, 0)
    return fr


# --- «Scritto al contrario… L'ho girata» (puntata 6): the picture turns over on its vertical axis like a slide against the
# light, so the mirrored sign becomes readable. Before: whole_a (sign mirrored); after: whole_b (the mirrored picture, at the
# mirrored framing), which is the same frame seen from behind. -------------------------------------------------------------
def turn(f, u, cfg, whole_a, whole_b):
    t_go, dur = cfg["t_go"], cfg.get("dur", 0.62)
    k = (u - t_go) / dur
    if k <= 0:
        return whole_a(f)
    if k >= 1:
        return whole_b(f)
    src = whole_a(f)
    th = math.pi * ease(k)
    lift = math.sin(th)
    D = 2600.0
    src_q = np.float32([(0, 0), (W, 0), (W, H), (0, H)])
    dst = []
    for x, y in src_q:
        a = float(x) - W / 2
        depth = a * math.sin(th)
        s = (1 - 0.10 * lift) / (1 - depth / D)
        dst.append((W / 2 + a * math.cos(th) * s, H / 2 + (float(y) - H / 2) * s))
    M = cv2.getPerspectiveTransform(src_q, np.float32(dst))
    bg = cv2.resize(cv2.GaussianBlur(cv2.resize(src, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 9), (W, H))
    bg = cv2.convertScaleAbs(bg, alpha=0.30)
    pic_ = cv2.warpPerspective(src, M, (W, H), flags=cv2.INTER_LINEAR)
    m = cv2.warpPerspective(np.full((H, W), 255, np.uint8), M, (W, H), flags=cv2.INTER_LINEAR)
    pic_ = cv2.convertScaleAbs(pic_, alpha=1.0 - 0.28 * lift)
    inv = cv2.merge([255 - m] * 3)
    fr = cv2.add(cv2.multiply(bg, inv, scale=1 / 255.0), cv2.multiply(pic_, cv2.merge([m] * 3), scale=1 / 255.0))
    d = 0.10
    if k > 1 - d:                                      # soft joint with the still picture
        a = (k - 1 + d) / d
        fr = cv2.addWeighted(fr, 1 - a, whole_b(f), a, 0)
    return fr


# --- puntata 7: any photo print that turns over on the table (front and back drawn at the same place by Gemini) -----------
# cfg: a, b = (path, quad) of the two sides, quad = the print's corners TL TR BR BL as fractions; the table is taken from the
# picture itself, with the print painted out
@functools.lru_cache(maxsize=4)
def _side2(path, quad, SW=1512, SH=2688):
    im = cv2.resize(cv2.imread(path), (SW, SH), interpolation=cv2.INTER_AREA)[:, :, ::-1]
    q = np.float32(quad) * np.float32([SW, SH])
    m = np.zeros((SH, SW), np.uint8)
    cv2.fillPoly(m, [np.int32(np.round(q))], 255, cv2.LINE_AA)
    rgb = (im.astype(np.uint16) * m[..., None] // 255).astype(np.uint8)
    return np.dstack([rgb, m]), q, im


@functools.lru_cache(maxsize=2)
def _table2(path, quad, grow=0.022, SW=1512, SH=2688):
    """the bare table: the print (and its shadow) replaced by the wood next to it, row by row, then softened at the seam"""
    _, q, im = _side2(path, quad)
    c = q.mean(axis=0)
    big = np.int32(np.round(c + (q - c) * (1 + 2 * grow)))
    m = np.zeros((SH, SW), np.uint8); cv2.fillPoly(m, [big], 255)
    small = cv2.resize(im, (SW // 4, SH // 4), interpolation=cv2.INTER_AREA)
    ms = cv2.dilate(cv2.resize(m, (SW // 4, SH // 4), interpolation=cv2.INTER_NEAREST), np.ones((5, 5), np.uint8))
    fill = cv2.inpaint(small[:, :, ::-1].copy(), ms, 9, cv2.INPAINT_TELEA)[:, :, ::-1]
    fill = cv2.resize(cv2.GaussianBlur(fill, (0, 0), 2.0), (SW, SH), interpolation=cv2.INTER_CUBIC)
    # wood grain from the free strip above the print, repeated and mirrored
    top = max(40, int(big[:, 1].min()) - 12)
    strip = im[:top].astype(np.float32); base = cv2.GaussianBlur(strip, (0, 0), 14)
    g = strip - base
    n = int(np.ceil(SH / top)) + 1
    grain = np.concatenate([g if k % 2 == 0 else g[::-1] for k in range(n)])[:SH]
    syn = np.clip(fill.astype(np.float32) + 0.9 * grain, 0, 255)
    a = cv2.GaussianBlur(m, (0, 0), 10).astype(np.float32)[..., None] / 255
    return np.clip(im * (1 - a) + syn * a, 0, 255).astype(np.uint8)


def flip2(f, u, cfg, whole_a, whole_b):
    t_go, dur = cfg["t_go"], cfg.get("dur", 0.50)
    k = (u - t_go) / dur
    if k <= 0:
        return whole_a(f)
    if k >= 1:
        return whole_b(f)
    (pa, qa), (pb, qb) = cfg["a"], cfg["b"]
    T = _table2(*cfg.get("table", cfg["b"]))
    SH, SW = T.shape[:2]
    fx, fy, Z = f
    kc = Z * W / SW
    fx, fy = min(max(fx, 0.5 / Z), 1 - 0.5 / Z), min(max(fy, 0.5 / Z), 1 - 0.5 / Z)
    ox, oy = W / 2 - kc * fx * SW, H / 2 - kc * fy * SH
    th = math.pi * ease(k)
    back = th > math.pi / 2
    im, q, _ = _side2(pb, qb) if back else _side2(pa, qa)
    c = q.mean(axis=0)
    up = (q[0] + q[1] - q[2] - q[3]) / 2; up = up / np.linalg.norm(up)
    rt = np.float32([-up[1], up[0]])
    if rt[0] < 0:
        rt = -rt
    lift = math.sin(th)
    out = []
    for p in q:
        a, b_ = float((p - c) @ rt), float((p - c) @ up)
        ca = math.cos(th) * (-1 if back else 1)
        depth = a * math.sin(th) * (1 if back else -1)
        s = (1 + 0.10 * lift) / (1 - depth / (2.6 * SW))
        out.append(c + rt * a * ca * s + up * b_ * s + np.float32([0, -0.012 * SH * lift]))
    dst = np.float32(out) * kc + np.float32([ox, oy])
    M = cv2.getPerspectiveTransform(q.astype(np.float32), dst.astype(np.float32))
    fr = cv2.warpAffine(T, np.float32([[kc, 0, ox], [0, kc, oy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    w = cv2.warpPerspective(im, M, (W, H), flags=cv2.INTER_LINEAR)
    sh = cv2.resize(w[:, :, 3], (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    sh = cv2.GaussianBlur(sh, (0, 0), 3 + 7 * lift)
    sh = cv2.warpAffine(cv2.resize(sh, (W, H)), np.float32([[1, 0, 6 + 26 * lift], [0, 1, 12 + 46 * lift]]), (W, H))
    inv = 255 - (sh.astype(np.uint16) * int(150 - 40 * lift) // 255).astype(np.uint8)
    fr = cv2.multiply(fr, cv2.merge([inv] * 3), scale=1 / 255.0)
    col = cv2.convertScaleAbs(w[:, :, :3], alpha=1.0 - 0.34 * lift)
    fr = cv2.add(cv2.multiply(fr, cv2.merge([255 - w[:, :, 3]] * 3), scale=1 / 255.0), col)
    d = 0.14
    if k < d:
        fr = cv2.addWeighted(whole_a(f), 1 - k / d, fr, k / d, 0)
    elif k > 1 - d:
        a = (k - 1 + d) / d
        fr = cv2.addWeighted(fr, 1 - a, whole_b(f), a, 0)
    return fr


def dissolve(f, u, cfg, whole_a, whole_b):
    """two drawings with the same framing: one melts into the other (the nurse's smile that goes away)"""
    k = ease((u - cfg["t_go"]) / cfg.get("dur", 0.45))
    if k <= 0:
        return whole_a(f)
    if k >= 1:
        return whole_b(f)
    return cv2.addWeighted(whole_a(f), 1 - k, whole_b(f), k, 0)
