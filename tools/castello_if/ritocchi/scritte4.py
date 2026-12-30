"""Puntata 4: il nome sulla busta (ep04_s1) e la lettera anonima scritta con la sinistra (ep04_s5). Gemini ha lasciato la carta
vuota apposta. Si scrive sui disegni già ingranditi (3x), a inchiostro (moltiplica), dietro le dita."""
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

D, F, K = "/home/claude/assets/castello_if/hi/", "/home/claude/assets/fonts/", 3
rng = np.random.default_rng(11)


def riga(txt, font, size, jitter=0.0, track=0):
    """one line of handwriting as an alpha image; jitter > 0: every letter leans and hops, as from the wrong hand"""
    f = ImageFont.truetype(F + font, size)
    if not jitter:
        l, t, r, b = f.getbbox(txt); im = Image.new("L", (r - l + 40, size * 2), 0)
        ImageDraw.Draw(im).text((20 - l, size * 0.35), txt, font=f, fill=255)
        return np.asarray(im, np.float32) / 255
    W = int(sum(f.getlength(c) + track for c in txt) * 1.15 + size * 2); out = np.zeros((size * 3, W), np.float32); x = size * 0.6
    drift = 0.0
    for c in txt:
        w = f.getlength(c)
        if c != " ":
            g = Image.new("L", (size * 3, size * 3), 0); s = 1 + rng.normal(0, 0.07) * jitter
            ImageDraw.Draw(g).text((size, size * 0.8), c, font=ImageFont.truetype(F + font, int(size * s)), fill=255)
            g = g.rotate(float(np.clip(rng.normal(-1, 5.5), -3.5, 3.5) if c in "tx" else rng.normal(-2, 5.5)) * jitter, resample=Image.BICUBIC, center=(size + w / 2, size * 1.5))
            drift = 0.7 * drift + rng.normal(0, 3.4) * jitter; a = np.asarray(g, np.float32) / 255
            x0, y0 = int(x - size), int(drift); ys = slice(max(0, y0), min(size * 3, size * 3 + y0)); xs = slice(max(0, x0), min(W, x0 + size * 3))
            sub = a[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0]; out[ys, xs] = np.maximum(out[ys, xs], sub)
        x += w * (1 + rng.normal(0, 0.05) * jitter) + track
    return out


def posa(ink, a, cx, cy, ang, base=0.5):
    """alpha line onto the ink layer: centre (cx, cy) in 756x1344 units, angle clockwise"""
    h, w = a.shape; M = cv2.getRotationMatrix2D((w / 2, h * base), -ang, 1.0); M[0, 2] += cx * K - w / 2; M[1, 2] += cy * K - h * base
    np.maximum(ink, cv2.warpAffine(a, M, (ink.shape[1], ink.shape[0]), flags=cv2.INTER_CUBIC), out=ink)


def inchiostra(nome, ink, libero, colore=(38, 26, 24), forza=0.90):
    im = cv2.imread(D + nome + ".jpg").astype(np.float32)
    m = np.zeros(ink.shape, np.uint8); cv2.fillPoly(m, [(np.array(p, np.float32) * K).astype(np.int32) for p in libero[0]], 255)
    for p in libero[1]:
        cv2.fillPoly(m, [(np.array(p, np.float32) * K).astype(np.int32)], 0)
    m = cv2.GaussianBlur(m, (0, 0), 1.5).astype(np.float32) / 255
    n = cv2.GaussianBlur(rng.normal(0, 1, (ink.shape[0] // 4 + 1, ink.shape[1] // 4 + 1)).astype(np.float32), (0, 0), 5); n /= n.std()
    n = cv2.resize(n, (ink.shape[1], ink.shape[0]))
    a = np.clip(cv2.GaussianBlur(ink, (0, 0), 0.9) * m * (forza + 0.10 * n), 0, 1)[..., None]            # the ink is not even
    out = im * (1 - a) + (im / 255 * 0.35 + 0.65) * np.array(colore, np.float32) * a
    cv2.imwrite(D + nome + "_x.jpg", np.clip(out, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
    return out


H, W = 1344 * K, 756 * K
# 1. the envelope: «Monsieur / Noirtier», along its long side (36 degrees)
ink = np.zeros((H, W), np.float32); A = 35.0
posa(ink, riga("Monsieur", "pinyon-script-400.ttf", 190), 262, 262, A)            # below the «PUNTATA N» badge in the first frame
posa(ink, riga("Noirtier", "pinyon-script-400.ttf", 385), 232, 360, A)
posa(ink, riga("Rue Coq-Héron, 13, Paris", "pinyon-script-400.ttf", 104), 176, 428, A)
b = inchiostra("ep04_s1_busta", ink, ([[(0, 0), (420, 0), (684, 190), (255, 800), (0, 650)]], []), forza=0.88)
# 2. the anonymous letter: letters from the wrong hand, sheet turned by -12 degrees; every line starts inside the left edge of the sheet
ink = np.zeros((H, W), np.float32); A = -11.8
TESTO = ["Al procuratore del re.", "Edmond, il marinaio,", "porta una lettera", "ai nemici della corona.", "Cercatela."]
for i, t in enumerate(TESTO):
    a = riga(t, "reenie-beanie-400.ttf", 150, jitter=1.0); cols = np.where(a.max(0) > 0.2)[0]; a = a[:, cols[0]:cols[-1] + 1]
    a = cv2.GaussianBlur(cv2.dilate(a, np.ones((3, 3), np.uint8)), (0, 0), 0.8)                      # a loaded nib
    y0 = 268 + 52 * i; x0 = [112, 128, 146, 164, 300][i]; an = A + rng.normal(0, 0.8); L = a.shape[1] / 2 / K
    if i == 4: y0 = 268 + 52 * i - 30
    posa(ink, a, x0 + L * np.cos(np.radians(an)), y0 + L * np.sin(np.radians(an)), an)
mano = [(40, 560), (72, 492), (100, 484), (118, 500), (150, 452), (186, 446), (204, 458), (250, 446), (268, 462), (244, 492), (300, 500), (340, 500),
        (376, 494), (384, 506), (356, 548), (350, 600), (320, 700), (240, 860), (60, 860)]
l = inchiostra("ep04_s5_mano_sinistra", ink, ([[(74, 232), (510, 140), (560, 240), (690, 640), (300, 860), (240, 800)]], [mano]), forza=0.86)
s = lambda a, y0, y1: cv2.resize(np.clip(a, 0, 255).astype(np.uint8)[y0 * K:y1 * K], (756, y1 - y0), interpolation=cv2.INTER_AREA)
cv2.imwrite("/tmp/scr4.jpg", np.hstack([s(b, 0, 860), s(l, 100, 960)]), [cv2.IMWRITE_JPEG_QUALITY, 92])
