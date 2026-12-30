"""Puntata 5: il libro cucito a mano (ep05_s3) non è vuoto: la stessa parola in quattro lingue, quelle che gli insegna il vecchio.
Si scrive sul disegno già ingrandito (3x), a inchiostro (moltiplica), in prospettiva sulle due pagine."""
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

D, F, K = "/home/claude/assets/castello_if/hi/", "/home/claude/assets/fonts/", 3
rng = np.random.default_rng(5)
SIN = ["il mare", "the sea", "das Meer", "el mar"]
DES = ["la libertà", "liberty", "die Freiheit", "la libertad"]
QS = [(302, 548), (402, 590), (400, 768), (294, 740)]                       # left page, TL TR BR BL (756x1344)
QD = [(434, 588), (554, 556), (553, 752), (434, 768)]


def pagina(righe, w=420, h=720, size=104):
    im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im); f = ImageFont.truetype(F + "la-belle-aurore-400.ttf", size)
    for i, t in enumerate(righe):
        s = size
        while f.getlength(t) > w - 14 and s > 60:
            s -= 4; f = ImageFont.truetype(F + "la-belle-aurore-400.ttf", s)
        d.text((10 + rng.normal(0, 4), 6 + i * h / len(righe) + rng.normal(0, 3)), t, font=f, fill=255)
        f = ImageFont.truetype(F + "la-belle-aurore-400.ttf", size)
    a = np.asarray(im, np.float32) / 255
    return cv2.GaussianBlur(cv2.dilate(a, np.ones((3, 3), np.uint8)), (0, 0), 0.8)


im = cv2.imread(D + "ep05_s3_ombra.jpg").astype(np.float32); H, W = im.shape[:2]; ink = np.zeros((H, W), np.float32)
for righe, q in ((SIN, QS), (DES, QD)):
    a = pagina(righe); h, w = a.shape
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), np.float32(q) * K)
    np.maximum(ink, cv2.warpPerspective(a, M, (W, H), flags=cv2.INTER_CUBIC), out=ink)
m = np.full((H, W), 255, np.uint8)                                          # the thumb stays in front
cv2.fillPoly(m, [(np.float32([(514, 730), (520, 712), (540, 706), (560, 716), (640, 800), (520, 800)]) * K).astype(np.int32)], 0)
m = cv2.GaussianBlur(m, (0, 0), 1.5).astype(np.float32) / 255
n = cv2.resize(cv2.GaussianBlur(rng.normal(0, 1, (H // 4 + 1, W // 4 + 1)).astype(np.float32), (0, 0), 5), (W, H)); n /= n.std()
a = np.clip(ink * m * (0.80 + 0.10 * n), 0, 1)[..., None]
out = im * (1 - a) + (im / 255 * 0.35 + 0.65) * np.array((34, 40, 52), np.float32) * a
cv2.imwrite(D + "ep05_s3_ombra_x.jpg", np.clip(out, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
c = out[500 * K:830 * K, 220 * K:620 * K]
cv2.imwrite("/tmp/scr5.jpg", cv2.resize(np.clip(c, 0, 255).astype(np.uint8), None, fx=0.9, fy=0.9, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 92])
