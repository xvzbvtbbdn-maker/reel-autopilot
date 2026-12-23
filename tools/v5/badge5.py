"""Narrator badge (24/12/2026): Vito's bust from one of Gemini's poses in a round medieval medallion, for story reels
where a full-size Vito would stand over the characters. badge(pose_png, d) -> RGBA PIL image d x d (+ shadow room)."""
import functools
import math

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


CROP = {"indica": (0.50, 0.66)}                  # pose: (side / figure height, head position): the pointing hand shows


@functools.lru_cache(maxsize=16)
def badge(path, d=240):
    fig = Image.open(path).convert("RGBA")
    a = np.asarray(fig.getchannel("A"))
    H = fig.height
    rows = a[: int(H * 0.13)] > 128
    hx = float(np.mean(np.where(rows)[1])) if rows.any() else fig.width / 2
    kind = path.rsplit("vito_", 1)[-1][:-4]
    fs, hp = CROP.get(kind, (0.43, 0.52))
    side = int(H * fs)
    left, top = int(hx - side * hp), int(-H * 0.02)
    bust = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    bust.alpha_composite(fig, (-left, -top))
    ss = 3                                         # drawn at 3x, then reduced: smooth edges
    D = d * ss
    pad = int(D * 0.10)
    out = Image.new("RGBA", (D + 2 * pad, D + 2 * pad), (0, 0, 0, 0))
    cx = cy = pad + D / 2
    R = D / 2
    # shadow
    sh = Image.new("L", out.size, 0)
    ImageDraw.Draw(sh).ellipse((cx - R + 10, cy - R + 18, cx + R + 10, cy + R + 18), fill=150)
    sh = sh.filter(ImageFilter.GaussianBlur(D * 0.04))
    out.paste((10, 6, 4, 255), (0, 0), sh)
    # parchment disc with a warm centre
    yy, xx = np.mgrid[0:out.size[1], 0:out.size[0]].astype(np.float32)
    r = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / R
    c0, c1 = np.array([238, 222, 186], np.float32), np.array([176, 140, 92], np.float32)
    disc = c0 * (1 - np.clip(r, 0, 1)[..., None] ** 1.6) + c1 * np.clip(r, 0, 1)[..., None] ** 1.6
    inner = R * 0.86
    m = (np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) <= inner).astype(np.uint8) * 255
    disc_im = Image.fromarray(np.dstack([disc.astype(np.uint8), m]), "RGBA")
    out.alpha_composite(disc_im)
    # the bust, clipped to the inner circle
    b = bust.resize((int(inner * 2.02), int(inner * 2.02)), Image.LANCZOS)
    layer = Image.new("RGBA", out.size, (0, 0, 0, 0))
    layer.alpha_composite(b, (int(cx - b.width / 2), int(cy - inner * 0.98)))
    la = np.asarray(layer).copy()
    la[..., 3] = (la[..., 3].astype(np.uint16) * m // 255).astype(np.uint8)
    out.alpha_composite(Image.fromarray(la, "RGBA"))
    # gold ring with dark ink edges and small studs
    dr = ImageDraw.Draw(out)
    w = int(R * 0.14)
    dr.ellipse((cx - R, cy - R, cx + R, cy + R), outline=(46, 28, 14, 255), width=int(ss * 3))
    dr.ellipse((cx - R + ss * 3, cy - R + ss * 3, cx + R - ss * 3, cy + R - ss * 3), outline=(201, 158, 72, 255),
               width=w - ss * 5)
    dr.ellipse((cx - inner - ss * 2, cy - inner - ss * 2, cx + inner + ss * 2, cy + inner + ss * 2),
               outline=(46, 28, 14, 255), width=int(ss * 3))
    for i in range(12):
        ang = 2 * math.pi * i / 12
        rr = (R + inner) / 2
        px, py = cx + rr * math.cos(ang), cy + rr * math.sin(ang)
        q = ss * 4.5
        dr.ellipse((px - q, py - q, px + q, py + q), fill=(250, 224, 150, 255), outline=(70, 44, 20, 255), width=ss)
    return out.resize((out.width // ss, out.height // ss), Image.LANCZOS)
