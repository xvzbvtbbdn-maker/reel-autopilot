"""ep01_s8: the same picture before the fire. The voice says «ancora chiusa» and only at the end «e la brucia»: the corner of
the envelope is painted back, without flames; the original comes on «brucia»."""
import cv2
import numpy as np

SRC, DST = "/home/claude/assets/castello_if/hi/ep01_s8_villefort.jpg", "/home/claude/assets/castello_if/hi/ep01_s8_intatta_x.jpg"
im = cv2.imread(SRC).astype(np.float32)
k = 1 / 0.8; ox, oy = 420, 1250                              # points measured on the 0.8x crop
P = lambda pts: (np.array(pts, np.float32) * k + [ox, oy])
H, W = im.shape[:2]
rng = np.random.default_rng(5)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


def poly(pts, s=0.0):
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [P(pts).astype(np.int32)], 255, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), s).astype(np.float32) / 255 if s else m.astype(np.float32) / 255


C, R, L0 = (515, 799), (690, 467), (300, 655)                # corner to rebuild, right corner, a good point of the lower edge
fold = [(430, 545), (515, 799)]
# 1. the coat behind the flames and the glow (dark cloth from below-left, hatching included)
glow = poly([(424, 742), (470, 775), (506, 800), (560, 768), (640, 706), (656, 640), (650, 590), (634, 578), (596, 640), (560, 700), (515, 799)], 2)
big = cv2.dilate(poly([(400, 730), (505, 815), (590, 775), (660, 700), (662, 590), (630, 575), (585, 660), (515, 790)]), np.ones((25, 25), np.uint8))
big = cv2.GaussianBlur(big, (0, 0), 10)
M = np.float32([[1, 0, -150 * k], [0, 1, -20 * k]])           # cloth 150 px to the right of the flames
cl = cv2.warpAffine(im, np.float32([[1, 0, -105 * k], [0, 1, -95 * k]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
lum = cl.mean(2, keepdims=True); cl = np.minimum(cl, 58 + 0.25 * cl)
out = im * (1 - big[..., None]) + cl * big[..., None]
# 2. the smoke leaves the edge of the paper: fade its foot, so it reads as the candle's
foot = np.exp(-(((xx - (655 * k + ox)) / 70) ** 2 + ((yy - (585 * k + oy)) / 62) ** 2))[..., None]
bg = cv2.morphologyEx(out.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61))).astype(np.float32)
right = poly([(700, 440), (760, 440), (760, 720), (560, 800), (620, 640)], 12)[..., None]
out = out * (1 - foot * right) + bg * foot * right
# 3. paper: colour from the clean part of each lower panel, washes and grain from the top panel
lp = poly([(180, 490), (320, 480), (330, 540), (400, 560), (425, 640), (330, 650), (300, 620)]) > 0.5
rp = poly([(460, 520), (640, 500), (600, 570), (560, 590), (470, 590)]) > 0.5


def field(m, xs):
    ys, x_ = np.where(m); s = rng.choice(len(ys), 6000)
    A = np.stack([np.ones(6000), x_[s], ys[s]], 1).astype(np.float64); o = []
    for c in range(3):
        v = im[ys[s], x_[s], c]; keep = v > np.percentile(v, 25)
        w, *_ = np.linalg.lstsq(A[keep], v[keep], rcond=None)
        w[1] *= 0.35; w[2] *= 0.35; w[0] = v[keep].mean() - w[1] * A[keep, 1].mean() - w[2] * A[keep, 2].mean()
        o.append(w[0] + w[1] * xx + w[2] * yy)
    return np.stack(o, 2).astype(np.float32)


def noise(sg, amp):
    q = 8 if sg > 20 else 1
    n = cv2.GaussianBlur(rng.normal(0, 1, (H // q + 1, W // q + 1)).astype(np.float32), (0, 0), sg / q); n /= n.std()
    return cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC) * amp if q > 1 else n[:H, :W] * amp


# watercolour: broad washes with a soft edge here and there, and the paper's grain
w1 = noise(70, 1.0); wash = np.where(w1 > 0.55, -5.0, 0.0).astype(np.float32); wash = cv2.GaussianBlur(wash, (0, 0), 2.2) + noise(110, 4.0)
tex = (wash + noise(1.6, 2.6))[..., None] * np.array([1.25, 1.0, 0.85], np.float32)
side = (xx - (fold[0][0] * k + ox)) * (fold[1][1] - fold[0][1]) - (yy - (fold[0][1] * k + oy)) * (fold[1][0] - fold[0][0]) > 0     # right of the fold
pap = np.where(side[..., None], field(rp, 1) * 0.985, field(lp, 1)) + tex
far = np.clip(((yy - (600 * k + oy)) / (200 * k)), 0, 1)[..., None]; pap = pap * (1 - 0.10 * far)
new = poly([(300, 655), C, (640, 562), (606, 534), (560, 530), (500, 536), (440, 575), (380, 640)], 0)
soft = cv2.GaussianBlur(cv2.erode(new, np.ones((3, 3), np.uint8)), (0, 0), 1.0)
up = np.clip((yy - (540 * k + oy)) / (24 * k), 0, 1); up2 = np.clip((yy - (600 * k + oy)) / (60 * k), 0, 1)
soft = soft * np.where(side, up, up2)
out = out * (1 - soft[..., None]) + pap * soft[..., None]
# 4. ink: the two edges and the fold
inkm = np.zeros((H, W), np.uint8)


def stroke(a, b, w0):
    n = 80; t = np.linspace(0, 1, n)[:, None]; c = P([a]) * (1 - t) + P([b]) * t
    d = np.array(b, float) - a; d = np.array([-d[1], d[0]]) / np.hypot(*d); j = cv2.GaussianBlur(rng.normal(0, 1, (1, n)).astype(np.float32), (0, 0), 9).ravel() * 3.0
    c = c + d[None] * j[:, None]
    for i in range(n - 1):
        cv2.line(inkm, tuple(c[i].astype(int)), tuple(c[i + 1].astype(int)), 255, max(2, int(w0 * (0.85 + 0.3 * rng.random()))), cv2.LINE_AA)


stroke((302, 657), C, 6); stroke(C, (611, 612), 6); stroke((450, 606), (513, 792), 4); stroke((646, 555), (611, 612), 5)
i = cv2.GaussianBlur(inkm, (0, 0), 0.9).astype(np.float32)[..., None] / 255
out = out * (1 - i) + np.array([22, 24, 30], np.float32) * i
cv2.imwrite(DST, np.clip(out, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
c = np.clip(out, 0, 255).astype(np.uint8)[1250:2750, 420:1680]; cv2.imwrite("/tmp/bus2.jpg", cv2.resize(c, (1008, 1200), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 90])
