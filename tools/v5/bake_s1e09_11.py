"""Our writing on Gemini's pictures for puntate 9-11 (28/12/2026): the envelope in the fire and the scrap in the ashes (9),
the back of the lake photo and his appointment (10), the letter against the light (11).
Handwritings: Elena = Caveat 600 blue, Riccardo = «ric». Positions are fractions of the picture (specs/pos_s1e09_11.py).
usage: python3 bake_s1e09_11.py [9|10|11 ...]"""
import sys

import cv2
import numpy as np
from bake_text import _layer, bake
from PIL import Image

LO = "/home/claude/assets/sconosciuto/"
HI = LO + "hi/"


def ep9(P):
    bake(HI + "ep09_s1_fuoco.jpg", HI + "ep09_s1_fuoco_x.jpg", P["fuoco"])
    im = corsivo(cv2.imread(HI + "ep09_s6_pezzo.jpg"), P["pezzo_righe"], (52, 66, 116), 0.62)      # what is left of the lines around
    cv2.imwrite("/tmp/pezzo_a.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 97])
    bake("/tmp/pezzo_a.jpg", HI + "ep09_s6_pezzo_x.jpg", P["pezzo"])


def ep10(P):
    bake(HI + "ep10_s5_retro.jpg", HI + "ep10_s5_retro_x.jpg", P["retro"])
    bake(HI + "ep10_s8_ultima.jpg", HI + "ep10_s8_ultima_x.jpg", P["ultima"])


def ep12(P):
    bake(HI + "ep12_s1_scatola.jpg", HI + "ep12_s1_scatola_x.jpg", P["scatola"])
    # the words come out as they are read: unreadable lines (as in his father's hands), then the first two lines, then all
    im = corsivo(cv2.imread(HI + "ep12_s2_lettera.jpg"), [(236 / 756, 522 / 756, y / 1344, -0.012) for y in (362, 404, 446, 488, 530, 572)]
                 + [(236 / 756, 400 / 756, 612 / 1344, -0.012)], (46, 60, 112), 0.62, seed=9)
    cv2.imwrite(HI + "ep12_s2_lettera_r.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 95])
    bake(HI + "ep12_s2_lettera.jpg", HI + "ep12_s2_lettera_a.jpg", P["lettera"][:2])
    bake(HI + "ep12_s2_lettera.jpg", HI + "ep12_s2_lettera_x.jpg", P["lettera"])


def ep11(P):
    im = corsivo(cv2.imread(HI + "ep11_s8_giorgio.jpg"), P["giorgio_righe"], (46, 60, 112), 0.70, seed=9)   # written, not readable yet
    cv2.imwrite(HI + "ep11_s8_giorgio_x.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 95])
    controluce(P["lettera"], P["parola"], P["righe"])


def zigzag(size, box, col, passes, rnd, width):
    """a word crossed out in anger, as in the letter of puntata 3: many quick zigzags over the same spot"""
    import cairocffi as cairo
    W, H = size
    x0, y0, x1, y1 = box
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(sf)
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(passes):
        c.set_source_rgba(col[0] / 255, col[1] / 255, col[2] / 255, rnd.uniform(0.80, 0.98)); c.set_line_width(width * rnd.uniform(0.7, 1.2))
        xa, xb = x0 + rnd.uniform(-0.03, 0.10) * (x1 - x0), x1 - rnd.uniform(-0.03, 0.10) * (x1 - x0)
        n = int(rnd.integers(13, 22)); ph = int(rnd.integers(0, 2))
        for i in range(n + 1):
            x = xa + (xb - xa) * i / n + rnd.normal(0, 0.012) * (x1 - x0)
            up = (i + ph) % 2 == 0
            y = (y0 if up else y1) + rnd.normal(0, 0.13) * (y1 - y0)
            (c.move_to if i == 0 else c.line_to)(x, y)
        c.stroke()
    for k in range(5):                                                       # and a few long strokes through the middle
        c.set_line_width(width * 1.3); y = (y0 + y1) / 2 + rnd.normal(0, 0.16) * (y1 - y0)
        c.move_to(x0 - 0.02 * (x1 - x0), y); c.curve_to(x0 + 0.3 * (x1 - x0), y + rnd.normal(0, 9), x0 + 0.7 * (x1 - x0), y + rnd.normal(0, 9),
                                                        x1 + 0.02 * (x1 - x0), y + rnd.normal(0, 14)); c.stroke()
    a = np.frombuffer(sf.get_data(), np.uint8).reshape(H, sf.get_stride() // 4, 4)[:, :W, 3]
    return a.astype(np.float32) / 255.0


def corsivo(im, rows, col, alpha, seed=5):
    """the other lines of the letter: handwriting that can't be read"""
    import cairocffi as cairo
    h, w = im.shape[:2]
    rnd = np.random.default_rng(seed)
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(sf); c.set_source_rgba(1, 1, 1, 1); c.set_line_width(0.0021 * w)
    for (x0, x1, y, dy) in rows:
        x = x0 * w; e = 0.0052 * h
        while x < x1 * w:
            n = int(rnd.integers(4, 9)); c.move_to(x, y * h + dy * (x / w - x0) * h)
            for _ in range(n):
                step = rnd.uniform(0.007, 0.012) * w; yb = y * h + dy * (x / w - x0) * h
                up = e * (2.3 if rnd.random() < 0.22 else 1.0) * rnd.uniform(0.7, 1.1)
                c.curve_to(x + 0.25 * step, yb - up, x + 0.75 * step, yb - up, x + step, yb + rnd.uniform(-0.1, 0.2) * e); x += step
            c.stroke(); x += rnd.uniform(0.012, 0.020) * w
    a = np.frombuffer(sf.get_data(), np.uint8).reshape(h, sf.get_stride() // 4, 4)[:, :w, 3].astype(np.float32)[..., None] / 255.0 * alpha
    return np.clip(im * (1 - a) + np.float32(col[::-1])[None, None] * a + 0.5, 0, 255).astype(np.uint8)


def controluce(items, word, righe):
    """luce0: the last word is hidden under the scribble, exactly as in the letter of puntata 3; luce1: the sun shines through
    the paper, the scribble thins out and the word is there. word = one bake item, the word alone"""
    BLUE = (28, 46, 110)
    im = corsivo(cv2.imread(HI + "ep11_s4_controluce.jpg"), righe, (74, 88, 128), 0.55)
    cv2.imwrite("/tmp/luce_a.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 97])
    bake("/tmp/luce_a.jpg", "/tmp/luce.jpg", items)
    base = cv2.imread("/tmp/luce.jpg").astype(np.float32)
    H, W = base.shape[:2]
    cx, cy = word["x"] * W, word["y"] * H
    txt = np.array(_layer((W, H), dict(word, alpha=1.0)))[..., 3]
    T = np.zeros((H, W), np.float32)
    y0, x0 = int(cy - txt.shape[0] / 2), int(cx - txt.shape[1] / 2)
    T[y0:y0 + txt.shape[0], x0:x0 + txt.shape[1]] = txt.astype(np.float32) / 255.0
    xs = np.where(T.max(0) > 0.3)[0]; ys = np.where(T.max(1) > 0.3)[0]
    pw, ph = 0.16 * (xs[-1] - xs[0]), 0.02 * (ys[-1] - ys[0])
    S = zigzag((W, H), (xs[0] - pw, ys[0] - ph, xs[-1] + pw * 1.5, ys[-1] + ph), BLUE, 17, np.random.default_rng(11), 0.0036 * W)
    ink = np.float32(BLUE[::-1])[None, None]
    o0 = base * (1 - S[..., None] * 0.96) + ink * 0.86 * S[..., None] * 0.96         # no word under it: nothing to guess yet
    cv2.imwrite(HI + "ep11_s4_controluce0_x.jpg", np.clip(o0 + 0.5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rx, ry = (xs[-1] - xs[0]) * 0.80, (ys[-1] - ys[0]) * 1.25
    g = np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2))[..., None]
    o1 = base + (np.float32([186, 236, 255])[None, None] - base) * g * 0.66          # the light behind the paper (BGR)
    s = S[..., None] * 0.20
    o1 = o1 * (1 - s) + np.float32([150, 140, 130])[None, None] * s                    # the scribble is thin ink: it lets the sun in
    t = cv2.GaussianBlur(np.maximum(T, cv2.dilate(T, np.ones((3, 3), np.uint8)) * 0.9), (0, 0), 0.8)[..., None]
    o1 = o1 * (1 - t) + np.float32([92, 26, 18])[None, None] * t                      # she pressed hard on that word
    cv2.imwrite(HI + "ep11_s4_controluce1_x.jpg", np.clip(o1 + 0.5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])


if __name__ == "__main__":
    from specs.pos_s1e09_11 import POS
    for n in (sys.argv[1:] or ["9", "10", "11"]):
        {"9": ep9, "10": ep10, "11": ep11, "12": ep12}[n](POS[int(n)])
        print("puntata", n, "ok")
