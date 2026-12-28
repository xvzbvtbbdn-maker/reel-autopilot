"""Handwriting baked onto a picture (letters, photo backs, print borders): «date e scritte aggiunte da noi, mai disegnate»
(bibbia S1). The text is drawn in picture coordinates, so it moves with the camera; the result is saved as <name>_x.jpg,
which the specs prefer over <name>.jpg.

usage from code:
    bake(src, dst, [dict(text=..., x=0.5, y=0.3, size=0.05, angle=-3, color=(30, 50, 120), weight="400",
                         scribble=False, alpha=0.88), ...])
x, y = centre of the text as fractions of the picture; size = cap height as a fraction of the picture height."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONTS = {"400": "/home/claude/assets/fonts/Caveat-400.ttf", "600": "/home/claude/assets/fonts/Caveat-600.ttf",      # Elena
         "ric": "/home/claude/assets/fonts/covered-by-your-grace-400.ttf",      # Riccardo: sign, photo back, register
         "insegna": "/home/claude/assets/fonts/playfair-display-sc-700.ttf"}      # painted signs
INK = (28, 46, 110)          # blue-black fountain pen


def _layer(size, item):
    W, H = size
    font = ImageFont.truetype(FONTS[item.get("weight", "400")], max(8, int(item.get("size", 0.04) * H * 1.45)))
    text = item["text"]
    lines = text.split("\n")
    pad = int(font.size * 0.6)
    tw = max(font.getbbox(ln)[2] for ln in lines) + 2 * pad
    lh = int(font.size * 1.12)
    th = lh * len(lines) + 2 * pad
    layer = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    col = item.get("color", INK)
    a = int(255 * item.get("alpha", 0.88))
    rnd = random.Random(item.get("seed", 7))
    for i, ln in enumerate(lines):
        x0, y0 = pad, pad + i * lh
        if item.get("align") == "center":
            x0 = (tw - font.getbbox(ln)[2]) // 2
        # a hand never writes on a ruler: tiny drift per line
        d.text((x0 + rnd.randint(-2, 2), y0 + rnd.randint(-1, 1)), ln, font=font, fill=col + (a,))
        if item.get("scribble"):
            w = font.getbbox(ln)[2]
            ymid = y0 + int(font.size * 0.62)
            pts = []
            n = max(12, w // 9)
            for k in range(n + 1):
                pts.append((x0 + w * k / n, ymid + (font.size * 0.22) * math.sin(k * 2.3) + rnd.uniform(-2, 2)))
            for off in (-font.size * 0.12, 0, font.size * 0.12):
                d.line([(px, py + off) for px, py in pts], fill=col + (min(255, a + 20),), width=max(2, font.size // 9))
    if item.get("worn"):                                         # painted sign: small chips where the paint is gone
        px = layer.load()
        n = int(tw * th * 0.0016 * item["worn"])
        dd = ImageDraw.Draw(layer)
        for _ in range(n):
            x, y, r = rnd.randrange(tw), rnd.randrange(th), rnd.uniform(0.6, 2.6)
            if px[x, y][3]:
                dd.ellipse((x - r, y - r, x + r, y + r), fill=(0, 0, 0, 0))
    layer = layer.filter(ImageFilter.GaussianBlur(item.get("soft", 0.6)))          # ink soaks into paper a little
    return layer.rotate(item.get("angle", 0.0), resample=Image.BICUBIC, expand=True)


def bake(src, dst, items):
    im = Image.open(src).convert("RGB")
    W, H = im.size
    base = im.convert("RGBA")
    for it in items:
        lay = _layer((W, H), it)
        cx, cy = int(it["x"] * W), int(it["y"] * H)
        base.alpha_composite(lay, (cx - lay.width // 2, cy - lay.height // 2))
    base.convert("RGB").save(dst, quality=93)
    return dst


if __name__ == "__main__":
    import sys
    s = Image.new("RGB", (756 * 2, 1344 * 2), (236, 226, 204))
    s.save("/tmp/bake_test_src.jpg")
    bake("/tmp/bake_test_src.jpg", "/tmp/bake_test.jpg",
         [dict(text="Per R.", x=0.5, y=0.25, size=0.05, angle=-4, weight="600"),
          dict(text="Mi manchi ogni giorno.", x=0.5, y=0.45, size=0.035, angle=-2),
          dict(text="Oggi è nato tuo fratello", x=0.5, y=0.65, size=0.035, angle=-2, scribble=True)])
    print("ok", sys.argv[1:] or "")
