"""Measure Vito on Vito_pose.png (rendered 22/12 from the original vito.py) -> vito_model.json, in sheet pixels
relative to the head centre. Used to redraw Vito identically after the workspace reset of 22/12."""
import json, numpy as np, cv2
from PIL import Image
IM = np.array(Image.open("/home/claude/vito_ref/Vito_pose.png").convert("RGB")).astype(int)
C = dict(OR=(245,130,40), CR=(255,248,238), TE=(20,150,140), YE=(255,210,63), LG=(40,40,70), WH=(255,255,255), INK=(24,14,56))
def m(col, box, tol=24):
    x0, y0, x1, y1 = box
    return (np.abs(IM[y0:y1, x0:x1] - np.array(col)).sum(2) <= tol)
def circle_fit(cxg, cyg):
    box = (cxg-75, cyg-62, cxg+75, cyg+72)
    mh = m(C["OR"], box) | m(C["CR"], box)
    P = []
    for yy in range(mh.shape[0]):
        y = yy + box[1]
        if not (cyg-45 < y < cyg+68): continue
        xs = np.nonzero(mh[yy])[0]
        if len(xs) > 40: P += [(xs.min()+box[0], y), (xs.max()+box[0], y)]
    P = np.array(P, float)
    A = np.c_[2*P[:,0], 2*P[:,1], np.ones(len(P))]; b = (P**2).sum(1)
    cx, cy, c = np.linalg.lstsq(A, b, rcond=None)[0]
    return cx, cy, float(np.sqrt(c+cx*cx+cy*cy))
cells = {}
names = ["idle/smile","talk/smile","point/grin","shock/shock","shrug/smile","think/smile","cheer/grin","hold/sly","point/sly","talk/worried"]
for i, n in enumerate(names):
    col, row = i % 5, i // 5
    cells[n] = circle_fit(160 + 320*col, 177 + 470*row)
for n, (cx, cy, r) in cells.items():
    print(f"{n:14s} centre ({cx:7.1f},{cy:6.1f}) r {r:5.1f}")
json.dump({n: v for n, v in cells.items()}, open("/home/claude/v5/cells.json", "w"))
