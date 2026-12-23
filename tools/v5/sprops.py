"""Props for the story series (23/12/2026), in the same flat style as props5 (dark ink outlines)."""
import functools
import math

from PIL import Image, ImageDraw

import props5 as P

INK = (24, 14, 56)
GOLD, GOLD2 = (250, 200, 50), (214, 160, 30)
SS = 3


def _c(w, h):
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def _done(im, w, h):
    return im.resize((w, h), Image.LANCZOS)


@functools.lru_cache(maxsize=64)
def frame(kind="ettore", mood="smile", w=300, h=360):
    """framed portrait (gold frame) of a cast member"""
    import cast5
    im, g = _c(w, h)
    s = SS
    g.rounded_rectangle([0, 0, w * s - 1, h * s - 1], radius=22 * s, fill=GOLD, outline=INK, width=5 * s)
    g.rounded_rectangle([22 * s, 22 * s, (w - 22) * s, (h - 22) * s], radius=12 * s, fill=(232, 220, 200),
                        outline=INK, width=4 * s)
    out = _done(im, w, h)
    face = cast5.critter(kind, mood, height=int((h - 44) * 1.25))
    face = face.crop((0, 0, face.width, int((h - 44))))
    fw = w - 44
    face = face.resize((fw, int(face.height * fw / face.width)), Image.LANCZOS) if face.width > fw else face
    out.alpha_composite(face, ((w - face.width) // 2, 22))
    g2 = ImageDraw.Draw(out)
    g2.rounded_rectangle([20, 20, w - 21, h - 21], radius=12, outline=INK, width=4)
    return out


@functools.lru_cache(maxsize=64)
def tv(inner=None, mood="smile", w=420, h=330, on=True):
    """old TV on a small stand; inner = cast member shown on screen (None = play symbol)"""
    import cast5
    im, g = _c(w, h)
    s = SS
    g.rectangle([w * s // 2 - 30 * s, (h - 60) * s, w * s // 2 + 30 * s, (h - 18) * s], fill=(70, 60, 80), outline=INK,
                width=4 * s)
    g.rounded_rectangle([60 * s, (h - 26) * s, (w - 60) * s, (h - 2) * s], radius=10 * s, fill=(70, 60, 80),
                        outline=INK, width=4 * s)
    g.rounded_rectangle([0, 0, w * s - 1, (h - 56) * s], radius=28 * s, fill=(90, 70, 110), outline=INK, width=5 * s)
    scr = [26 * s, 24 * s, (w - 26) * s, (h - 82) * s]
    g.rounded_rectangle(scr, radius=18 * s, fill=(40, 60, 90) if on else (30, 30, 40), outline=INK, width=4 * s)
    out = _done(im, w, h)
    if on and inner:
        sw, sh = w - 52, h - 106
        face = cast5.critter(inner, mood, height=int(sh * 1.45))
        face = face.crop((0, 0, face.width, sh))
        mask = Image.new("L", (sw, sh), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, sw - 1, sh - 1], radius=18, fill=255)
        layer = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        layer.alpha_composite(face, ((sw - face.width) // 2, 0))
        out.paste(layer, (26, 24), Image.composite(layer.getchannel("A"), Image.new("L", (sw, sh), 0), mask))
        ImageDraw.Draw(out).rounded_rectangle([26, 24, w - 26, h - 82], radius=18, outline=INK, width=4)
    elif on:
        g2 = ImageDraw.Draw(out)
        cx, cy = w // 2, (h - 56) // 2
        g2.polygon([(cx - 26, cy - 34), (cx - 26, cy + 34), (cx + 34, cy)], fill=(255, 255, 255), outline=INK)
    return out


@functools.lru_cache(maxsize=16)
def key(size=150, color=GOLD):
    w, h = size, int(size * 0.5)
    im, g = _c(w, h)
    s = SS
    r = h * s * 0.42
    cx, cy = r + 6 * s, h * s / 2
    g.rectangle([cx, cy - 9 * s, w * s - 14 * s, cy + 9 * s], fill=color, outline=INK, width=4 * s)
    for x in (w * s - 30 * s, w * s - 54 * s):
        g.rectangle([x, cy, x + 14 * s, cy + 26 * s], fill=color, outline=INK, width=4 * s)
    g.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color, outline=INK, width=5 * s)
    g.ellipse([cx - r * 0.42, cy - r * 0.42, cx + r * 0.42, cy + r * 0.42], fill=(0, 0, 0, 0), outline=INK,
              width=4 * s)
    out = _done(im, w, h)
    return out


@functools.lru_cache(maxsize=8)
def safe(size=300):
    w, h = size, int(size * 1.05)
    im, g = _c(w, h)
    s = SS
    g.rounded_rectangle([0, 0, w * s - 1, h * s - 1], radius=24 * s, fill=(120, 130, 150), outline=INK, width=6 * s)
    g.rounded_rectangle([22 * s, 22 * s, (w - 22) * s, (h - 22) * s], radius=16 * s, fill=(150, 160, 180),
                        outline=INK, width=4 * s)
    cx, cy, r = w * s * 0.42, h * s * 0.5, w * s * 0.2
    g.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(200, 205, 215), outline=INK, width=5 * s)
    for i in range(12):
        a = math.radians(i * 30)
        g.line([cx + math.cos(a) * r * 0.7, cy + math.sin(a) * r * 0.7, cx + math.cos(a) * r * 0.9,
                cy + math.sin(a) * r * 0.9], fill=INK, width=3 * s)
    g.ellipse([cx - r * 0.25, cy - r * 0.25, cx + r * 0.25, cy + r * 0.25], fill=INK)
    g.rounded_rectangle([w * s * 0.72, cy - 50 * s, w * s * 0.8, cy + 50 * s], radius=8 * s, fill=GOLD,
                        outline=INK, width=4 * s)
    return _done(im, w, h)


@functools.lru_cache(maxsize=16)
def envelope(w=230, color=(250, 244, 230), seal=(210, 50, 60)):
    h = int(w * 0.62)
    im, g = _c(w, h)
    s = SS
    g.rounded_rectangle([0, 0, w * s - 1, h * s - 1], radius=12 * s, fill=color, outline=INK, width=5 * s)
    g.line([0, 0, w * s / 2, h * s * 0.56, w * s, 0], fill=INK, width=4 * s, joint="curve")
    g.line([0, h * s, w * s * 0.4, h * s * 0.44], fill=INK, width=3 * s)
    g.line([w * s, h * s, w * s * 0.6, h * s * 0.44], fill=INK, width=3 * s)
    r = 20 * s
    g.ellipse([w * s / 2 - r, h * s * 0.56 - r, w * s / 2 + r, h * s * 0.56 + r], fill=seal, outline=INK,
              width=4 * s)
    return _done(im, w, h)


@functools.lru_cache(maxsize=8)
def door(w=300, h=520, open_k=0.0):
    """door with light spilling out as it opens (open_k 0..1)"""
    im, g = _c(w, h)
    s = SS
    g.rectangle([0, 0, w * s - 1, h * s - 1], fill=(30, 22, 50), outline=INK, width=6 * s)
    if open_k > 0:
        g.rectangle([8 * s, 8 * s, int(8 * s + (w - 16) * s * open_k), (h - 8) * s], fill=(255, 226, 140))
    x0 = int(8 * s + (w - 16) * s * open_k)
    g.rectangle([x0, 8 * s, (w - 8) * s, (h - 8) * s], fill=(120, 74, 44), outline=INK, width=5 * s)
    for yy in (0.12, 0.55):
        g.rounded_rectangle([x0 + 30 * s, h * s * yy, (w - 38) * s, h * s * (yy + 0.32)], radius=10 * s,
                            outline=INK, width=4 * s)
    g.ellipse([(w - 60) * s, h * s * 0.5, (w - 36) * s, h * s * 0.5 + 24 * s], fill=GOLD, outline=INK, width=3 * s)
    return _done(im, w, h)


@functools.lru_cache(maxsize=8)
def clock_face(t="3:00", size=200):
    im, g = _c(size, size)
    s = SS
    g.ellipse([0, 0, size * s - 1, size * s - 1], fill=(250, 248, 240), outline=INK, width=7 * s)
    c = size * s / 2
    hh, mm = (int(x) for x in t.split(":"))
    for ang, ln, wd in (((hh % 12) * 30 + mm * 0.5, 0.26, 10), (mm * 6, 0.38, 7)):
        a = math.radians(ang - 90)
        g.line([c, c, c + math.cos(a) * size * s * ln, c + math.sin(a) * size * s * ln], fill=INK, width=wd * s)
    g.ellipse([c - 10 * s, c - 10 * s, c + 10 * s, c + 10 * s], fill=(220, 50, 60))
    return _done(im, size, size)


def money_tag(t="1.000.000 €", size=64):
    return P.label(t, P.YELLOW, size=size)
