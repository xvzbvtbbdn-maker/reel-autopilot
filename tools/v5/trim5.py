"""Cut the paper margin some of Gemini's watercolours have (light beige border with a torn edge): shrink each side while
its outermost row or column still has paper in it, then 1% more. python3 trim5.py in.jpg out.jpg"""
import sys

import cv2
import numpy as np


def paper_mask(im):
    b, g, r = [im[..., i].astype(np.int16) for i in range(3)]
    return (r > 195) & (g > 182) & (b > 150) & (r - b > 10) & (r - b < 70)


def trim(src, dst):
    im = cv2.imread(src)
    m = paper_mask(im)
    h, w = m.shape
    t, bt, l, rt = 0, h, 0, w
    for _ in range(4 * max(h, w)):
        moved = False
        if m[t, l:rt].mean() > 0.004 and t < h * 0.12:
            t += 1; moved = True
        if m[bt - 1, l:rt].mean() > 0.004 and bt > h * 0.88:
            bt -= 1; moved = True
        if m[t:bt, l].mean() > 0.004 and l < w * 0.12:
            l += 1; moved = True
        if m[t:bt, rt - 1].mean() > 0.004 and rt > w * 0.88:
            rt -= 1; moved = True
        if not moved:
            break
    if (t, bt, l, rt) != (0, h, 0, w):
        dy, dx = int(h * 0.01), int(w * 0.01)
        t, bt, l, rt = t + dy, bt - dy, l + dx, rt - dx
    cv2.imwrite(dst, im[t:bt, l:rt], [cv2.IMWRITE_JPEG_QUALITY, 96])
    print(f"{src.rsplit('/', 1)[-1]}: {w}x{h} -> crop x {l}-{rt}, y {t}-{bt} ({rt - l}x{bt - t})")


if __name__ == "__main__":
    trim(sys.argv[1], sys.argv[2])
