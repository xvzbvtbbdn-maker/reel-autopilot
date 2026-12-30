"""python3 anteprima.py specs/<spec>.py out.jpg [cols]: the framing of every shot (start and end) before the voice exists, with the
badge and the caption band drawn in, straight from the pictures."""
import importlib.util
import sys

import cv2
import numpy as np

import render5 as R

p, out, cols = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 9
sp = importlib.util.spec_from_file_location("s", p); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
S = m.SPEC; ims = []
for k, shs in S["shots"].items():
    pic = None
    for i, sh in enumerate(shs):
        pic = S["pics"][sh[1]] if sh[1] else (pic or last)
        last = pic
        n = len([x for x in S["lines"][k].split("|")])
        a, b = (R.cam_frame(pic, f) for f in sh[2:4])
        for f in (a, b):
            cv2.rectangle(f, (135, 262), (870, 328), (215, 40, 45), -1)
            cv2.rectangle(f, (90, 1150), (990, 1255), (255, 255, 255), 5)
        c = np.hstack([cv2.resize(x, (180, 320), interpolation=cv2.INTER_AREA) for x in (a, b)])
        cv2.putText(c, f"{k}.{sh[0]}/{n - 1}", (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (255, 255, 0), 2)
        cv2.rectangle(c, (0, 0), (359, 319), (0, 0, 0), 1); ims.append(c)
while len(ims) % cols:
    ims.append(np.zeros_like(ims[0]))
cv2.imwrite(out, np.vstack([np.hstack(ims[j:j + cols]) for j in range(0, len(ims), cols)])[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
print(len(ims), "inquadrature")
