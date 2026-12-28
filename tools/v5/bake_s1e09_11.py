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
    bake(HI + "ep09_s6_pezzo.jpg", HI + "ep09_s6_pezzo_x.jpg", P["pezzo"])


def ep10(P):
    bake(HI + "ep10_s5_retro.jpg", HI + "ep10_s5_retro_x.jpg", P["retro"])
    bake(HI + "ep10_s8_ultima.jpg", HI + "ep10_s8_ultima_x.jpg", P["ultima"])


def ep11(P):
    controluce(P["lettera"], P["parola"])


def controluce(items, word):
    """luce0: the last word is hidden under the scribble (as in the letter of puntata 3); luce1: the sun shines through the
    paper, the scribble thins out and the word is there. word = one bake item, the word alone"""
    src = HI + "ep11_s4_controluce.jpg"
    bake(src, "/tmp/luce.jpg", items)
    base = Image.open("/tmp/luce.jpg").convert("RGBA")
    W, H = base.size
    w = dict(word)
    cx, cy = int(w["x"] * W), int(w["y"] * H)
    txt = _layer((W, H), dict(w, scribble=False, alpha=0.96))
    scr = _layer((W, H), dict(w, scribble=True, alpha=1.0))
    a = np.array(scr).astype(np.float32)
    size = max(8, int(w["size"] * H * 1.45))
    a[..., 3] = cv2.GaussianBlur(cv2.dilate(a[..., 3], np.ones((max(3, size // 12) | 1,) * 2, np.uint8)), (0, 0), 1.2)
    fat = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")                 # heavier strokes: nothing can be read
    im0 = base.copy()
    im0.alpha_composite(fat, (cx - fat.width // 2, cy - fat.height // 2))
    im0.convert("RGB").save(HI + "ep11_s4_controluce0_x.jpg", quality=94)
    # against the light: a warm glow behind the word, the scribble at a quarter of its strength, the word dark on top
    im1 = np.array(base.convert("RGB")).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.exp(-(((xx - cx) / (txt.width * 0.62)) ** 2 + ((yy - cy) / (txt.height * 0.95)) ** 2))[..., None]
    im1 = im1 + (np.float32([255, 238, 190])[None, None] - im1) * g * 0.72
    im1 = Image.fromarray(np.clip(im1, 0, 255).astype(np.uint8)).convert("RGBA")
    thin = np.array(scr).astype(np.float32); thin[..., 3] *= 0.20
    thin = Image.fromarray(thin.astype(np.uint8), "RGBA")
    im1.alpha_composite(thin, (cx - thin.width // 2, cy - thin.height // 2))
    im1.alpha_composite(txt, (cx - txt.width // 2, cy - txt.height // 2))
    im1.convert("RGB").save(HI + "ep11_s4_controluce1_x.jpg", quality=94)


if __name__ == "__main__":
    from specs.pos_s1e09_11 import POS
    for n in (sys.argv[1:] or ["9", "10", "11"]):
        {"9": ep9, "10": ep10, "11": ep11}[n](POS[int(n)])
        print("puntata", n, "ok")
