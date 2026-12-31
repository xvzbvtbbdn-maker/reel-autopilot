"""Puntata 7, sui disegni ingranditi (3x):
 1. ep07_s1_corda: il coltello è lo stesso della 6 (manico fasciato di stoffa, senza la guardia di metallo);
 2. ep07_s1_palla: la stessa scena spostata in basso, con la palla al centro (sotto si aggiunge acqua scura): è il primo fotogramma;
 3. ep07_s6_rocce: sulla mappa la linea tratteggiata che finisce alla X, come nella mappa della puntata 5."""
import cv2
import numpy as np

D, K = "/home/claude/assets/castello_if/hi/", 3
rng = np.random.default_rng(7)
P = lambda pts: (np.float32(pts) * K).astype(np.int32)


def soft(shape, poly, s=1.6):
    m = np.zeros(shape[:2], np.uint8); cv2.fillPoly(m, [P(poly)], 255)
    return (cv2.GaussianBlur(m, (0, 0), s).astype(np.float32) / 255)[..., None]


# 1. the knife
im = cv2.imread(D + "ep07_s1_corda.jpg").astype(np.float32)
#    the two ends of the plate that stick out: water behind the upper one, the shadow of the finger behind the lower one
m = np.zeros(im.shape[:2], np.uint8); cv2.fillPoly(m, [P([(377, 393), (394, 392), (404, 410), (396, 420), (386, 415)])], 255)
cv2.fillPoly(m, [P([(419, 458), (436, 458), (437, 478), (422, 479)])], 255)
im = cv2.inpaint(im.astype(np.uint8), m, 9, cv2.INPAINT_TELEA).astype(np.float32)
#    the middle of it becomes three turns of cloth, as on the knife of episode 6
wrap = [(388, 414), (399, 407), (412, 420), (429, 452), (428, 466), (416, 470), (405, 452)]
a = soft(im.shape, wrap); g = cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None] / 255
im = im * (1 - a) + (np.float32([88, 118, 140]) * (0.55 + 0.75 * g)) * a
out = im.astype(np.uint8)
cv2.polylines(out, [P(wrap)], True, (18, 22, 28), 7, cv2.LINE_AA)
for p, q in (((394, 419), (408, 414)), ((400, 432), (417, 427)), ((406, 446), (425, 441)), ((411, 459), (429, 455))):
    cv2.line(out, P([p])[0].tolist(), P([q])[0].tolist(), (26, 34, 46), 5, cv2.LINE_AA)
im = cv2.GaussianBlur(out, (0, 0), 0.7).astype(np.float32); base = out.copy()
cv2.imwrite(D + "ep07_s1_corda_x.jpg", im.astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])

# 2. the ball in the middle of the frame: everything below y0 of the picture, plus dark water
y0, H, W = 470, 1344 * K, 756 * K
src = im[y0 * K:]; h = src.shape[0]; can = np.zeros((H, W, 3), np.float32); can[:h] = src
strip = im[1255 * K:1335 * K]; need = H - h; reps = []                              # dark water of the picture itself, mirrored
while sum(r.shape[0] for r in reps) < need + 60 * K:
    reps.append(strip[::-1] if len(reps) % 2 == 0 else strip)
low = np.vstack(reps)[:need + 60 * K]; low = cv2.GaussianBlur(low, (0, 0), 14)
n = cv2.resize(rng.normal(0, 1, (low.shape[0] // 90 + 2, W // 90 + 2)).astype(np.float32), (W, low.shape[0]), interpolation=cv2.INTER_CUBIC)
low = low * (1 + 0.10 * n[..., None]) + rng.normal(0, 2.2, low.shape)
t = np.clip((np.arange(H) - (h - 60 * K)) / (50 * K), 0, 1)[:, None, None].astype(np.float32); pad = np.zeros_like(can); pad[h - 60 * K:] = low[:H - h + 60 * K]
can = can * (1 - t) + pad * t
dark = np.clip(1 - 0.55 * np.clip((np.arange(H) / K - 760) / 500, 0, 1), 0, 1)[:, None, None].astype(np.float32)
can = can * dark
#    a shorter rope: about 90 rows of plain water and rope go, a whole number of twists, so that feet and ball fill the first frame
gr = cv2.cvtColor(np.clip(can, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)[:, 368 * K:388 * K]
a0 = 372 * K; best = min(range(78 * K, 94 * K), key=lambda d: float(np.abs(gr[a0 - 14 * K:a0 + 14 * K] - gr[a0 + d - 14 * K:a0 + d + 14 * K]).mean()))
b0 = a0 + best; w = 20 * K                                                    # cross-fade over 20 rows
t = np.linspace(0, 1, w)[:, None, None].astype(np.float32); t = t * t * (3 - 2 * t)
seam = can[a0 - w // 2:a0 + w // 2] * (1 - t) + can[b0 - w // 2:b0 + w // 2] * t
low = can[b0 + w // 2:]; end = can[H - best:][::-1] * 0.9
can = np.vstack([can[:a0 - w // 2], seam, low, end])[:H]; print("corda più corta di", best / K, can.shape)
cv2.imwrite(D + "ep07_s1_palla_x.jpg", np.clip(can, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
s = cv2.resize(cv2.imread(D + "ep07_s1_palla_x.jpg"), (756, 1344), interpolation=cv2.INTER_AREA)
cv2.imwrite("/home/claude/assets/castello_if/ep07_s1_palla.jpg", s, [cv2.IMWRITE_JPEG_QUALITY, 96])

# 3. the dashed line that ends on the X
im = cv2.imread(D + "ep07_s6_rocce.jpg").astype(np.float32); ink = np.zeros(im.shape[:2], np.float32)
c = np.float32([(556, 938), (532, 921), (506, 908), (478, 896), (452, 887), (428, 884), (410, 890), (399, 901), (393, 909)])
d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; L = d[-1]; s = 0.0
while s < L - 4:
    e = min(L, s + 10.5); pt = [(np.interp(u, d, c[:, 0]) * K, np.interp(u, d, c[:, 1]) * K) for u in np.linspace(s, e, 6)]
    cv2.polylines(ink, [np.int32(pt)], False, 1.0, 11, cv2.LINE_AA); s += 17.5
ink = cv2.GaussianBlur(ink, (0, 0), 1.0)[..., None] * 0.92
out = im * (1 - ink) + np.float32([22, 32, 46]) * ink
cv2.imwrite(D + "ep07_s6_rocce_x.jpg", out.astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])

A = cv2.resize(base[300 * K:620 * K, 180 * K:640 * K], (920, 640), interpolation=cv2.INTER_AREA)
B = cv2.resize(out[640 * K:1080 * K, 120 * K:640 * K].astype(np.uint8), (756, 640), interpolation=cv2.INTER_AREA)
cv2.imwrite("/tmp/rit7.jpg", np.hstack([A, B, cv2.resize(cv2.imread(D + "ep07_s1_palla_x.jpg"), (360, 640), interpolation=cv2.INTER_AREA)]), [cv2.IMWRITE_JPEG_QUALITY, 92])
