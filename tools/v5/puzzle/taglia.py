"""Pezzi della foto strappata (puntata 4): segue gli strappi di ep04_s1_ricomposta fra punti dati a mano
(percorso di costo minimo: tavolo blu o carta strappata = poco costo) e salva sette ritagli RGBA + il tavolo vuoto."""
import cv2
import numpy as np
from skimage.graph import route_through_array

SRC = "/home/claude/assets/sconosciuto/hi/ep04_s1_ricomposta_x.jpg"
W, H = 900, 1600                                   # working grid for the cuts
OUT_W, OUT_H = 1512, 2688                          # sprites: enough for Z 1.4 on a 1080 px frame
im = cv2.imread(SRC)
sm = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)
hsv = cv2.cvtColor(sm, cv2.COLOR_BGR2HSV).astype(np.int32)
b, g, r = [sm[:, :, k].astype(np.int32) for k in range(3)]
table = ((b - r > 4) & (hsv[:, :, 2] < 125))       # dark blue wood
grey = (np.abs(b - r) < 26) & (hsv[:, :, 2] > 120) & (hsv[:, :, 1] < 45)      # torn fibres are grey-white, the photo is warm
cost = np.full((H, W), 14.0, np.float32)
cost[grey] = 3.0
cost[table] = 0.6
cost = cv2.GaussianBlur(cost, (0, 0), 0.8)

NODES = dict(top1=(324, 196), top2=(556, 182), n1=(265, 640), hole=(398, 826), n2=(690, 652), right1=(858, 652),
             left1=(28, 592), left2=(40, 832), n5=(172, 806), hole2=(628, 1062), right2=(886, 1128), bot=(540, 1424))
CUTS = {                                            # hand-given waypoints, the path between them is found on the picture
    "L1": ["top1", (313, 300), (292, 420), (283, 510), "n1"],
    "L2": ["top2", (578, 300), (612, 390), (640, 480), (680, 580), "n2"],
    "L3a": ["left1", (110, 602), (185, 626), "n1"],
    "L3b": ["n1", (292, 664), (345, 728), (376, 780), "hole"],
    "L4a": ["hole", (470, 792), (545, 770), (620, 715), "n2"],
    "L4b": ["n2", (740, 648), "right1"],
    "L5a": ["left2", (110, 826), "n5", (250, 800), (330, 818), (375, 862), "hole"],
    "L5b": [(375, 862), (440, 918), (520, 952), (592, 1025), "hole2"],
    "L5c": ["hole2", (700, 1088), (775, 1108), "right2"],
    "L6": ["hole2", (600, 1125), (570, 1205), (560, 1290), "bot"],
}


def pt(p):
    return NODES[p] if isinstance(p, str) else p


walls = np.zeros((H, W), np.uint8)
paths = {}
for name, way in CUTS.items():
    P = [pt(p) for p in way]
    full = []
    for a, c in zip(P, P[1:]):
        path, _ = route_through_array(cost, (a[1], a[0]), (c[1], c[0]), fully_connected=True, geometric=True)
        full += path
    paths[name] = np.array([(x, y) for y, x in full], np.int32)
    cv2.polylines(walls, [paths[name]], False, 255, 2)
# the photo outline: everything that is not table, closed
photo = (~table).astype(np.uint8) * 255
photo = cv2.morphologyEx(photo, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
hull = np.array([(38, 236), (312, 222), (560, 206), (806, 200), (832, 650), (858, 1124), (864, 1362), (548, 1384), (98, 1402),
                 (66, 850), (50, 596)], np.int32)
frame = np.zeros((H, W), np.uint8)
cv2.fillPoly(frame, [hull], 255)
frame = cv2.dilate(frame, np.ones((9, 9), np.uint8))
region = cv2.bitwise_and(frame, 255 - walls)
n, lab, st, cen = cv2.connectedComponentsWithStats((region > 0).astype(np.uint8), connectivity=4)
big = [k for k in range(1, n) if st[k, cv2.CC_STAT_AREA] > 9000]
print("regions", n - 1, "big", [(k, int(st[k, 4]), [int(c) for c in cen[k]]) for k in big])

k_out = OUT_W / W
near = cv2.dilate(walls, np.ones((23, 23), np.uint8)) > 0                     # the wood shows only along the tears ...
edge = cv2.dilate(255 - cv2.erode(frame, np.ones((25, 25), np.uint8)), np.ones((3, 3), np.uint8)) > 0       # ... and outside
wood = table & (near | edge)
wood = cv2.morphologyEx(wood.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)) > 0
big_im = cv2.resize(im, (OUT_W, OUT_H), interpolation=cv2.INTER_AREA)
pieces = []
wall_lab = cv2.dilate(walls, np.ones((3, 3), np.uint8)) > 0
for k in sorted(big, key=lambda q: cen[q][1]):
    m = (lab == k).astype(np.uint8)
    m = cv2.dilate(m, np.ones((3, 3), np.uint8))                              # the cut line itself (2 px) goes to both sides
    m[wood] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    nn, ll, ss, _ = cv2.connectedComponentsWithStats(m, connectivity=4)
    m = (ll == 1 + int(np.argmax(ss[1:, 4]))).astype(np.uint8) * 255          # one body, no crumbs
    a = cv2.GaussianBlur(cv2.resize(m, (OUT_W, OUT_H), interpolation=cv2.INTER_CUBIC), (0, 0), 1.6)
    a = np.clip((a.astype(np.float32) - 110) * (255 / 60.0), 0, 255).astype(np.uint8)          # smooth, slightly inside the edge
    ys, xs = np.nonzero(a)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    al = a[y0:y1, x0:x1]
    rgb = big_im[y0:y1, x0:x1, ::-1].copy()
    pieces.append(dict(box=(int(x0), int(y0), int(x1), int(y1)), c=(float(cen[k][0] * k_out), float(cen[k][1] * k_out)), rgb=rgb, a=al))
    print("pezzo", len(pieces) - 1, "centro", [round(float(v), 3) for v in (cen[k][0] / W, cen[k][1] / H)], "box", pieces[-1]["box"])
# the empty table: the real wood outside the photo; under it, wood from above and below mixed over the middle, with the
# board joints carried across from the margins
real = big_im[:, :, ::-1].astype(np.float32)
s1, s2 = int(185 * k_out), int(1425 * k_out)


def tiled(st):
    n_ = int(np.ceil(OUT_H / len(st))) + 1
    return np.concatenate([st if q % 2 == 0 else st[::-1] for q in range(n_)])[:OUT_H]


up, dn = tiled(real[:s1]), tiled(real[s2:])
lum = lambda x: float(x.mean())                                               # noqa: E731
w = np.linspace(0, 1, OUT_H, dtype=np.float32)
w = np.clip((w - 0.25) / 0.50, 0, 1); w = (w * w * (3 - 2 * w))[:, None, None]
syn = up * (1 - w) + dn * w
side = np.concatenate([real[:, 4:int(26 * k_out)], real[:, -int(24 * k_out):-4]], axis=1)      # margins, full height
prof = side.mean(axis=(1, 2))
base = cv2.GaussianBlur(prof[:, None], (0, 0), 60)[:, 0]
own = cv2.GaussianBlur(syn.mean(axis=(1, 2))[:, None], (0, 0), 60)[:, 0]
syn *= (base / own)[:, None, None]                                             # same light as the margins, row by row
for y0 in (320, 800, 1206):                                                    # the joints between the boards
    yc = int(y0 * k_out)
    yy = np.arange(yc - 26, yc + 26)
    q = np.clip(prof[yy] / base[yy], 0.25, 1.1)
    syn[yy] *= q[:, None, None]
m = cv2.dilate(frame, np.ones((27, 27), np.uint8)).astype(np.float32) / 255
m = cv2.GaussianBlur(cv2.resize(m, (OUT_W, OUT_H)), (0, 0), 14)[..., None]
T = np.clip(real * (1 - m) + syn * m, 0, 255).astype(np.uint8)
cv2.imwrite("/tmp/tavolo.jpg", cv2.resize(T, (450, 800), interpolation=cv2.INTER_AREA)[:, :, ::-1])
np.savez("/home/claude/v5/puzzle/foto4.npz", table=T, n=len(pieces), size=(OUT_W, OUT_H),
         **{f"rgb{i}": p["rgb"] for i, p in enumerate(pieces)}, **{f"a{i}": p["a"] for i, p in enumerate(pieces)},
         box=np.array([p["box"] for p in pieces]), c=np.array([p["c"] for p in pieces]))
print("salvati", len(pieces), "pezzi")
