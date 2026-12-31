"""Puntata 9, sul disegno ingrandito (3x): il giornale ha un titolo che si legge («IL GENERALE HA TRADITO») al posto delle lettere finte."""
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

D, F, K = "/home/claude/assets/castello_if/hi/", "/home/claude/assets/fonts/", 3
rng = np.random.default_rng(9)
im = cv2.imread(D + "ep09_s5_medaglie.jpg").astype(np.float32); H, W = im.shape[:2]
# the paper without ink: local lightest colour, smoothed
sm = cv2.resize(im.astype(np.uint8), (W // 3, H // 3), interpolation=cv2.INTER_AREA)
pap = cv2.GaussianBlur(cv2.morphologyEx(sm, cv2.MORPH_DILATE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))), (0, 0), 7)
pap = cv2.resize(pap, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) * 0.965
n = cv2.GaussianBlur(rng.normal(0, 1, (H // 2 + 1, W // 2 + 1)).astype(np.float32), (0, 0), 1.2); n = cv2.resize(n / n.std(), (W, H)); pap = pap + n[..., None] * 2.2


def pulisci(q):
    global im
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [(np.float32(q) * K).astype(np.int32)], 255)
    a = (cv2.GaussianBlur(m, (0, 0), 3).astype(np.float32) / 255)[..., None]; im = im * (1 - a) + pap * a


def scrivi(testo, q, font="playfair-display-sc-700.ttf", h=260, forza=0.93, stretto=1.0):
    """text stretched into the quad TL TR BR BL (756x1344), in newspaper ink"""
    global im
    f = ImageFont.truetype(F + font, h); l, t, r, b = f.getbbox(testo); w0, h0 = r - l + 12, b - t + 12
    I = Image.new("L", (w0, h0), 0); ImageDraw.Draw(I).text((6 - l, 6 - t), testo, font=f, fill=255); a = np.asarray(I, np.float32) / 255
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w0, 0), (w0, h0), (0, h0)]), np.float32(q) * K)
    a = cv2.GaussianBlur(cv2.warpPerspective(a, M, (W, H), flags=cv2.INTER_AREA), (0, 0), 0.8)
    g = cv2.resize(cv2.GaussianBlur(rng.normal(0, 1, (H // 3 + 1, W // 3 + 1)).astype(np.float32), (0, 0), 2), (W, H)); g /= g.std()
    a = np.clip(a * (forza + 0.07 * g), 0, 1)[..., None]; im = im * (1 - a) + np.float32([30, 32, 36]) * a


u, v = np.float32([0.980, -0.199]), np.float32([0.242, 0.970])                 # the two directions of the page
o = np.float32([206, 940])                                                       # left end of the double rule
P = lambda x, y: o + u * x + v * y
quad = lambda x0, y0, x1, y1: [P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)]
pulisci(quad(38, -46, 238, -16))                                                 # masthead
scrivi("GAZZETTA", quad(62, -44, 222, -17), forza=0.88)
pulisci(quad(-4, 6, 324, 101))                                                   # headline over the whole width
scrivi("IL GENERALE", quad(8, 12, 286, 49)); scrivi("HA TRADITO", quad(20, 58, 274, 95))
for y in (104,):                                                                 # a thin rule under it
    a, b = P(4, y) * K, P(312, y) * K; lay = np.zeros((H, W), np.float32); cv2.line(lay, tuple(a.astype(int).tolist()), tuple(b.astype(int).tolist()), 1.0, 4, cv2.LINE_AA)
    im = im * (1 - 0.8 * lay[..., None]) + np.float32([40, 42, 46]) * 0.8 * lay[..., None]
cv2.imwrite(D + "ep09_s5_medaglie_x.jpg", np.clip(im, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
c = np.clip(im[790 * K:1280 * K, 130 * K:690 * K], 0, 255).astype(np.uint8)
cv2.imwrite("/tmp/rit9.jpg", cv2.resize(c, None, fx=0.62, fy=0.62, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 92])
