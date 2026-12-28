"""End card of a series episode (26/12/2026, Emmanuele: at the end of every story reel, say to follow the profile to
keep watching the next episodes). Two pieces, drawn once and composited by render5 (shot effect «cards»):
the top block «CONTINUA / PUNTATA N» fades in rising, the red follow button pops on «segui il profilo».
No handle on the card: the same video goes to TikTok (@testdistinto), Instagram (@vito_spiega) and YouTube.

python3 outro_card.py N [N ...]  -> /home/claude/assets/sconosciuto/outro/top_N.png and button.png
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = "/home/claude/fonts/dl/Inter.ttf"
OUT = "/home/claude/assets/sconosciuto/outro"
RED = (224, 50, 47)            # the red of the boxed words (hf5 theme «moderno»)


def font(size, weight):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_name(weight)
    return f


def spaced(draw, cx, y, text, f, fill, track):
    """letter-spaced line, centred on cx, baseline at y"""
    widths = [draw.textlength(ch, font=f) for ch in text]
    x = cx - (sum(widths) + track * (len(text) - 1)) / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=f, fill=fill, anchor="ls")
        x += w + track


def shadow(im, blur, alpha, dy):
    a = im.getchannel("A").filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 255))
    sh.putalpha(a)
    out.alpha_composite(sh, (0, dy))
    out.alpha_composite(im)
    return out


def top(n):
    W, H = 1080, 330
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    spaced(d, W / 2, 70, "CONTINUA", font(40, "Bold"), (255, 255, 255, 215), 15)
    d.rounded_rectangle((W / 2 - 30, 98, W / 2 + 30, 105), radius=3, fill=RED + (255,))
    size = 148
    while d.textlength(f"PUNTATA {n}", font=font(size, "Black")) > 900:
        size -= 4
    d.text((W / 2, 268), f"PUNTATA {n}", font=font(size, "Black"), fill=(255, 255, 255, 255), anchor="ms")
    return shadow(im, 16, 0.60, 6)


def fine(title="LO SCONOSCIUTO NELLE FOTO"):
    """the end of a series: its title, the red dash, «FINE»"""
    W, H = 1080, 330
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    spaced(d, W / 2, 70, title, font(36, "Bold"), (255, 255, 255, 225), 7)
    d.rounded_rectangle((W / 2 - 30, 98, W / 2 + 30, 105), radius=3, fill=RED + (255,))
    d.text((W / 2, 268), "FINE", font=font(158, "Black"), fill=(255, 255, 255, 255), anchor="ms")
    return shadow(im, 16, 0.60, 6)


def button():
    S = 4                                        # drawn 4x and scaled down: smooth edges on the pill
    label = "+ Segui il profilo"
    f = font(52 * S, "ExtraBold")
    tw = ImageDraw.Draw(Image.new("RGBA", (8, 8))).textlength(label, font=f)
    h, pad, m = 108 * S, 60 * S, 40 * S
    w = int(tw + 2 * pad)
    im = Image.new("RGBA", (w + 2 * m, h + 2 * m), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((m, m, m + w, m + h), radius=h // 2, fill=RED + (255,))
    d.text((m + w / 2, m + h / 2), label, font=f, fill=(255, 255, 255, 255), anchor="mm")
    im = im.resize((im.width // S, im.height // S), Image.LANCZOS)
    return shadow(im, 10, 0.50, 6)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if "fine" in sys.argv:
        fine().save(os.path.join(OUT, "top_fine.png"))
    for n in [a for a in sys.argv[1:] if a != "fine"]:
        top(n).save(os.path.join(OUT, f"top_{n}.png"))
    button().save(os.path.join(OUT, "button.png"))
    print(sorted(os.listdir(OUT)))
