"""Puntata 8, sui disegni ingranditi (3x):
 1. ep08_s7_sagome: i tre uomini diventano sagome scure nella sala illuminata («i tre che mi hanno tradito sono in questa sala»), prima di svelarli;
 2. ep08_s5_moglie: la parte bassa del disegno va nel buio come negli altri (sotto il gomito l'abito ha maniche lunghe, nel disegno dopo no)."""
import cv2
import numpy as np

D, K = "/home/claude/assets/castello_if/hi/", 3
im = cv2.imread(D + "ep08_s7_ridono.jpg"); H, W = im.shape[:2]
# contour of heads and shoulders, left to right (756x1344); everything under it is the three men
top = [(0, 512), (30, 472), (62, 448), (92, 424), (108, 408), (100, 392), (84, 372), (72, 340), (76, 304), (96, 270), (126, 250), (160, 242), (196, 252),
       (218, 276), (226, 316), (236, 350), (232, 388), (214, 420), (196, 436), (222, 470), (236, 484), (262, 466), (316, 436), (330, 414), (322, 392),
       (300, 352), (296, 310), (310, 268), (344, 246), (382, 240), (418, 254), (438, 290), (436, 330), (430, 372), (420, 404), (440, 420), (470, 452),
       (492, 478), (516, 466), (560, 440), (566, 420), (548, 408), (532, 384), (520, 344), (512, 306), (520, 262), (548, 236), (590, 226), (636, 236),
       (668, 262), (692, 300), (690, 340), (676, 372), (660, 402), (668, 420), (700, 436), (740, 440), (756, 446)]
poly = np.int32([(x * K, y * K) for x, y in top] + [(W, H), (0, H)])
s = 3                                                                          # GrabCut on a small copy, seeded by the contour
sm = cv2.resize(im, (W // s, H // s), interpolation=cv2.INTER_AREA); hs, ws = sm.shape[:2]
fill = np.zeros((hs, ws), np.uint8); cv2.fillPoly(fill, [poly // s], 1)
sure_f = cv2.erode(fill, np.ones((3, 3), np.uint8), iterations=7); sure_b = 1 - cv2.dilate(fill, np.ones((3, 3), np.uint8), iterations=8)
m = np.where(fill, cv2.GC_PR_FGD, cv2.GC_PR_BGD).astype(np.uint8); m[sure_f == 1] = cv2.GC_FGD; m[sure_b == 1] = cv2.GC_BGD
cv2.grabCut(sm, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
a = np.isin(m, (cv2.GC_FGD, cv2.GC_PR_FGD)).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(a); a = (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
a = cv2.GaussianBlur(cv2.resize(a.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR), (0, 0), 3.2); a = np.clip((a - 0.5) * 2.4 + 0.5, 0, 1)[..., None]
g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None] / 255
dark = np.float32([24, 19, 20]) + g * np.float32([20, 20, 26])                  # nearly black, with a hint of the ink inside
rim = np.clip(a - cv2.GaussianBlur(a, (0, 0), 9)[..., None], 0, 1)              # warm light of the room on the edge
sag = im * (1 - a) + (dark + rim * np.float32([40, 95, 150])) * a
cv2.imwrite(D + "ep08_s7_sagome_x.jpg", np.clip(sag, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
cv2.imwrite("/home/claude/assets/castello_if/ep08_s7_sagome.jpg", cv2.resize(np.clip(sag, 0, 255).astype(np.uint8), (756, 1344), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 96])

im = cv2.imread(D + "ep08_s5_generale.jpg").astype(np.float32); y = np.arange(H) / K
t = np.clip((y - 660) / 190, 0, 1); t = (t * t * (3 - 2 * t))[:, None, None]
out = im * (1 - 0.90 * t) + np.float32([14, 11, 12]) * 0.90 * t
cv2.imwrite(D + "ep08_s5_moglie_x.jpg", np.clip(out, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
cv2.imwrite("/home/claude/assets/castello_if/ep08_s5_moglie.jpg", cv2.resize(np.clip(out, 0, 255).astype(np.uint8), (756, 1344), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 96])
f = lambda p: cv2.resize(cv2.imread(D + p), (540, 960), interpolation=cv2.INTER_AREA)
cv2.imwrite("/tmp/rit8.jpg", np.hstack([f("ep08_s7_ridono.jpg"), f("ep08_s7_sagome_x.jpg"), f("ep08_s5_moglie_x.jpg")]), [cv2.IMWRITE_JPEG_QUALITY, 90])
