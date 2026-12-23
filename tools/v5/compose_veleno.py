"""Stand-in pictures for «Il veleno del re» while Gemini's are missing (24/12/2026): medico_coppa = Gemini's cup with
the doctor's portrait cut from her character sheet on a tilted parchment card. Prints where the owl's face lands
(0-1 picture coordinates) for the camera."""
import cv2
import numpy as np

HI = "/home/claude/assets/veleno/hi/"
bg = cv2.imread(HI + "coppa.jpg")[:, :, ::-1].astype(np.float32)
sheet = cv2.imread(HI + "personaggi.jpg")[:, :, ::-1]
Hh, Ww = bg.shape[:2]
# the doctor on the sheet (source 1344x756: x 840-1080, y 172-672) at 3x
x0, y0, x1, y1 = 2520, 516, 3240, 2016
card = sheet[y0:y1, x0:x1].astype(np.float32)
ch, cw = card.shape[:2]
face = np.array([958 * 3 - x0, 262 * 3 - y0], np.float32)          # owl's face on the crop
# parchment border and an ink line
B = 34
paper = np.array([228, 214, 182], np.float32)
full = np.empty((ch + 2 * B, cw + 2 * B, 3), np.float32); full[:] = paper
full[B:B + ch, B:B + cw] = card
cv2.rectangle(full, (B - 10, B - 10), (B + cw + 9, B + ch + 9), (58, 40, 24), 5, cv2.LINE_AA)
cv2.rectangle(full, (6, 6), (full.shape[1] - 7, full.shape[0] - 7), (120, 92, 58), 4, cv2.LINE_AA)
face += B
# scale and tilt
s = 0.40 * Ww / full.shape[1]
full = cv2.resize(full, (int(full.shape[1] * s), int(full.shape[0] * s)), interpolation=cv2.INTER_AREA)
face *= s
fh, fw = full.shape[:2]
ang = -3.0
cx, cy = 0.745 * Ww, 0.285 * Hh
M = cv2.getRotationMatrix2D((fw / 2, fh / 2), ang, 1.0)
M[0, 2] += cx - fw / 2
M[1, 2] += cy - fh / 2
warp = cv2.warpAffine(full, M, (Ww, Hh), flags=cv2.INTER_CUBIC)
mask = cv2.warpAffine(np.ones((fh, fw), np.float32), M, (Ww, Hh), flags=cv2.INTER_LINEAR)
shadow = cv2.GaussianBlur(cv2.warpAffine(np.ones((fh, fw), np.float32), M + np.array([[0, 0, 26], [0, 0, 34]]),
                                         (Ww, Hh)), (0, 0), 28)
out = bg * (1 - 0.55 * shadow[..., None])
warp = warp * np.array([0.88, 0.80, 0.68], np.float32)      # candle light, like the room
out = out * (1 - mask[..., None]) + warp * mask[..., None]
cv2.imwrite(HI + "medico_coppa_sub.jpg", np.clip(out, 0, 255).astype(np.uint8)[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 95])
f = M @ np.array([face[0], face[1], 1.0])
print("owl face at", round(f[0] / Ww, 3), round(f[1] / Hh, 3))
