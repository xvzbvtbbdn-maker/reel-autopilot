"""Foglio di riferimento dei personaggi per Gemini (28/12/2026): ritagli delle immagini gia' pubblicate, con nome, eta' e
segni fissi. python3 riferimenti.py OUT.jpg"""
import sys

from PIL import Image, ImageDraw, ImageFont

L = "/home/claude/assets/sconosciuto/"
F = "/home/claude/fonts/dl/Inter.ttf"


def font(s, w="Bold"):
    f = ImageFont.truetype(F, s); f.set_variation_by_name(w); return f


# (title, fixed marks, [(picture, crop x0 y0 x1 y1 in px, caption)])
ROWS = [
    ("GIORGIO, il padre", "SEMPRE baffi. Capelli grigi corti, maglione verde scuro.",
     [("ep02_s3_giorgio.jpg", (60, 200, 700, 900), "63 anni"), ("ep08_s6_giorgio.jpg", (120, 130, 640, 699), "63 anni, cappotto"),
      ("compleanno.jpg", (430, 285, 660, 537), "da giovane (2005)")]),
    ("RICCARDO, lo sconosciuto", "SEMPRE berretto di lana grigio, giacca marrone, neo sul mento.",
     [("ep07_s1_sguardo.jpg", (110, 150, 740, 840), "44 anni, barba grigia"), ("ep06_s1_liceo.jpg", (505, 505, 650, 664), "25-31 anni, barba scura corta"),
      ("personaggi_s1.jpg", "ragazzo", "17 anni, magro, senza barba")]),
    ("ELENA, la madre", "SEMPRE foulard (o scialle) rosso, capelli castani mossi, neo sul mento.",
     [("ep04_s1_ricomposta.jpg", (150, 290, 600, 783), "16 anni"), ("compleanno.jpg", (130, 440, 430, 769), "35-40 anni"),
      ("ep08_s4_lettera.jpg", (100, 190, 540, 672), "60 anni, capelli grigi")]),
    ("LUCA, il protagonista", "SEMPRE giacca di jeans su felpa blu scuro. Capelli castani spettinati.",
     [("personaggi_s1.jpg", None, "27 anni, barba corta"), ("ep07_s3_portafoglio.jpg", (0, 330, 756, 1158), "le sue mani: maniche di jeans"),
      ("compleanno.jpg", (30, 630, 350, 980), "da bambino")]),
]


def main(out):
    W, C, H, T = 1240, 400, 430, 92
    im = Image.new("RGB", (W, 60 + len(ROWS) * (H + T + 34)), (246, 243, 236)); d = ImageDraw.Draw(im)
    d.text((W / 2, 32), "RIFERIMENTI: disegno a inchiostro e acquerello, MAI fotografia", font=font(30, "Black"), fill=(170, 32, 26), anchor="mm")
    y = 62
    for title, marks, cells in ROWS:
        d.text((20, y + 24), title, font=font(30, "Black"), fill=(20, 20, 24), anchor="lm")
        d.text((20, y + 60), marks, font=font(24, "SemiBold"), fill=(170, 32, 26), anchor="lm")
        for i, (p, box, cap) in enumerate(cells):
            a = Image.open(L + p).convert("RGB")
            if box is None or box == "ragazzo":                          # figures on the character sheet
                w, h = a.size
                fx = (0.045, 0.03, 0.225, 0.52) if box is None else (0.140, 0.515, 0.297, 0.945)
                box = tuple(int(v * (w, h)[k % 2]) for k, v in enumerate(fx))
            c = a.crop(box); r = max(C / c.width, H / c.height)
            c = c.resize((round(c.width * r), round(c.height * r)), Image.LANCZOS)
            c = c.crop(((c.width - C) // 2, 0, (c.width - C) // 2 + C, H))
            x = 10 + i * (C + 10)
            im.paste(c, (x, y + T))
            d.rectangle((x, y + T + H - 34, x + C, y + T + H), fill=(20, 20, 24))
            d.text((x + 10, y + T + H - 17), cap, font=font(20, "SemiBold"), fill=(255, 255, 255), anchor="lm")
        y += H + T + 34
    im.save(out, quality=88); print(im.size)


main(sys.argv[1])
