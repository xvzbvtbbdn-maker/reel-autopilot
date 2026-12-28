"""Our writing on Gemini's pictures for puntate 6-8 (28/12/2026) and the pictures we build around them: the craftsman's web
page and the torch on the door (6), the wallet on the wet stones (7), the visitors' register (8).
Handwritings: Riccardo = «ric» (sign on the door, back of the photo, register), Elena = Caveat 600 blue (envelope), painted
signs = «insegna». Positions are fractions of the picture (or pixels of Gemini's 756 px picture where it says px).
usage: python3 bake_s1e06_08.py [6|7|8 ...]"""
import os
import sys

import cv2
import numpy as np
from bake_text import bake
from PIL import Image, ImageDraw, ImageFilter, ImageFont

LO = "/home/claude/assets/sconosciuto/"
HI = LO + "hi/"
BLUE, INK, BROWN = (28, 46, 110), (34, 36, 44), (96, 42, 24)
CREAM = (236, 218, 176)
FD = "/home/claude/assets/fonts/"
INTER = "/home/claude/fonts/dl/Inter.ttf"
K = 3                                                  # hi pictures are 3x Gemini's pixels


def src(name):
    return HI + name + ".jpg" if os.path.exists(HI + name + ".jpg") else LO + name + ".jpg"


def mirror(a, b):
    cv2.imwrite(b, cv2.flip(cv2.imread(a), 1), [cv2.IMWRITE_JPEG_QUALITY, 94])


def inter(size, weight):
    f = ImageFont.truetype(INTER, size); f.set_variation_by_name(weight); return f


def painted(im, quad, lines, aspect, fill=0.80, color=BROWN, alpha=0.86, lead=1.06, worn=1.0, mirrored=False, seed=5):
    """a painted sign on a flat surface seen at an angle: lines centred in the quad (TL TR BR BL, px of the lo picture);
    aspect = real width / height of the surface; fill = share of its width the longest line takes"""
    h = 900; w = int(h * aspect)
    f = ImageFont.truetype(FD + "playfair-display-sc-700.ttf", 1000)
    longest = max(f.getbbox(t)[2] for t in lines)
    size = int(min(fill * w / longest * 1000, 0.86 * h / (0.72 * lead * len(lines)) ))
    f = ImageFont.truetype(FD + "playfair-display-sc-700.ttf", size)
    lay = Image.new("L", (w, h), 0); d = ImageDraw.Draw(lay)
    step = 0.90 * size * lead
    for i, t in enumerate(lines):
        d.text((w / 2, h / 2 + (i - (len(lines) - 1) / 2) * step), t, font=f, fill=255, anchor="mm")
    a = np.array(lay)
    rnd = np.random.default_rng(seed)
    n = cv2.resize(rnd.random((h // 9, w // 9)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)      # worn paint
    a = (a * np.clip(1.0 - worn * np.clip(n - 0.72, 0, 1) * 2.2, 0.25, 1)).astype(np.uint8)
    if mirrored:
        a = a[:, ::-1]
    q = np.float32(quad) * K
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), q)
    m = cv2.warpPerspective(a.copy(), M, (im.shape[1], im.shape[0]), flags=cv2.INTER_AREA)
    m = cv2.GaussianBlur(m, (0, 0), 0.8).astype(np.float32)[..., None] / 255.0 * alpha
    shade = cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (0, 0), 4).astype(np.float32)[..., None]
    shade = np.clip(shade / max(1.0, float(np.percentile(shade[m[..., 0] > 0.3], 75))), 0.55, 1.15)             # light of the scene
    col = np.float32(color[::-1])[None, None] * shade
    return np.clip(im * (1 - m) + col * m + 0.5, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------------------------------------ puntata 6
def ep6(P):
    from pics_s1.giovane import run as giovane
    # the enlargement of the 2013 photo: he is 31 there (dark beard). Gemini drew the scene as it is in the street; in the
    # window it is mirrored, like in the school photo (he stands on Elena's right), and so is the sign
    g = "/tmp/ep06_s2_riflesso_g.jpg"
    giovane(HI + "ep06_s2_riflesso.jpg", g)
    im = cv2.imread(g)
    im = painted(im, P["pannello_g"], ("Restauri", "Fabbri"), 2.70, fill=0.80)
    cv2.imwrite(HI + "ep06_s2_riflesso_dritto_x.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 94])
    mirror(HI + "ep06_s2_riflesso_dritto_x.jpg", HI + "ep06_s2_riflesso_x.jpg")
    im = cv2.imread(src("ep06_s1_liceo"))
    im = painted(im, P["pannello_l"], ("Restauri", "Fabbri"), 2.70, fill=0.82, mirrored=True, worn=0.4)
    cv2.imwrite(HI + "ep06_s1_liceo_x.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 94])
    bake(src("ep06_s5_cartello"), HI + "ep06_s5_cartello_x.jpg", P["cartello"])
    torcia(P["torcia"])
    cv2.imwrite(HI + "ep06_s4_laboratorio_x.jpg", strada(cv2.imread(src("ep06_s4_laboratorio")), (31, 44), 0.86, None),
                [cv2.IMWRITE_JPEG_QUALITY, 94])
    sito(P["viso"])


def torcia(L):
    """the door by torchlight: luce1 = on the sheet (what is below stays dark), luce2 = on the photo"""
    im = cv2.imread(HI + "ep06_s5_cartello_x.jpg").astype(np.float32)
    h, w = im.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    amb = im * np.float32([0.30, 0.22, 0.18])[None, None]                      # dusk: little light, bluish
    for name, (cx, cy, rx, ry), dark in (("luce1", L["foglio"], L["foto_box"]), ("luce2", L["foto"], None)):
        d = np.sqrt(((xx - cx * w) / (rx * w)) ** 2 + ((yy - cy * h) / (ry * h)) ** 2)
        k = 1 - np.clip((d - 0.90) / 0.34, 0, 1); k = k * k * (3 - 2 * k)
        halo = np.exp(-np.clip(d - 0.9, 0, 9) * 1.5) * 0.10
        a = amb
        if dark is not None:                                                   # the photo is there, but you can't tell who it is
            x0, y0, x1, y1 = [int(v) for v in (dark[0] * w, dark[1] * h, dark[2] * w, dark[3] * h)]
            m = np.zeros((h, w), np.float32); m[y0:y1, x0:x1] = 1; m = cv2.GaussianBlur(m, (0, 0), 14)[..., None]
            a = amb * (1 - 0.74 * m)
        hot = (1.10 - 0.16 * np.clip(d, 0, 1))[..., None] * np.float32([0.97, 1.0, 1.02])[None, None]
        out = a * (1 - k[..., None]) + im * hot * k[..., None] + im * halo[..., None] * (1 - k[..., None]) * (0.35 if dark is not None else 1.0)
        cv2.imwrite(HI + f"ep06_s5_{name}_x.jpg", np.clip(out + 0.5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])


def strada(im, off, light, photo):
    """the street picture (ep06_s4 at dusk, ep07_s2 in the morning; off = our crop on Gemini's pixels): his sign over the door
    and on the van, and on the door the same sheet and photo as in the close-up, instead of Gemini's small blank sheet"""
    o = np.float32(off)
    q = lambda *p: [tuple(np.float32(v) - o) for v in p]
    # Gemini's small sheet disappears: the planks above it are carried down
    x0, x1, y0, y1 = [int(v * K) for v in (126 - off[0], 167 - off[0], 595 - off[1], 667 - off[1])]
    sh = 62 * K
    ramp = np.clip(np.minimum(np.arange(x1 - x0), np.arange(x1 - x0)[::-1]) / (3.0 * K), 0, 1)[None, :, None].astype(np.float32)
    old = im[y0:y1, x0:x1].astype(np.float32)
    for y in range(y0, y1, sh):
        e = min(y1, y + sh); im[y:e, x0:x1] = im[y - sh:e - sh, x0:x1]
    im[y0:y1, x0:x1] = (im[y0:y1, x0:x1] * ramp + old * (1 - ramp) + 0.5).astype(np.uint8)
    im = painted(im, q((103, 304), (287, 376), (287, 443), (103, 393)), ("Restauri Fabbri",), 3.3, fill=0.90, color=(250, 232, 190), alpha=0.95, worn=0.5)
    im = painted(im, q((545, 657), (577, 657), (579, 684), (548, 687)), ("Restauri", "Fabbri"), 2.70, fill=0.88, worn=0.0, alpha=0.92)
    # sheet and photo across the two leaves, in the door's perspective
    c = cv2.imread(HI + "ep06_s5_cartello_x.jpg")
    for box, (ya, yb), gain in (((221, 219, 537, 440), (529, 603), light), ((219, 477, 537, 700), (614, 688), photo)):
        if gain is None:                                                       # in the evening the photo is not given away yet
            continue
        slope = lambda y: 0.248 - (y - 480) * 0.528 / 399
        a = [(148, ya - 37 * slope(ya)), (222, ya + 37 * slope(ya)), (222, yb + 37 * slope(yb)), (148, yb - 37 * slope(yb))]
        crop = c[box[1] * K:box[3] * K, box[0] * K:box[2] * K]
        crop = cv2.resize(crop, None, fx=0.26, fy=0.26, interpolation=cv2.INTER_AREA)
        if photo is None:                                                      # and the sheet can't be read from afar
            crop = scarabocchi(cv2.resize(cv2.imread(src("ep06_s5_cartello"))[box[1] * K:box[3] * K, box[0] * K:box[2] * K],
                                          (crop.shape[1], crop.shape[0]), interpolation=cv2.INTER_AREA))
        hh, ww = crop.shape[:2]
        M = cv2.getPerspectiveTransform(np.float32([(0, 0), (ww, 0), (ww, hh), (0, hh)]), np.float32(q(*a)) * K)
        lay = cv2.warpPerspective(crop, M, (im.shape[1], im.shape[0]), flags=cv2.INTER_LINEAR)
        m = cv2.warpPerspective(np.full((hh, ww), 255, np.uint8), M, (im.shape[1], im.shape[0]), flags=cv2.INTER_LINEAR)
        sh_ = cv2.GaussianBlur(np.roll(m, (3 * K, 1 * K), (0, 1)), (0, 0), 2.2 * K).astype(np.float32)[..., None] / 255 * 0.45
        m = cv2.GaussianBlur(m, (0, 0), 0.9).astype(np.float32)[..., None] / 255
        im = im * (1 - sh_ * (1 - m))
        im = np.clip(im * (1 - m) + lay.astype(np.float32) * gain * np.float32([0.90, 0.97, 1.0])[None, None] * m + 0.5, 0, 255).astype(np.uint8)
    return im


def scarabocchi(im):
    """two lines of handwriting too far away to be read"""
    h, w = im.shape[:2]
    rnd = np.random.default_rng(4)
    for y, x0, x1 in ((0.36, 0.27, 0.70), (0.68, 0.14, 0.84)):
        x = x0 * w; pts = [(x, y * h)]
        while x < x1 * w:
            x += rnd.uniform(0.012, 0.026) * w
            pts.append((x, y * h + rnd.uniform(-1, 1) * (0.115 if rnd.random() < 0.3 else 0.055) * h))
        cv2.polylines(im, [np.int32(np.float32(pts) * 8)], False, (52, 44, 42), max(1, round(0.011 * w)), cv2.LINE_AA, 3)
    return im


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
    yy = 0.800 * H                                                             # below the captions
    for t in ("Dal 2003 ridiamo vita", "a tavoli, sedie e credenze.", "Si riceve su appuntamento."):
        d.text((0.07 * W, yy), t, font=inter(104, "Regular"), fill=(70, 60, 54), anchor="lm"); yy += 0.040 * H
    im.filter(ImageFilter.GaussianBlur(0.8)).save(HI + "ep06_sito_senza_x.jpg", quality=94)          # his name comes later
    g = Image.new("L", (1, 256)); g.putdata([int(215 * (k / 255) ** 1.6) for k in range(256)])
    gh = int(0.105 * H)
    im.paste(Image.new("RGB", (W, gh), (18, 14, 12)), (0, y1 - gh), g.resize((W, gh)))
    nf = ImageFont.truetype(FD + "playfair-display-sc-700.ttf", 176)
    d.text((0.07 * W, y1 - 0.062 * H), "Riccardo Fabbri", font=nf, fill=(255, 250, 240), anchor="lm")
    d.text((0.073 * W, y1 - 0.024 * H), "restauratore di mobili antichi", font=inter(84, "Medium"), fill=(236, 224, 206), anchor="lm")
    im = im.filter(ImageFilter.GaussianBlur(0.8))
    im.save(HI + "ep06_sito_x.jpg", quality=94)


# ------------------------------------------------------------------------------------------------ puntata 7
def ep7(P):
    bake(src("ep07_s5_retro"), HI + "ep07_s5_retro_x.jpg", P["retro"])
    im = strada(cv2.imread(src("ep07_s2_fuga")), (12, 20), 0.94, 0.90)
    cv2.imwrite(HI + "ep07_s2_fuga_x.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 94])
    caduto(im, P["caduto"])


def caduto(im, y0):
    """the wallet on the wet stones: Gemini drew it too low for a vertical reel (the captions cover it), so the picture is
    cut from y0 down and the street goes on below, getting dark. y0 in px of our crop"""
    h, w = im.shape[:2]
    H = round(w * 16 / 9)
    top = im[int(y0 * K):]
    need = H - top.shape[0]
    # the rows of stones go on: the shift whose pattern matches the last rows best, then the same rows again and again
    n = 26 * K
    g = cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (0, 0), 3).astype(np.float32)
    err = {d: float(np.abs(g[h - n:h] - g[h - n - d:h - d]).mean()) for d in range(44 * K, 96 * K, 2)}
    d = min(err, key=err.get)
    ext = np.vstack([im, np.zeros((need + 1, w, 3), np.uint8)])
    for y in range(h, h + need, d):
        e = min(y + d, h + need); ext[y:e] = ext[y - d:e - d]
    r = 12 * K                                                               # soft seam
    k = np.linspace(0, 1, r, dtype=np.float32)[:, None, None]
    ext[h - r:h] = (im[h - r:h] * (1 - k) + ext[h - r - d + 0:h - d].astype(np.float32) * k + 0.5).astype(np.uint8) if False else ext[h - r:h]
    out = ext[int(y0 * K):int(y0 * K) + H].astype(np.float32)
    y = np.arange(H, dtype=np.float32) / H
    a = (top.shape[0] - 60 * K) / H
    g = 1 - 0.86 * np.clip((y - a) / (0.94 - a), 0, 1) ** 0.62                  # the lower part sinks into shadow
    out *= g[:, None, None]
    cv2.imwrite(HI + "ep07_caduto_x.jpg", np.clip(out + 0.5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])


# ------------------------------------------------------------------------------------------------ puntata 8
def ep8(P):
    bake(src("ep08_s5_busta"), HI + "ep08_s5_busta_x.jpg", P["busta"])
    bake(src("ep08_s6_giorgio"), HI + "ep08_s6_giorgio_x.jpg", P["giorgio"])
    bake(src("ep08_s1_registro"), HI + "ep08_s1_registro_x.jpg", registro(**P["registro"]))


def registro(cols, y0, dy, rows, size, angle=0.0, head=None):
    """one line per visit: day, name, relationship, hour; cols = x of the four columns (centres)"""
    out = []
    if head is not None:
        for x, t in zip(cols, ("giorno", "visitatore", "parentela", "ora")):
            out.append(dict(text=t, x=x, y=head, size=size * 0.66, weight="insegna", color=(92, 100, 116), alpha=0.85, angle=angle, seed=1))
    for i, r in enumerate(rows):
        for j, (x, t) in enumerate(zip(cols, r)):
            out.append(dict(text=t, x=x + 0.004 * ((i * 7 + j * 3) % 5 - 2) / 2, y=y0 + i * dy + 0.0009 * ((i * 5 + j) % 3 - 1),
                            size=size * (1.0 + 0.03 * ((i + j) % 3 - 1)), weight="ric", color=INK if (i % 4) else (30, 44, 96),
                            alpha=0.90, angle=angle + 0.7 * ((i * 3 + j) % 3 - 1), seed=i * 4 + j))
    return out


if __name__ == "__main__":
    from specs.pos_s1e06_08 import POS
    for n in (sys.argv[1:] or ["6", "7", "8"]):
        {"6": ep6, "7": ep7, "8": ep8}[n](POS[int(n)])
        print("puntata", n, "ok")
