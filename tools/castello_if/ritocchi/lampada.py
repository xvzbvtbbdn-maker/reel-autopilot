"""ep03_s6: the glass lantern in the tunnel was invented later than 1829; in its place Faria's own oil lamp (ep03_s5)."""
import cv2
import numpy as np

D = "/home/claude/assets/castello_if/"
a = cv2.imread(D + "ep03_s6_tunnel.jpg"); b = cv2.imread(D + "ep03_s5_abate_faria.jpg")
S = 3
x0, y0, w, h = 255, 350, 330, 400
A = cv2.resize(a[y0:y0 + h, x0:x0 + w], None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
B = cv2.resize(b[200:460, 130:360], None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
# 1. lantern out: rock from its right, blended in
m = np.zeros(A.shape[:2], np.uint8)
cv2.fillPoly(m, [np.array([(588, 640), (592, 560), (622, 508), (660, 474), (702, 506), (734, 560), (752, 640), (770, 760), (772, 850), (752, 880),
                           (762, 930), (700, 952), (630, 950), (560, 930), (572, 868), (548, 830), (556, 730)], np.int32)], 255)
dx = 176
src = np.roll(A, -dx, 1)
ctr = cv2.boundingRect(m); c = (ctr[0] + ctr[2] // 2, ctr[1] + ctr[3] // 2)
A = cv2.seamlessClone(src, A, m, c, cv2.NORMAL_CLONE).astype(np.float32)
# flat top of the stone where the lantern stood
cv2.imwrite("/tmp/lam1.jpg", np.clip(A, 0, 255).astype(np.uint8))
# 2. the oil lamp
off = np.array([990, 0])
bowl = np.array([(1204, 549), (1300, 531), (1305, 512), (1330, 504), (1336, 446), (1362, 446), (1366, 504), (1392, 508), (1397, 530), (1440, 536), (1464, 502),
                 (1504, 490), (1496, 520), (1482, 546), (1508, 560), (1486, 626), (1440, 656), (1390, 668), (1330, 666), (1284, 652), (1248, 622), (1218, 586)]) - off
flame = np.array([(1346, 214), (1336, 290), (1310, 370), (1300, 420), (1306, 470), (1336, 500), (1366, 498), (1392, 452), (1390, 392), (1372, 330), (1356, 270)]) - off
k = 0.66; foot = np.array([1360 - 990, 664]); to = np.array([668, 914])
M = np.float32([[k, 0, to[0] - k * foot[0]], [0, k, to[1] - k * foot[1]]])
W = cv2.warpAffine(B, M, (A.shape[1], A.shape[0]), flags=cv2.INTER_AREA).astype(np.float32)
def mk(p, s):
    q = np.zeros(B.shape[:2], np.uint8); cv2.fillPoly(q, [p.astype(np.int32)], 255)
    return cv2.GaussianBlur(cv2.warpAffine(q, M, (A.shape[1], A.shape[0])), (0, 0), s).astype(np.float32)[..., None] / 255
# light first: warm halo on the rocks around the flame
yy, xx = np.mgrid[0:A.shape[0], 0:A.shape[1]].astype(np.float32); fx, fy = (np.array([1346 - 990, 420]) * k + M[:, 2])
r = np.exp(-(((xx - fx) / 165) ** 2 + ((yy - fy) / 190) ** 2))
lum = A.mean(2, keepdims=True); A = A * (1 - 0.42 * r[..., None] * np.clip((lum - 90) / 110, 0, 1))        # the clone kept the lantern's glare: calm it down
A = A * (1 + 0.10 * r[..., None]) + np.array([4, 20, 36], np.float32) * r[..., None]
sh = np.exp(-(((xx - 668) / 105) ** 2 + ((yy - 918) / 13) ** 2)); A = A * (1 - 0.62 * sh[..., None])          # its shadow on the stone
f = mk(flame, 3.0); halo = np.exp(-(((xx - fx) / 34) ** 2 + ((yy - fy - 6) / 62) ** 2))[..., None]
A = A + np.array([22, 66, 92], np.float32) * halo; A = A * (1 - f) + (W * 0.9 + np.maximum(A, W) * 0.1) * f
e = cv2.dilate((mk(bowl, 0.6)[..., 0] > 0.5).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))).astype(np.float32)
e = cv2.GaussianBlur(e, (0, 0), 0.9)[..., None]; A = A * (1 - e) + np.array([16, 16, 20], np.float32) * e
g = mk(bowl, 0.8); A = A * (1 - g) + W * g
A = np.clip(A, 0, 255)
cv2.imwrite("/tmp/lam2.jpg", A.astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])
out = a.astype(np.float32); sm = cv2.resize(A, (w, h), interpolation=cv2.INTER_AREA)
z = np.zeros((h, w), np.float32); z[8:-8, 8:-8] = 1; z = cv2.GaussianBlur(z, (0, 0), 3)[..., None]
out[y0:y0 + h, x0:x0 + w] = out[y0:y0 + h, x0:x0 + w] * (1 - z) + sm * z
cv2.imwrite(D + "fix/ep03_s6_tunnel.png", np.clip(out, 0, 255).astype(np.uint8))
