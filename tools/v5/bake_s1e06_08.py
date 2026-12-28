"""Our writing on Gemini's pictures for puntate 6-8 (28/12/2026) and the two pictures we build around them:
the craftsman's web page (puntata 6) and the visitors' register (puntata 8).
Handwritings: Riccardo = «ric» (sign on the door, back of the photo, register), Elena = Caveat 600 blue (envelope), painted
signs = «insegna». Positions are fractions of the picture, measured by eye on Gemini's originals.
usage: python3 bake_s1e06_08.py [6|7|8 ...]"""
import os
import sys

import cv2
from bake_text import bake
from PIL import Image, ImageDraw, ImageFilter, ImageFont

LO = "/home/claude/assets/sconosciuto/"
HI = LO + "hi/"
BLUE, INK, BROWN = (28, 46, 110), (34, 36, 44), (96, 42, 24)
FD = "/home/claude/assets/fonts/"
INTER = "/home/claude/fonts/dl/Inter.ttf"


def src(name):
    return HI + name + ".jpg" if os.path.exists(HI + name + ".jpg") else LO + name + ".jpg"


def mirror(a, b):
    cv2.imwrite(b, cv2.flip(cv2.imread(a), 1), [cv2.IMWRITE_JPEG_QUALITY, 94])


def inter(size, weight):
    f = ImageFont.truetype(INTER, size); f.set_variation_by_name(weight); return f


# ------------------------------------------------------------------------------------------------ puntata 6
def ep6(P):
    # the reflection: the sign is written on the mirrored picture (readable), then mirrored back (as seen in the window)
    for name, items in (("ep06_s2_riflesso", P["riflesso"]), ("ep06_s1_liceo", P["liceo"])):
        mirror(src(name), f"/tmp/{name}_m.jpg")
        bake(f"/tmp/{name}_m.jpg", HI + name + "_dritto_x.jpg", items)
        mirror(HI + name + "_dritto_x.jpg", HI + name + "_x.jpg")
    bake(src("ep06_s4_laboratorio"), HI + "ep06_s4_laboratorio_x.jpg", P["laboratorio"])
    bake(src("ep06_s5_cartello"), HI + "ep06_s5_cartello_x.jpg", P["cartello"])
    sito(P["viso"])


def sito(viso, W=2268, H=4032):
    """a plain craftsman's page as on a phone: title, portrait, name on the portrait. viso = (cx, cy, h): the crop of the
    portrait, centre and height as fractions of Gemini's picture"""
    im = Image.new("RGB", (W, H), (247, 243, 235)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, int(0.172 * H)), fill=(44, 40, 38))
    f = ImageFont.truetype(FD + "playfair-display-sc-700.ttf", 190)
    d.text((W / 2, 0.206 * H), "Restauri Fabbri", font=f, fill=BROWN, anchor="mm")
    d.line((W * 0.40, 0.236 * H, W * 0.60, 0.236 * H), fill=(196, 170, 140), width=6)
    y0, y1 = int(0.250 * H), int(0.640 * H)
    p = Image.open(src("ep06_s3_riccardo")).convert("RGB")
    pw, ph = p.size
    cx, cy, h = viso
    ch = h * ph; cw = ch * W / (y1 - y0)
    x = min(max(cx * pw - cw / 2, 0), pw - cw); y = min(max(cy * ph - ch / 2, 0), ph - ch)
    im.paste(p.crop((int(x), int(y), int(x + cw), int(y + ch))).resize((W, y1 - y0), Image.LANCZOS), (0, y0))
    g = Image.new("L", (1, 256)); g.putdata([int(215 * (k / 255) ** 1.6) for k in range(256)])
    gh = int(0.105 * H)
    im.paste(Image.new("RGB", (W, gh), (18, 14, 12)), (0, y1 - gh), g.resize((W, gh)))
    nf = ImageFont.truetype(FD + "playfair-display-sc-700.ttf", 176)
    d.text((0.07 * W, y1 - 0.062 * H), "Riccardo Fabbri", font=nf, fill=(255, 250, 240), anchor="lm")
    d.text((0.073 * W, y1 - 0.024 * H), "restauratore di mobili antichi", font=inter(84, "Medium"), fill=(236, 224, 206), anchor="lm")
    yy = y1 + 0.045 * H
    for t in ("Dal 2003 ridiamo vita", "a tavoli, sedie e credenze.", "Si riceve su appuntamento."):
        d.text((0.07 * W, yy), t, font=inter(104, "Regular"), fill=(70, 60, 54), anchor="lm"); yy += 0.040 * H
    im = im.filter(ImageFilter.GaussianBlur(0.8))
    im.save(HI + "ep06_sito_x.jpg", quality=94)


# ------------------------------------------------------------------------------------------------ puntata 7
def ep7(P):
    bake(src("ep07_s5_retro"), HI + "ep07_s5_retro_x.jpg", P["retro"])


# ------------------------------------------------------------------------------------------------ puntata 8
def ep8(P):
    bake(src("ep08_s5_busta"), HI + "ep08_s5_busta_x.jpg", P["busta"])
    bake(src("ep08_s1_registro"), HI + "ep08_s1_registro_x.jpg", registro(**P["registro"]))


def registro(cols, y0, dy, rows, size, angle=0.0, head=None):
    """one line per visit: day, hour, name, relationship; cols = x of the four columns (centres)"""
    out = []
    if head is not None:
        for x, t in zip(cols, ("giorno", "ora", "visitatore", "parentela")):
            out.append(dict(text=t, x=x, y=head, size=size * 0.62, weight="insegna", color=(92, 100, 116), alpha=0.85, angle=angle, seed=1))
    for i, r in enumerate(rows):
        for j, (x, t) in enumerate(zip(cols, r)):
            out.append(dict(text=t, x=x + 0.004 * ((i * 7 + j * 3) % 5 - 2) / 2, y=y0 + i * dy + 0.0012 * ((i * 5 + j) % 3 - 1),
                            size=size * (1.0 + 0.03 * ((i + j) % 3 - 1)), weight="ric", color=INK if (i % 4) else (30, 44, 96),
                            alpha=0.90, angle=angle + 0.7 * ((i * 3 + j) % 3 - 1), seed=i * 4 + j))
    return out


if __name__ == "__main__":
    from pos_s1e06_08 import POS
    for n in (sys.argv[1:] or ["6", "7", "8"]):
        {"6": ep6, "7": ep7, "8": ep8}[n](POS[int(n)])
        print("puntata", n, "ok")
