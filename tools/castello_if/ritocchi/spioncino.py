"""ep03_s3: a second version with the spy hole shut, so it can open on «Lo spioncino si apre» and close on «Si richiude».
Right half of the door mirrored over the open shutter, then the shutter's own face turned back onto the opening."""
import cv2
import numpy as np

D = "/home/claude/assets/castello_if/"
a = cv2.imread(D + "ep03_s3_guardia_spioncino.jpg").astype(np.float32)
S, x0, y0, w, h = 3, 160, 250, 440, 420
A = cv2.resize(a[y0:y0 + h, x0:x0 + w], None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
src = A.copy()
ax = 660                                                   # the door's axis
yy, xx = np.mgrid[0:A.shape[0], 0:A.shape[1]].astype(np.float32)
mir = cv2.remap(A, 2 * ax - xx, yy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
m = np.zeros(A.shape[:2], np.uint8)
cv2.fillPoly(m, [np.array([(18, 300), (300, 300), (372, 318), (452, 318), (452, 744), (374, 744), (374, 812), (352, 880), (240, 960), (18, 985)], np.int32)], 255)
hard = m.copy(); m = cv2.GaussianBlur(m, (0, 0), 7).astype(np.float32) / 255; m[322:740, 380:452] = 1; m[:, 452:] = 0; m[806:, 400:] = 0
A = A * (1 - m[..., None]) + mir * m[..., None]
# the shutter's face back on the opening (hinge side = right edge of the open shutter)
face = np.float32([[428, 392], [114, 340], [114, 712], [428, 732]]); hole = np.float32([[456, 388], [880, 388], [880, 740], [456, 740]])
M = cv2.getPerspectiveTransform(face, hole)
wr = cv2.warpPerspective(src, M, (A.shape[1], A.shape[0]), flags=cv2.INTER_CUBIC)
q = np.zeros(A.shape[:2], np.uint8); cv2.fillPoly(q, [hole.astype(np.int32)], 255)
big = np.zeros_like(q); cv2.rectangle(big, (446, 378), (890, 750), 255, -1)
A[big > 0] = np.array([14, 12, 12], np.float32)
g = cv2.GaussianBlur(cv2.erode(q, np.ones((9, 9), np.uint8)), (0, 0), 1.2).astype(np.float32)[..., None] / 255
wr = wr * np.array([1.06, 0.95, 0.84], np.float32) * 0.80                        # no light on it any more
A = A * (1 - g) + wr * g
# a line of light that still seeps under the shutter
l = np.zeros(A.shape[:2], np.float32); cv2.line(l, (470, 743), (868, 743), 1.0, 4); l = cv2.GaussianBlur(l, (0, 0), 2.2)
gl = cv2.GaussianBlur(l, (0, 0), 14) * 2.2
A = A + l[..., None] * np.array([70, 160, 235], np.float32) * 0.9 + gl[..., None] * np.array([20, 60, 105], np.float32)
# the frame around loses the golden glow
fr = np.zeros(A.shape[:2], np.float32); fr[318:806, 372:948] = 1; fr[376:752, 444:892] = 0; fr = cv2.GaussianBlur(fr, (0, 0), 3)[..., None]
lum = A.mean(2, keepdims=True); A = A * (1 - fr) + (A * 0.45 + lum * np.array([1.05, 0.98, 0.92], np.float32) * 0.55) * 0.88 * fr
cv2.imwrite("/tmp/spia_ch.jpg", np.clip(A, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])
out = a.copy(); sm = cv2.resize(A, (w, h), interpolation=cv2.INTER_AREA)
f = np.zeros((h, w), np.float32); f[6:-6, 6:-6] = 1; f = cv2.GaussianBlur(f, (0, 0), 2)[..., None]
out[y0:y0 + h, x0:x0 + w] = out[y0:y0 + h, x0:x0 + w] * (1 - f) + sm * f
cv2.imwrite(D + "fix/ep03_s3_spia_chiusa.png", np.clip(out, 0, 255).astype(np.uint8))
