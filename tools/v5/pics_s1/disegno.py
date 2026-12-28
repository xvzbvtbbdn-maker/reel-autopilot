"""Turns a photographic picture into the ink-and-watercolour look of the series (28/12/2026: part of Gemini's R23 came as
photographs): edge-preserving flat washes, ink outlines (XDoG on the smoothed picture), light paper grain.
python3 disegno.py in.jpg out.jpg [ink 0-1] [wash 0-1]"""
import sys

import cv2
import numpy as np


def xdog(g, s, k=1.6, p=22.0, eps=0.62, phi=9.0):
    a, b = cv2.GaussianBlur(g, (0, 0), s), cv2.GaussianBlur(g, (0, 0), s * k)
    d = (1 + p) * a - p * b
    return np.where(d >= eps, 1.0, 1.0 + np.tanh(phi * (d - eps))).astype(np.float32)


def run(src, dst, ink=0.75, wash=1.0, seed=2):
    im = cv2.imread(src)
    h, w = im.shape[:2]
    s = w / 756.0
    lo = cv2.resize(im, (1134, int(round(1134 * h / w))), interpolation=cv2.INTER_AREA)
    f = lo
    for _ in range(2):
        f = cv2.edgePreservingFilter(f, flags=1, sigma_s=22, sigma_r=0.22 * wash + 0.05)
    f = cv2.bilateralFilter(f, 7, 28, 5)
    # soft posterised washes: luminance gently pulled to a few levels, like layers of watercolour
    lab = cv2.cvtColor(f, cv2.COLOR_BGR2LAB).astype(np.float32)
    L = lab[..., 0]
    q = 20.0
    st = np.round(L / q) * q
    lab[..., 0] = L * 0.68 + (st + (L - st) * 0.35) * 0.32
    lab[..., 1:] = 128 + (lab[..., 1:] - 128) * 1.10
    f = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    f = cv2.resize(f, (w, h), interpolation=cv2.INTER_CUBIC)
    # ink: outlines from the smoothed picture, thinner where the drawing is light
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    e = xdog(g, 0.9 * s, eps=0.0, phi=14.0) if False else None
    gg = cv2.GaussianBlur(g, (0, 0), 0.9 * s)
    d = gg - cv2.GaussianBlur(g, (0, 0), 0.9 * s * 1.8)
    line = np.clip((-d - 0.010) / 0.040, 0, 1)
    line = cv2.GaussianBlur(line.astype(np.float32), (0, 0), 0.35 * s)
    f = f.astype(np.float32) * (1 - ink * line[..., None] * 0.85) + np.float32([26, 24, 30]) * ink * line[..., None] * 0.25
    rnd = np.random.default_rng(seed)
    n = cv2.resize(rnd.normal(0, 1, (h // 2, w // 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
    b = cv2.resize(rnd.normal(0, 1, (h // 60, w // 60)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    f = f * (1 + 0.012 * n + 0.012 * b)[..., None]
    cv2.imwrite(dst, np.clip(f + 0.5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])


if __name__ == "__main__":
    a = sys.argv
    run(a[1], a[2], float(a[3]) if len(a) > 3 else 0.75, float(a[4]) if len(a) > 4 else 1.0)
