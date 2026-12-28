"""Puntata 6, il riflesso: la foto e' del 2013, quindi Riccardo ha 31 anni come nella foto del liceo (Gemini lo ha disegnato
a 44, con la barba grigia). Barba e baffi tornano scuri, le rughe si ammorbidiscono; neo, occhi e sorriso restano.
python3 giovane.py in.jpg out.jpg"""
import sys

import cv2
import numpy as np


def poly(shape, pts, feather):
    h, w = shape[:2]
    m = np.zeros((h, w), np.uint8)
    cv2.fillPoly(m, [np.int32([(x / 756 * w, y / 1344 * h) for x, y in pts])], 255, cv2.LINE_AA)
    k = int(feather / 756 * w) | 1
    return cv2.GaussianBlur(m, (k, k), 0).astype(np.float32) / 255.0


def run(src, dst):
    im = cv2.imread(src)
    h, w = im.shape[:2]
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32)
    L, a, b = lab[..., 0], lab[..., 1] - 128, lab[..., 2] - 128
    chroma = np.sqrt(a * a + b * b)

    # --- beard and moustache: grey strands (low chroma) become dark brown
    beard = poly(im.shape, [(86, 640), (104, 690), (128, 700), (150, 676), (186, 668), (232, 676), (252, 690), (276, 655),
                            (290, 640), (287, 700), (268, 742), (236, 778), (188, 792), (146, 782), (112, 748), (92, 700)], 15)
    lips = poly(im.shape, [(146, 706), (190, 702), (240, 706), (222, 720), (190, 724), (160, 718)], 7)
    mole = np.zeros((h, w), np.float32)
    cv2.circle(mole, (int(226 / 756 * w), int(740 / 1344 * h)), int(7 / 756 * w), 1.0, -1, cv2.LINE_AA)
    face = poly(im.shape, [(60, 600), (288, 600), (288, 655), (285, 676), (280, 692), (274, 710), (267, 726), (257, 743),
                           (240, 764), (222, 782), (196, 791), (150, 791), (118, 768), (96, 736), (84, 700), (60, 690)], 3)
    beard = beard * face                                              # never the van behind him
    grey = np.clip((27.0 - chroma) / 9.0, 0, 1)                       # hair, not skin
    grey = cv2.GaussianBlur(grey, (0, 0), 1.6 * w / 756)
    m = beard * (1 - lips) * (1 - mole) * grey
    L2 = 26 + (L - 26) * 0.42                                         # squeezes the light strands down
    L = L * (1 - m) + np.minimum(L, L2) * m
    a = a * (1 - m) + (a * 0.4 + 6.0) * m
    b = b * (1 - m) + (b * 0.4 + 9.0) * m

    # --- side hair with grey strands
    side = np.maximum(poly(im.shape, [(72, 640), (90, 640), (92, 704), (78, 704)], 7),
                      poly(im.shape, [(279, 600), (288, 600), (289, 655), (281, 668)], 5))
    g2 = side * np.clip((24.0 - chroma) / 9.0, 0, 1) * np.clip((190.0 - L) / 25.0, 0, 1)
    L = L * (1 - g2) + np.minimum(L, 30 + (L - 30) * 0.45) * g2

    lab2 = np.dstack([np.clip(L, 0, 255), np.clip(a + 128, 0, 255), np.clip(b + 128, 0, 255)]).astype(np.uint8)
    out = cv2.cvtColor(lab2, cv2.COLOR_LAB2BGR)

    # --- wrinkles: forehead, crow's feet, under the eyes, cheeks (eyes, brows, nose and mouth stay sharp)
    skin = np.maximum.reduce([
        poly(im.shape, [(98, 545), (128, 526), (200, 520), (262, 534), (282, 562), (270, 572), (232, 574), (196, 582), (168, 574), (130, 576), (104, 584)], 11),
        poly(im.shape, [(84, 590), (104, 592), (108, 622), (88, 636)], 9),
        poly(im.shape, [(272, 590), (294, 586), (292, 634), (272, 624)], 9),
        poly(im.shape, [(112, 624), (164, 624), (160, 650), (120, 664), (104, 650)], 9),
        poly(im.shape, [(220, 620), (276, 620), (282, 650), (262, 664), (226, 650)], 9)])
    s = w / 756
    small = cv2.resize(out, None, fx=1 / s, fy=1 / s, interpolation=cv2.INTER_AREA)
    sm = small
    for _ in range(3):
        sm = cv2.bilateralFilter(sm, 9, 46, 6)
    sm = cv2.medianBlur(sm, 5)
    sm = cv2.resize(sm, (w, h), interpolation=cv2.INTER_CUBIC)
    k = (skin * 0.72)[..., None]
    out = (out.astype(np.float32) * (1 - k) + sm.astype(np.float32) * k + 0.5).astype(np.uint8)
    cv2.imwrite(dst, out, [cv2.IMWRITE_JPEG_QUALITY, 95])


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2])
