"""ep02_s4: the cell window in Gemini's picture has no bars, and the voice says «tra le sbarre». Iron bars drawn behind the
candle, in the same ink-and-watercolour look, on the 756x1344 picture (upscale5.py then blends them in)."""
import cv2
import numpy as np

SRC, DST = "/home/claude/assets/castello_if/ep02_s4_finestra_tempesta.jpg", "/home/claude/assets/castello_if/fix/ep02_s4_finestra_tempesta.png"
S = 4
im = cv2.imread(SRC).astype(np.float32)
h, w = im.shape[:2]
rng = np.random.default_rng(7)

# the opening (sky and sea)
ape = np.array([(240, 736), (239, 520), (239, 290), (243, 250), (256, 214), (281, 181), (316, 157), (350, 147), (385, 144), (420, 148),
                (455, 161), (484, 186), (504, 219), (515, 262), (519, 330), (519, 520), (519, 733)], np.int32)
hole = np.zeros((h * S, w * S), np.uint8)
cv2.fillPoly(hole, [ape * S], 255)
hole = cv2.dilate(hole, np.ones((9, 9), np.uint8))            # the ends go a little into the stone

# what stands in front of the bars: candle, flame, holder
front = np.zeros((h * S, w * S), np.uint8)
cv2.fillPoly(front, [np.array([(444, 664), (449, 657), (463, 654), (478, 656), (487, 663), (489, 690), (485, 705), (484, 748), (447, 748),
                               (450, 706), (446, 690)], np.int32) * S], 255)
cv2.fillPoly(front, [np.array([(465, 588), (473, 612), (476, 634), (470, 650), (463, 656), (456, 646), (452, 632), (455, 612)], np.int32) * S], 255)
cv2.fillPoly(front, [np.array([(434, 733), (495, 733), (497, 752), (434, 752)], np.int32) * S], 255)
front = cv2.GaussianBlur(front, (9, 9), 0)


def wob(n, a):
    k = np.cumsum(rng.normal(0, 1, n)); k -= np.linspace(k[0], k[-1], n)
    k = cv2.GaussianBlur(k.reshape(1, -1).astype(np.float32), (0, 0), n / 18).ravel()
    return k / (abs(k).max() + 1e-6) * a


ink = np.zeros((h * S, w * S), np.uint8); body = np.zeros_like(ink)
hi = np.zeros((h * S, w * S), np.float32)                     # moon side of each bar
yy, xx = np.mgrid[0:h * S, 0:w * S].astype(np.float32) / S
MOON, FLAME = (442, 290), (464, 625)


def bar(p, q, wd, hor=False):
    n = 60; t = np.linspace(0, 1, n); c = np.array(p)[None] * (1 - t[:, None]) + np.array(q)[None] * t[:, None]
    e1, e2 = wob(n, 0.9), wob(n, 0.9)
    off = np.array([0, 1.0]) if hor else np.array([1.0, 0])
    a = c + off * (-wd / 2 + e1[:, None]); b = c + off * (wd / 2 + e2[:, None])
    pol = np.vstack([a, b[::-1]])
    cv2.fillPoly(ink, [((pol - pol.mean(0)) * 1.0 + pol.mean(0)).round(2).__mul__(S).astype(np.int32)], 255)
    cv2.polylines(ink, [(pol * S).astype(np.int32)], True, 255, int(2.4 * S), cv2.LINE_AA)
    cv2.fillPoly(body, [(pol * S).astype(np.int32)], 255)
    # light: a thin line along the side that looks at the moon
    if hor:
        l = c + off * (-wd * 0.26); lw = 1.6
    else:
        side = 1 if c[0, 0] < MOON[0] else -1
        l = c + off * (side * wd * 0.26); lw = 2.2
    m = np.zeros_like(ink); cv2.polylines(m, [(l * S).astype(np.int32)], False, 255, int(lw * S), cv2.LINE_AA)
    np.maximum(hi, m.astype(np.float32) / 255, out=hi)


for y in (338, 566):
    bar((228, y), (532, y), 10, hor=True)
for x in (296, 352, 408, 466):
    bar((x + rng.normal(0, 0.8), 120), (x + rng.normal(0, 0.8), 742), 12.5)
for y in (338, 566):                                          # collars where they cross
    for x in (296, 352, 408, 466):
        for m, r in ((ink, 10.4), (body, 8.4)):
            cv2.rectangle(m, (int((x - r) * S), int((y - r * 0.86) * S)), (int((x + r) * S), int((y + r * 0.86) * S)), 255, -1)
        cv2.line(ink, (int((x - 8) * S), int((y - 8) * S)), (int((x + 8) * S), int((y - 8) * S)), 255, S)
        m = np.zeros_like(ink); cv2.line(m, (int((x - 6) * S), int((y - 5.4) * S)), (int((x + 6) * S), int((y - 5.4) * S)), 255, int(1.8 * S), cv2.LINE_AA)
        np.maximum(hi, m.astype(np.float32) / 255, out=hi)

mask = (hole > 0).astype(np.float32) * (1 - front.astype(np.float32) / 255)
down = lambda a: cv2.resize(a.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)
I, B, H = down(ink / 255.0 * mask), down(body / 255.0 * mask), down(hi * mask)
YY, XX = np.mgrid[0:h, 0:w].astype(np.float32)
dm = np.exp(-(((XX - MOON[0]) / 190) ** 2 + ((YY - MOON[1]) / 300) ** 2)); df = np.exp(-(((XX - FLAME[0]) / 95) ** 2 + ((YY - FLAME[1]) / 120) ** 2))
grain = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.1); grain /= grain.std()
wash = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 9); wash /= wash.std()
iron = np.stack([52 + 5 * wash, 44 + 5 * wash, 38 + 5 * wash], 2) * (1 + 0.10 * grain[..., None])              # BGR, a cold dark grey
iron += (np.array([26, 62, 104], np.float32) * df[..., None]) * 0.75                                          # the candle warms them
light = np.array([196, 178, 160], np.float32) * (0.35 + 0.65 * dm[..., None]) + np.array([40, 110, 170], np.float32) * df[..., None]
out = im * (1 - I[..., None]) + np.array([16, 13, 12], np.float32) * I[..., None]
out = out * (1 - B[..., None]) + iron * B[..., None]
a = np.clip(H * (0.62 + 0.10 * wash), 0, 1)[..., None]
out = out * (1 - a) + light * a
import os
os.makedirs(os.path.dirname(DST), exist_ok=True)
cv2.imwrite(DST, np.clip(out, 0, 255).astype(np.uint8))
cv2.imwrite("/tmp/sbarre.jpg", np.clip(out, 0, 255).astype(np.uint8)[90:900], [cv2.IMWRITE_JPEG_QUALITY, 92])
