"""Same clothes as in the published puntate (28/12/2026): recolours parts of Gemini's R23 pictures. Riccardo's jacket brown,
Elena's collar as the red scarf, Luca's sleeves denim. Polygons in px of the 756x1344 picture; ink lines stay dark.
python3 colori.py   (reads and rewrites hi/<name>.jpg, original kept as hi/<name>_orig.jpg)"""
import os

import cv2
import numpy as np

HI = "/home/claude/assets/sconosciuto/hi/"
DENIM, BROWN, RED = (-3.0, -17.0), (10.0, 24.0), (44.0, 27.0)

# name: [(polygon, (a, b) target, gain on L, offset on L, tolerance on colour distance or None)]
JOBS = {
    "ep11_s5_patto": [
        ([(249, 494), (258, 483), (266, 480), (281, 486), (284, 500), (283, 522), (290, 548), (301, 583), (296, 594), (283, 578),
          (268, 548), (252, 517), (247, 503)], RED, 1.25, 8, dict(lmax=92)),
        ([(327, 497), (338, 480), (346, 470), (356, 466), (366, 482), (374, 500), (383, 540), (384, 590), (390, 606), (398, 606), (402, 560),
          (400, 500), (396, 486), (402, 483), (414, 494), (425, 512), (436, 560), (446, 582), (459, 600), (463, 616), (452, 620),
          (440, 606), (428, 604), (414, 612), (404, 622), (396, 632), (385, 632), (360, 620), (346, 606), (322, 604), (312, 580),
          (300, 545), (294, 520), (297, 508), (312, 500)], BROWN, 1.45, 14, None)],
    "ep11_s6_recita": [
        ([(128, 404), (140, 392), (160, 398), (182, 410), (196, 424), (204, 440), (212, 470), (216, 520), (224, 560), (230, 590), (226, 610),
          (222, 640), (224, 656), (206, 662), (160, 664), (104, 652), (102, 600), (104, 560), (92, 540), (84, 510), (90, 470), (100, 440),
          (114, 424), (126, 416)], BROWN, 2.10, 20, dict(ink=(7, 9)))],
    "ep09_s5_cenere": [
        ([(416, 138), (428, 118), (446, 90), (470, 48), (486, 0), (756, 0), (756, 22), (700, 86), (652, 140), (636, 172), (600, 236), (580, 243),
          (540, 214), (500, 178), (460, 158), (418, 150)], DENIM, 1.15, 6, None)],
    "ep10_s8_ultima": [
        ([(0, 940), (34, 940), (80, 964), (120, 1000), (158, 1056), (163, 1080), (150, 1112), (120, 1150), (100, 1200), (86, 1270), (62, 1344),
          (0, 1344)], DENIM, 1.65, 20, None),
        ([(756, 962), (712, 966), (680, 980), (640, 1016), (600, 1064), (594, 1094), (606, 1130), (640, 1176), (652, 1210), (650, 1262), (676, 1310),
          (690, 1344), (756, 1344)], DENIM, 1.65, 20, None)],
    "ep11_s4_controluce": [
        ([(0, 968), (36, 942), (70, 950), (110, 974), (150, 1012), (164, 1036), (160, 1050), (174, 1082), (168, 1110), (140, 1150), (118, 1198), (96, 1220),
          (84, 1290), (56, 1344), (0, 1344)], DENIM, 1.25, 10, None),
        ([(756, 816), (728, 812), (690, 826), (650, 862), (612, 906), (606, 936), (622, 976), (668, 1040), (684, 1090), (720, 1150),
          (756, 1204)], DENIM, 1.25, 10, None)],
}


def recolour(im, poly, ab, gain, off, opt=None, feather=2.2):
    opt = opt or {}
    ink0, ink1 = opt.get("ink", (14.0, 26.0))
    h, w = im.shape[:2]
    s = w / 756.0
    m = np.zeros((h, w), np.uint8)
    cv2.fillPoly(m, [np.int32(np.round(np.float32(poly) * s))], 255, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), feather * s * 0.5).astype(np.float32) / 255.0
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32)
    L = lab[..., 0]
    if "lmax" in opt:                                              # only the dark cloth, not the light one next to it
        soft = cv2.GaussianBlur(L, (0, 0), 1.6 * s)
        m = m * np.clip((opt["lmax"] - soft) / 10.0, 0, 1)
    if "cmax" in opt:                                              # only the grey cloth: skin and wood have more colour
        c = cv2.GaussianBlur(np.hypot(lab[..., 1] - 128, lab[..., 2] - 128), (0, 0), 1.0 * s)
        m = m * np.clip((opt["cmax"] - c) / 4.0, 0, 1)
    body = np.clip((L - ink0) / ink1, 0, 1)                       # ink lines stay ink
    L2 = L + body * (L * (gain - 1) + off)
    sat = 0.35 + 0.65 * np.clip(L2 / 110.0, 0, 1)                  # shadows less coloured
    a2 = 128 + (lab[..., 1] - 128) * 0.15 + ab[0] * sat * body
    b2 = 128 + (lab[..., 2] - 128) * 0.15 + ab[1] * sat * body
    out = np.dstack([L * (1 - m) + L2 * m, lab[..., 1] * (1 - m) + a2 * m, lab[..., 2] * (1 - m) + b2 * m])
    return cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)


if __name__ == "__main__":
    for n, jobs in JOBS.items():
        o = HI + n + "_orig.jpg"
        if not os.path.exists(o):
            os.rename(HI + n + ".jpg", o)
        im = cv2.imread(o)
        for poly, ab, g, off, opt in jobs:
            im = recolour(im, poly, ab, g, off, opt)
        cv2.imwrite(HI + n + ".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 95])
        print(n)
