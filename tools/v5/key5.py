"""Green-screen key for Gemini's Vito poses (24/12/2026): alpha from how much green beats red and blue, green spill
pulled out at the edges, specks removed, cropped to the figure. Writes <name>.png (RGBA) and anchors.json
(feet point = bottom of the figure, x between the boots).
python3 key5.py in_green.jpg ... --out DIR"""
import json
import os
import sys

import cv2
import numpy as np


def key(src):
    im = cv2.imread(src, cv2.IMREAD_COLOR)[:, :, ::-1].astype(np.float32)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    spill = g - np.maximum(r, b)
    a = 1.0 - np.clip((spill - 28.0) / (105.0 - 28.0), 0, 1)
    # keep the figure: the largest opaque component (drops JPEG specks in the green)
    solid = (a > 0.5).astype(np.uint8)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(solid, 8)
    if n > 1:
        big = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        keep = (lab == big).astype(np.uint8)
        keep = cv2.dilate(keep, np.ones((5, 5), np.uint8))
        a = a * keep
    # edges: one pixel in, softened, so no green rim is left
    a8 = (a * 255).astype(np.uint8)
    a8 = cv2.erode(a8, np.ones((3, 3), np.uint8))
    a8 = cv2.GaussianBlur(a8, (0, 0), 0.8)
    near = cv2.dilate((a8 < 250).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    g2 = np.where(near & (spill > 0), np.maximum(r, b), g)
    rgb = np.stack([r, g2, b], -1).clip(0, 255).astype(np.uint8)
    out = np.dstack([rgb, a8])
    ys, xs = np.where(a8 > 6)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    out = out[y0:y1, x0:x1]
    # feet: centre of the opaque pixels in the lowest 3% of the figure
    hh = out.shape[0]
    low = out[int(hh * 0.97):, :, 3] > 128
    fx = float(np.mean(np.where(low)[1])) if low.any() else out.shape[1] / 2
    return out, (fx, float(hh))


if __name__ == "__main__":
    args = sys.argv[1:]
    od = args[args.index("--out") + 1]
    srcs = [x for x in args if x.endswith(".jpg") or x.endswith(".png")]
    os.makedirs(od, exist_ok=True)
    anc = {}
    for s in srcs:
        name = os.path.basename(s).replace("_green", "").rsplit(".", 1)[0]
        out, (fx, fy) = key(s)
        cv2.imwrite(os.path.join(od, name + ".png"), cv2.cvtColor(out, cv2.COLOR_RGBA2BGRA))
        anc[name] = dict(w=out.shape[1], h=out.shape[0], feet_x=round(fx, 1), feet_y=fy)
        print(name, out.shape[1], "x", out.shape[0], "feet x", round(fx, 1))
    json.dump(anc, open(os.path.join(od, "anchors.json"), "w"), indent=1)
