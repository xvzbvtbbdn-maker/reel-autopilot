"""Flat props in Vito's style (dark outlines, saturated colours), drawn at 2x and reduced. All cached.
Every function returns an RGBA PIL image; the reel places it with ctx.put(img, cx, cy, s)."""
import functools
import math

from PIL import Image, ImageDraw, ImageFont

INK = (24, 14, 56)
FONT = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
RED, GREEN, BLUE, YELLOW = (238, 64, 84), (40, 186, 110), (52, 140, 235), (255, 210, 63)
PINK, ORANGE, PURPLE, TEAL = (255, 120, 170), (245, 130, 40), (140, 90, 230), (20, 150, 140)
WHITE, CREAM, GREY = (255, 255, 255), (255, 248, 238), (200, 205, 220)


def _canvas(w, h):
    im = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def _done(im):
    return im.resize((im.width // 2, im.height // 2), Image.LANCZOS)


@functools.lru_cache(maxsize=64)
def font(size):
    return ImageFont.truetype(FONT, size)


def _fit_font(d, text, max_w, size):
    while size > 14 and d.textlength(text, font=font(size)) > max_w:
        size -= 2
    return font(size)


@functools.lru_cache(maxsize=256)
def text(t, size=60, fill=WHITE, stroke=8, stroke_fill=INK, max_w=980):
    f = font(size)
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    while size > 16 and probe.textlength(t, font=f) > max_w:
        size -= 2; f = font(size)
    l, tp, r, b = probe.textbbox((0, 0), t, font=f, stroke_width=stroke)
    im = Image.new("RGBA", (r - l + 4, b - tp + 4), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((2 - l, 2 - tp), t, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return im


@functools.lru_cache(maxsize=64)
def label(t, bg=YELLOW, fg=INK, size=44, pad=22):
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    f = font(size * 2)
    l, tp, r, b = probe.textbbox((0, 0), t, font=f)
    w, h = (r - l) // 2 + pad * 2, (b - tp) // 2 + pad + 8
    im, d = _canvas(w, h)
    d.rounded_rectangle([4, 4, w * 2 - 4, h * 2 - 4], radius=h, fill=bg, outline=INK, width=7)
    d.text((w, h + 1), t, font=f, fill=fg, anchor="mm")
    return _done(im)


@functools.lru_cache(maxsize=32)
def gift(w=220, h=180, box=RED, ribbon=YELLOW, lid=True):
    im, d = _canvas(w + 20, h + 70)
    W2, H2 = (w + 20) * 2, (h + 70) * 2
    x0, x1 = 20, W2 - 20
    top = 70 * 2
    d.rectangle([x0 + 14, top + 30, x1 - 14, H2 - 8], fill=box, outline=INK, width=9)
    if lid:
        d.rectangle([x0, top, x1, top + 54], fill=box, outline=INK, width=9)
    cx = W2 // 2
    rw = max(26, w // 6)
    d.rectangle([cx - rw, top, cx + rw, H2 - 8], fill=ribbon, outline=INK, width=7)
    for sgn in (-1, 1):
        d.ellipse([cx + sgn * 10 - (60 if sgn < 0 else 0) - 30, top - 80, cx + sgn * 10 + (0 if sgn < 0 else 60) + 30, top + 10],
                  fill=ribbon, outline=INK, width=8)
    d.ellipse([cx - 22, top - 34, cx + 22, top + 12], fill=ribbon, outline=INK, width=8)
    return _done(im)


@functools.lru_cache(maxsize=32)
def tag(t="$242", color=YELLOW, w=250, h=130, fg=INK):
    im, d = _canvas(w + 40, h + 40)
    pts = [(40, 40 + h), (40 + 60, 40), (40 + w * 2, 40), (40 + w * 2, 40 + h * 2 - 0), (40 + 60, 40 + h * 2)]
    pts = [(40, 40 + h), (100, 40), (40 + w * 2, 40), (40 + w * 2, 40 + h * 2), (100, 40 + h * 2)]
    d.polygon(pts, fill=color, outline=INK)
    d.line(pts + [pts[0]], fill=INK, width=9, joint="curve")
    d.ellipse([92, 40 + h - 20, 132, 40 + h + 20], fill=CREAM, outline=INK, width=7)
    f = _fit_font(d, t, w * 2 - 180, int(h * 1.05))
    d.text((40 + w + 50, 40 + h + 4), t, font=f, fill=fg, anchor="mm")
    return _done(im)


@functools.lru_cache(maxsize=8)
def player(w=200, h=320):
    im, d = _canvas(w, h)
    W2, H2 = w * 2, h * 2
    d.rounded_rectangle([6, 6, W2 - 6, H2 - 6], radius=60, fill=(60, 64, 90), outline=INK, width=10)
    d.rounded_rectangle([40, 40, W2 - 40, H2 // 2 - 10], radius=24, fill=(120, 210, 255), outline=INK, width=8)
    for i in range(3):          # bars on the screen
        bx = 90 + i * 70
        bh = (90, 150, 110)[i]
        d.rectangle([bx, H2 // 2 - 40 - bh, bx + 40, H2 // 2 - 40], fill=WHITE)
    cx, cy, r = W2 // 2, int(H2 * 0.74), int(w * 0.62)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(235, 238, 248), outline=INK, width=9)
    tri = [(cx - 22, cy - 34), (cx - 22, cy + 34), (cx + 36, cy)]
    d.polygon(tri, fill=(60, 64, 90))
    return _done(im)


@functools.lru_cache(maxsize=8)
def note(color=PURPLE, size=120):
    im, d = _canvas(size, size)
    s = size * 2
    d.ellipse([s * 0.10, s * 0.62, s * 0.42, s * 0.88], fill=color, outline=INK, width=8)
    d.ellipse([s * 0.56, s * 0.52, s * 0.88, s * 0.78], fill=color, outline=INK, width=8)
    d.rectangle([s * 0.36, s * 0.16, s * 0.42, s * 0.76], fill=INK)
    d.rectangle([s * 0.82, s * 0.06, s * 0.88, s * 0.66], fill=INK)
    d.polygon([(s * 0.36, s * 0.16), (s * 0.88, s * 0.06), (s * 0.88, s * 0.20), (s * 0.36, s * 0.30)], fill=INK)
    return _done(im)


@functools.lru_cache(maxsize=16)
def person(color=BLUE, size=120, hl=False):
    im, d = _canvas(size, int(size * 1.4))
    s = size * 2
    if hl:
        d.ellipse([0, 0, s, s * 1.4], fill=(255, 210, 63, 120))
    d.ellipse([s * 0.30, s * 0.12, s * 0.70, s * 0.52], fill=(255, 214, 170), outline=INK, width=8)
    d.rounded_rectangle([s * 0.16, s * 0.58, s * 0.84, s * 1.36], radius=int(s * 0.28), fill=color, outline=INK, width=8)
    return _done(im)


@functools.lru_cache(maxsize=4)
def brain(size=260):
    """brain seen from above: two lobed halves, a middle line and folds (no face-like marks)."""
    im, d = _canvas(size, int(size * 0.86))
    s = size * 2
    h = s * 0.86
    lobes = []
    for side in (-1, 1):
        cx = s / 2 + side * s * 0.215
        for a, rr in ((-1.9, 0.15), (-1.2, 0.17), (-0.4, 0.17), (0.4, 0.17), (1.2, 0.16), (1.9, 0.14)):
            x = cx + side * math.sin(a) * s * 0.0 + math.cos(a) * s * 0.11 * side
            y = h / 2 + math.sin(a) * h * 0.30
            lobes.append((x, y, s * rr))
        lobes.append((cx, h / 2, s * 0.20))
    for x, y, r in lobes:
        d.ellipse([x - r - 9, y - r - 9, x + r + 9, y + r + 9], fill=INK)
    for x, y, r in lobes:
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 150, 185))
    d.line([(s / 2, h * 0.10), (s / 2, h * 0.90)], fill=INK, width=10)
    folds = [((0.30, 0.22), (0.20, 0.30), (0.30, 0.38)), ((0.36, 0.48), (0.24, 0.55), (0.34, 0.64)),
             ((0.30, 0.74), (0.20, 0.80), (0.32, 0.86)), ((0.42, 0.30), (0.40, 0.40), (0.44, 0.46))]
    for side in (0, 1):
        for p0, p1, p2 in folds:
            pts = []
            for i in range(17):
                t = i / 16
                x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
                y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
                if side:
                    x = 1 - x
                pts.append((x * s, y * h))
            d.line(pts, fill=(196, 70, 120), width=9, joint="curve")
    return _done(im)


@functools.lru_cache(maxsize=16)
def sign(kind="+", color=YELLOW, size=110):
    im, d = _canvas(size, size)
    s = size * 2
    w = int(s * 0.2)
    if kind in "+=x":
        if kind == "+":
            rects = [(s * 0.4, s * 0.1, s * 0.6, s * 0.9), (s * 0.1, s * 0.4, s * 0.9, s * 0.6)]
        elif kind == "=":
            rects = [(s * 0.1, s * 0.22, s * 0.9, s * 0.42), (s * 0.1, s * 0.58, s * 0.9, s * 0.78)]
        else:
            rects = []
        for r in rects:
            d.rounded_rectangle(r, radius=12, fill=color, outline=INK, width=9)
        if kind == "x":
            for a, b in (((0.18, 0.18), (0.82, 0.82)), ((0.82, 0.18), (0.18, 0.82))):
                d.line([(s * a[0], s * a[1]), (s * b[0], s * b[1])], fill=INK, width=w + 18)
            for a, b in (((0.18, 0.18), (0.82, 0.82)), ((0.82, 0.18), (0.18, 0.82))):
                d.line([(s * a[0], s * a[1]), (s * b[0], s * b[1])], fill=color, width=w)
    elif kind == "v":
        pts = [(s * 0.12, s * 0.52), (s * 0.40, s * 0.80), (s * 0.90, s * 0.20)]
        d.line(pts, fill=INK, width=w + 18, joint="curve")
        d.line(pts, fill=color, width=w, joint="curve")
    elif kind == "?":
        d.text((s / 2, s / 2), "?", font=font(int(s * 0.9)), fill=color, anchor="mm", stroke_width=10, stroke_fill=INK)
    return _done(im)


@functools.lru_cache(maxsize=16)
def arrow(length=220, color=YELLOW, angle=0, width=46):
    L, w = length * 2, width * 2
    im = Image.new("RGBA", (L + 40, w * 2 + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cy = w + 20
    pts = [(20, cy - w * 0.32), (L - w * 0.9, cy - w * 0.32), (L - w * 0.9, cy - w * 0.8), (L + 20, cy),
           (L - w * 0.9, cy + w * 0.8), (L - w * 0.9, cy + w * 0.32), (20, cy + w * 0.32)]
    d.polygon(pts, fill=color)
    d.line(pts + [pts[0]], fill=INK, width=9, joint="curve")
    im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    return im.resize((im.width // 2, im.height // 2), Image.LANCZOS)


@functools.lru_cache(maxsize=16)
def tray(lab="75% MAGRA", lab_color=GREEN, w=330, h=210):
    """meat tray with a big readable label strip."""
    im, d = _canvas(w, h)
    W2, H2 = w * 2, h * 2
    d.rounded_rectangle([6, 6, W2 - 6, H2 - 6], radius=46, fill=(245, 246, 250), outline=INK, width=10)
    d.rounded_rectangle([40, 36, W2 - 40, int(H2 * 0.58)], radius=50, fill=(214, 68, 78), outline=INK, width=8)
    for i in range(6):            # marbling
        x = 90 + i * (W2 - 180) / 5
        y0 = 60 + (i % 3) * 22
        d.arc([x - 40, y0, x + 50, y0 + 80], 200, 330, fill=(255, 222, 222), width=9)
    sw, sh = int(W2 * 0.86), int(H2 * 0.30)
    sx, sy = (W2 - sw) // 2, int(H2 * 0.63)
    d.rounded_rectangle([sx, sy, sx + sw, sy + sh], radius=22, fill=lab_color, outline=INK, width=8)
    f = _fit_font(d, lab, sw - 36, int(sh * 0.78))
    d.text((W2 // 2, sy + sh // 2 + 2), lab, font=f, fill=WHITE, anchor="mm", stroke_width=6, stroke_fill=INK)
    return _done(im)


@functools.lru_cache(maxsize=16)
def stars(n=4, of=5, size=70, color=YELLOW):
    im, d = _canvas(size * of, size)
    s = size * 2
    for i in range(of):
        cx, cy = s * i + s / 2, s / 2
        pts = []
        for k in range(10):
            r = s * (0.46 if k % 2 == 0 else 0.20)
            a = -math.pi / 2 + k * math.pi / 5
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        d.polygon(pts, fill=color if i < n else (210, 212, 228))
        d.line(pts + [pts[0]], fill=INK, width=7, joint="curve")
    return _done(im)


@functools.lru_cache(maxsize=16)
def bar(h_frac=0.7, color=GREEN, w=120, hmax=360):
    hh = max(12, int(hmax * h_frac))
    im, d = _canvas(w, hh)
    d.rounded_rectangle([6, 6, w * 2 - 6, hh * 2 - 6], radius=24, fill=color, outline=INK, width=9)
    return _done(im)


@functools.lru_cache(maxsize=16)
def bubble(t="MAGRA", fill=WHITE, fg=INK, w=300, h=150, tail_left=True):
    im, d = _canvas(w, h + 40)
    W2, H2 = w * 2, h * 2
    d.rounded_rectangle([6, 6, W2 - 6, H2 - 6], radius=60, fill=fill, outline=INK, width=9)
    tx = 90 if tail_left else W2 - 90
    d.polygon([(tx - 30, H2 - 12), (tx + 30, H2 - 12), (tx - (10 if tail_left else -10) * 6, H2 + 70)], fill=fill)
    d.line([(tx - 30, H2 - 6), (tx - (10 if tail_left else -10) * 6, H2 + 70), (tx + 30, H2 - 6)], fill=INK, width=9)
    f = _fit_font(d, t, W2 - 70, 96)
    d.text((W2 // 2, H2 // 2), t, font=f, fill=fg, anchor="mm")
    return _done(im)


@functools.lru_cache(maxsize=8)
def face_icon(happy=True, size=110, color=YELLOW):
    im, d = _canvas(size, size)
    s = size * 2
    d.ellipse([8, 8, s - 8, s - 8], fill=color, outline=INK, width=9)
    for x in (0.36, 0.64):
        d.ellipse([s * x - 12, s * 0.38 - 16, s * x + 12, s * 0.38 + 16], fill=INK)
    if happy:
        d.arc([s * 0.28, s * 0.40, s * 0.72, s * 0.76], 20, 160, fill=INK, width=10)
    else:
        d.arc([s * 0.30, s * 0.62, s * 0.70, s * 0.90], 200, 340, fill=INK, width=10)
    return _done(im)


@functools.lru_cache(maxsize=8)
def bin_(size=200, color=(120, 130, 150)):
    """trash bin."""
    im, d = _canvas(size, int(size * 1.15))
    s = size * 2
    h = s * 1.15
    d.polygon([(s * 0.16, h * 0.22), (s * 0.84, h * 0.22), (s * 0.76, h * 0.96), (s * 0.24, h * 0.96)], fill=color)
    d.line([(s * 0.16, h * 0.22), (s * 0.84, h * 0.22), (s * 0.76, h * 0.96), (s * 0.24, h * 0.96), (s * 0.16, h * 0.22)],
           fill=INK, width=10, joint="curve")
    for x in (0.36, 0.5, 0.64):
        d.line([(s * x, h * 0.32), (s * (x + (0.5 - x) * 0.12), h * 0.86)], fill=INK, width=8)
    d.rounded_rectangle([s * 0.08, h * 0.12, s * 0.92, h * 0.22], radius=12, fill=color, outline=INK, width=9)
    d.rounded_rectangle([s * 0.40, h * 0.04, s * 0.60, h * 0.12], radius=10, fill=color, outline=INK, width=8)
    return _done(im)


@functools.lru_cache(maxsize=8)
def clock(size=170, t="20 MIN"):
    im, d = _canvas(size, int(size * 1.35))
    s = size * 2
    d.ellipse([10, 10, s - 10, s - 10], fill=WHITE, outline=INK, width=12)
    for k in range(12):
        a = k * math.pi / 6
        r0, r1 = s * 0.36, s * 0.42
        d.line([(s / 2 + r0 * math.sin(a), s / 2 - r0 * math.cos(a)), (s / 2 + r1 * math.sin(a), s / 2 - r1 * math.cos(a))],
               fill=INK, width=8)
    d.line([(s / 2, s / 2), (s / 2, s * 0.2)], fill=INK, width=12)
    d.line([(s / 2, s / 2), (s * 0.5 + s * 0.26 * math.sin(math.pi * 2 / 3), s * 0.5 - s * 0.26 * math.cos(math.pi * 2 / 3))],
           fill=RED, width=12)
    d.ellipse([s / 2 - 14, s / 2 - 14, s / 2 + 14, s / 2 + 14], fill=INK)
    f = _fit_font(d, t, s - 20, int(s * 0.24))
    d.text((s / 2, s * 1.18), t, font=f, fill=WHITE, anchor="mm", stroke_width=8, stroke_fill=INK)
    return _done(im)


@functools.lru_cache(maxsize=8)
def calc(w=180, h=250, color=(70, 80, 110)):
    """generic calculator."""
    im, d = _canvas(w, h)
    W2, H2 = w * 2, h * 2
    d.rounded_rectangle([6, 6, W2 - 6, H2 - 6], radius=40, fill=color, outline=INK, width=10)
    d.rounded_rectangle([36, 36, W2 - 36, H2 * 0.30], radius=16, fill=(190, 230, 200), outline=INK, width=8)
    d.text((W2 - 60, H2 * 0.17), "0", font=font(int(H2 * 0.12)), fill=INK, anchor="rm")
    bw = (W2 - 72 - 3 * 18) / 4
    bh = (H2 * 0.62 - 3 * 18) / 4
    for r in range(4):
        for c in range(4):
            x0 = 36 + c * (bw + 18)
            y0 = H2 * 0.34 + r * (bh + 18)
            col = ORANGE if c == 3 else (235, 238, 248)
            d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=12, fill=col, outline=INK, width=6)
    return _done(im)


@functools.lru_cache(maxsize=32)
def hbar(part, total, w=420, h=70, color=GREEN):
    """horizontal bar: part of total highlighted."""
    im, d = _canvas(w, h)
    W2, H2 = w * 2, h * 2
    d.rounded_rectangle([6, 6, W2 - 6, H2 - 6], radius=H2 // 2, fill=(225, 228, 240), outline=INK, width=9)
    pw = max(34, (W2 - 12) * part / total)
    d.rounded_rectangle([6, 6, 6 + pw, H2 - 6], radius=H2 // 2, fill=color, outline=INK, width=9)
    return _done(im)


@functools.lru_cache(maxsize=4)
def rope(x0, y0, x1, y1, w=1080, h=1100, sag=60):
    """dashed string between two points (scene coordinates), with a little sag."""
    im = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = []
    for i in range(41):
        t = i / 40
        x = x0 + (x1 - x0) * t
        y = y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)
        pts.append((x * 2, y * 2))
    for i in range(0, 40, 2):
        d.line([pts[i], pts[i + 1]], fill=(255, 245, 210), width=10)
    return im.resize((w, h), Image.LANCZOS)
