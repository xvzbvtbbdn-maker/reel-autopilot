"""ep03_s5: Gemini drew a chisel in the narrator's hand; he digs with a tin spoon (ep03_s2). The bowl of that same spoon is
cut out, turned and put on the chisel's shaft, which becomes grey metal."""
import cv2
import numpy as np

D = "/home/claude/assets/castello_if/"
a = cv2.imread(D + "ep03_s5_abate_faria.jpg").astype(np.float32); b = cv2.imread(D + "ep03_s2_scavo.jpg").astype(np.float32)
S = 3                                                     # work at 3x around the hand
x0, y0, w, h = 496, 640, 260, 380
A = cv2.resize(a[y0:y0 + h, x0:x0 + w], None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
off = 150                                                 # the measuring crop started at y=690
P = lambda pts: (np.array(pts, np.float32) + [0, off]).astype(np.int32)

# 1. the blade goes away (wall painted back from around)
bl = np.zeros(A.shape[:2], np.uint8)
cv2.fillPoly(bl, [P([(198, 166), (268, 114), (338, 188), (334, 214), (316, 246), (296, 264), (262, 258), (232, 232)])], 255)
bl = cv2.dilate(bl, np.ones((7, 7), np.uint8))
A = cv2.inpaint(np.clip(A, 0, 255).astype(np.uint8), bl, 9, cv2.INPAINT_TELEA).astype(np.float32)
rng = np.random.default_rng(3); g = cv2.GaussianBlur(rng.normal(0, 1, A.shape[:2]).astype(np.float32), (0, 0), 2.0); g /= g.std()
m = cv2.GaussianBlur(bl, (0, 0), 3).astype(np.float32)[..., None] / 255
A = A * (1 + 0.06 * g[..., None] * m)

# 2. shaft and butt from rust to tin
sh = np.zeros(A.shape[:2], np.uint8)
cv2.fillPoly(sh, [P([(292, 254), (356, 232), (424, 330), (504, 442), (484, 454), (438, 432), (392, 388), (340, 322)])], 255)
cv2.fillPoly(sh, [P([(556, 652), (640, 676), (632, 716), (590, 714)])], 255)
sm = cv2.GaussianBlur(sh, (0, 0), 1.2).astype(np.float32)[..., None] / 255
l = A.mean(2, keepdims=True); grey = np.clip((l - 40) * 1.75 + 38, 8, 235) * np.array([1.04, 1.0, 0.97], np.float32)
hsv = cv2.cvtColor(np.clip(A, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV)
A = A * (1 - sm) + grey * sm

# 3. the bowl of the spoon from ep03_s2 (measured on a 2.365x crop that starts at 330,330)
k = 946 / 400.0
bowl = np.array([(1203, 398), (1186, 384), (1166, 388), (1148, 404), (1120, 410), (1080, 404), (1040, 410), (1006, 428), (1004, 448), (978, 466),
                 (946, 478), (922, 508), (906, 540), (910, 566), (940, 580), (990, 582), (1040, 572), (1090, 552), (1130, 520), (1152, 484),
                 (1164, 448), (1184, 424), (1204, 412)], np.float32)
bowl = (bowl - [780, 0]) / k + [330, 330]
neck, tip = (np.array([1200, 404], np.float32) - [780, 0]) / k + [330, 330], (np.array([906, 552], np.float32) - [780, 0]) / k + [330, 330]
v1 = tip - neck; v2 = np.array([-262, -286], np.float32)
ang = np.degrees(np.arctan2(v2[1], v2[0]) - np.arctan2(v1[1], v1[0])); sc = 0.80 * S
to = np.array([330, 246 + off], np.float32)               # where the neck meets the shaft
c, s = np.cos(np.radians(ang)) * sc, np.sin(np.radians(ang)) * sc
M = np.array([[c, -s, 0], [s, c, 0]], np.float32); M[:, 2] = to - M[:, :2] @ neck
warp = cv2.warpAffine(b, M, (A.shape[1], A.shape[0]), flags=cv2.INTER_CUBIC)
pm = np.zeros((b.shape[0] * 4, b.shape[1] * 4), np.uint8); cv2.fillPoly(pm, [(bowl * 4).astype(np.int32)], 255)
pm = cv2.resize(pm, (b.shape[1], b.shape[0]), interpolation=cv2.INTER_AREA)
wm = cv2.warpAffine(pm, M, (A.shape[1], A.shape[0]), flags=cv2.INTER_LINEAR).astype(np.float32) / 255
wm = np.clip(cv2.GaussianBlur(wm, (0, 0), 0.8) * 1.15, 0, 1)
# dusty crumbs at the tip turned to tin as well, whole spoon a little darker (he stands in the shadow)
lum = warp.mean(2, keepdims=True); warp = (warp * 0.35 + lum * np.array([1.03, 1.0, 0.98], np.float32) * 0.65) * 0.86
edge = cv2.dilate((wm > 0.5).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))).astype(np.float32)
edge = cv2.GaussianBlur(edge, (0, 0), 1.0)[..., None]
A = A * (1 - edge) + np.array([18, 15, 14], np.float32) * edge
A = A * (1 - wm[..., None]) + warp * wm[..., None]
cv2.imwrite("/tmp/cuc.jpg", np.clip(A, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
out = a.copy(); small = cv2.resize(A, (w, h), interpolation=cv2.INTER_AREA)
f = np.zeros((h, w), np.float32); f[8:-8, 8:] = 1; f = cv2.GaussianBlur(f, (0, 0), 3)[..., None]; f[:, -20:] = f[:, -21:-20]
out[y0:y0 + h, x0:x0 + w] = out[y0:y0 + h, x0:x0 + w] * (1 - f) + small * f
cv2.imwrite(D + "fix/ep03_s5_abate_faria.png", np.clip(out, 0, 255).astype(np.uint8))
