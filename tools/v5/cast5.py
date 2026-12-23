"""Cast of «L'eredità di nonno Ettore» (23/12/2026), drawn like Vito: flat colours, dark ink outlines, white eyes
with a dark pupil and a highlight. Invented characters only (no known characters).

    critter(kind, mood="neutral", height=420, look=0.0, blink=False, flip=False) -> RGBA image (half figure)

kind: "giulia" (cat, the clever one), "marco" (weasel, the greedy one), "sara" (rabbit, the overlooked one),
      "gufo" (owl, the notary), "ettore" (badger, the grandfather)
mood: "neutral", "smile", "smirk", "shock", "sad", "angry"
"""
import functools
import math

from PIL import Image, ImageDraw

INK = (24, 14, 56)
WH = (255, 255, 255)
SS = 4                      # supersampling
W, H = 300, 420             # design space (half figure, waist up)

SPECIES = {
    "giulia": dict(fur=(176, 178, 196), fur2=(146, 148, 170), muzzle=(250, 248, 252), ear="cat", ear_in=(240, 170, 190),
                   iris=(70, 170, 110), top=(132, 76, 196), top2=(104, 56, 164), acc="pearls", lids=True, whiskers=True),
    "marco": dict(fur=(166, 108, 64), fur2=(136, 84, 46), muzzle=(250, 232, 200), ear="round", ear_in=(214, 150, 120),
                  iris=(60, 40, 30), top=(236, 184, 40), top2=(204, 150, 20), acc="chain", brows="sly", long_neck=True),
    "sara": dict(fur=(248, 242, 236), fur2=(222, 212, 204), muzzle=(255, 255, 255), ear="rabbit", ear_in=(246, 176, 196),
                 iris=(90, 70, 160), top=(110, 170, 230), top2=(84, 140, 204), acc="scarf", cheeks=True),
    "gufo": dict(fur=(132, 96, 62), fur2=(104, 74, 46), muzzle=(226, 200, 160), ear="tufts", ear_in=(104, 74, 46),
                 iris=(250, 160, 30), top=(40, 40, 60), top2=(28, 28, 44), acc="bowtie", beak=True, glasses="half"),
    "ettore": dict(fur=(150, 150, 160), fur2=(120, 120, 132), muzzle=(250, 250, 250), ear="small", ear_in=(90, 90, 100),
                   iris=(60, 50, 40), top=(150, 96, 60), top2=(122, 74, 42), acc="vest", stripes=True, glasses="round",
                   brows="white"),
}


def _g(img):
    return ImageDraw.Draw(img)


@functools.lru_cache(maxsize=256)
def critter(kind, mood="neutral", height=420, look=0.0, blink=False, flip=False):
    sp = SPECIES[kind]
    k = SS * height / H
    img = Image.new("RGBA", (int(W * k), int(H * k)), (0, 0, 0, 0))
    g = _g(img)

    def P(x, y):
        return (x * k, y * k)

    def box(cx, cy, rx, ry):
        return [*P(cx - rx, cy - ry), *P(cx + rx, cy + ry)]

    lw = lambda w: max(1, int(w * k))
    hx, hy, hr = 150, 150, 84
    if kind == "marco":
        hy, hr = 142, 76
    if kind == "gufo":
        hr = 92

    # --- ears (behind the head)
    e = sp["ear"]
    if e == "cat":
        for s in (-1, 1):
            o = [P(hx + s * 30, hy - 66), P(hx + s * 86, hy - 112), P(hx + s * 78, hy - 30)]
            g.polygon(o, fill=sp["fur"], outline=INK, width=lw(3.2))
            i = [P(hx + s * 42, hy - 66), P(hx + s * 78, hy - 96), P(hx + s * 72, hy - 46)]
            g.polygon(i, fill=sp["ear_in"])
    elif e == "rabbit":
        for s, tilt in ((-1, -10), (1, 34 if mood in ("sad", "neutral") else 14)):
            ex, ey = hx + s * 34, hy - 70
            L, R = 118, 26
            a = math.radians(-90 + s * 8 + tilt * s)
            cx, cy = ex + math.cos(a) * L / 2, ey + math.sin(a) * L / 2
            ear = Image.new("RGBA", img.size, (0, 0, 0, 0))
            eg = _g(ear)
            eg.ellipse(box(cx, cy, R, L / 2), fill=sp["fur"], outline=INK, width=lw(3.2))
            eg.ellipse(box(cx, cy + 6, R * 0.5, L / 2 - 18), fill=sp["ear_in"])
            ear = ear.rotate(-math.degrees(a) - 90, center=P(cx, cy), resample=Image.BICUBIC)
            img.alpha_composite(ear)
    elif e in ("round", "small"):
        r, dx, dy = (17, 50, 66) if e == "round" else (20, 62, 64)
        for s in (-1, 1):
            g.ellipse(box(hx + s * dx, hy - dy, r, r), fill=sp["fur2"] if e == "small" else sp["fur"], outline=INK,
                      width=lw(3.2))
            g.ellipse(box(hx + s * dx, hy - dy + 2, r * 0.55, r * 0.55), fill=sp["ear_in"])
    elif e == "tufts":                      # owl: small feather tufts, not ears
        for s in (-1, 1):
            o = [P(hx + s * 46, hy - 80), P(hx + s * 70, hy - 112), P(hx + s * 64, hy - 96), P(hx + s * 86, hy - 102),
                 P(hx + s * 80, hy - 66)]
            g.polygon(o, fill=sp["fur2"], outline=INK, width=lw(3.0))

    # --- body (waist up) with clothes
    nx = 150
    neck_top = hy + hr - 20
    if sp.get("long_neck"):
        g.rounded_rectangle([*P(nx - 34, neck_top - 10), *P(nx + 34, 300)], radius=20 * k, fill=sp["fur"],
                            outline=INK, width=lw(3.2))
        g.rounded_rectangle([*P(nx - 18, neck_top), *P(nx + 18, 290)], radius=12 * k, fill=sp["muzzle"])
    tw = 106 if kind != "gufo" else 116
    body = [*P(nx - tw, 262), *P(nx + tw, H + 40)]
    g.rounded_rectangle(body, radius=56 * k, fill=sp["top"], outline=INK, width=lw(3.4))
    if kind == "gufo":                       # wings, white collar, belly feathers inside the jacket
        g.polygon([P(nx - 34, 262), P(nx, 330), P(nx + 34, 262)], fill=WH, outline=INK, width=lw(2.6))
        g.polygon([P(nx - 14, 300), P(nx, 400), P(nx + 14, 300)], fill=sp["muzzle"])
    if kind == "ettore":                     # cardigan opening + buttons
        g.polygon([P(nx - 40, 262), P(nx, 352), P(nx + 40, 262)], fill=(236, 230, 216), outline=INK, width=lw(2.6))
        for yy in (366, 398):
            g.ellipse(box(nx, yy, 6, 6), fill=sp["top2"], outline=INK, width=lw(1.8))
    if kind in ("giulia", "sara", "marco"):  # neckline
        g.chord(box(nx, 262, 46, 26), 0, 180, fill=sp["fur"] if kind != "sara" else sp["muzzle"], outline=INK,
                width=lw(2.6))
    # arms (simple, resting) with round paws
    paw = sp["fur"] if kind not in ("gufo",) else sp["fur2"]
    for s in (-1, 1):
        a0, a1 = P(nx + s * (tw - 18), 300), P(nx + s * (tw - 4), 404)
        g.line([a0, a1], fill=INK, width=lw(30))
        g.line([a0, a1], fill=sp["top2"], width=lw(23))
        g.ellipse(box(nx + s * (tw - 4), 410, 17, 15), fill=paw, outline=INK, width=lw(3.0))

    # --- accessories under the head
    acc = sp.get("acc")
    if acc == "scarf":
        g.rounded_rectangle([*P(nx - 70, 244), *P(nx + 70, 284)], radius=20 * k, fill=(40, 190, 160), outline=INK,
                            width=lw(3.0))
        g.polygon([P(nx + 30, 270), P(nx + 62, 350), P(nx + 18, 350)], fill=(40, 190, 160), outline=INK,
                  width=lw(3.0))
    if acc == "bowtie":
        g.polygon([P(nx - 34, 252), P(nx, 266), P(nx - 34, 282)], fill=(220, 50, 60), outline=INK, width=lw(2.8))
        g.polygon([P(nx + 34, 252), P(nx, 266), P(nx + 34, 282)], fill=(220, 50, 60), outline=INK, width=lw(2.8))
        g.ellipse(box(nx, 267, 8, 8), fill=(190, 30, 44), outline=INK, width=lw(2.4))

    # --- head
    if kind == "marco":                      # weasel: long face with a cream pointed muzzle inside it
        g.ellipse(box(hx, hy - 4, hr, hr * 0.95), fill=sp["fur"], outline=INK, width=lw(3.6))
        mask = Image.new("L", img.size, 0)
        _g(mask).ellipse(box(hx, hy - 4, hr - 3, hr * 0.95 - 3), fill=255)
        mz = Image.new("RGBA", img.size, (0, 0, 0, 0))
        _g(mz).polygon([P(hx - 46, hy + 4), P(hx + 46, hy + 4), P(hx + 22, hy + 80), P(hx - 22, hy + 80)],
                       fill=sp["muzzle"])
        img.paste(mz, (0, 0), Image.composite(mz.getchannel("A"), Image.new("L", img.size, 0), mask))
    elif sp.get("stripes"):                  # badger: white face, a black stripe over each eye, grey cheeks
        g.ellipse(box(hx, hy, hr, hr * 0.96), fill=sp["muzzle"], outline=INK, width=lw(3.6))
        for s in (-1, 1):
            st = Image.new("RGBA", img.size, (0, 0, 0, 0))
            _g(st).ellipse(box(hx + s * 36, hy - 26, 19, 64), fill=(48, 48, 58))
            st = st.rotate(s * 10, center=P(hx + s * 36, hy - 26), resample=Image.BICUBIC)
            mask = Image.new("L", img.size, 0)
            _g(mask).ellipse(box(hx, hy, hr - 3, hr * 0.96 - 3), fill=255)
            img.paste(st, (0, 0), Image.composite(st.getchannel("A"), Image.new("L", img.size, 0), mask))
        g.ellipse(box(hx, hy, hr, hr * 0.96), outline=INK, width=lw(3.6))
    else:
        g.ellipse(box(hx, hy, hr, hr * 0.96), fill=sp["fur"], outline=INK, width=lw(3.6))
    if sp.get("stripes") or kind == "marco":
        pass
    elif kind == "gufo":                     # owl: facial disc
        for s in (-1, 1):
            g.ellipse(box(hx + s * 36, hy - 4, 44, 44), fill=sp["muzzle"])
    elif kind != "marco" and not sp.get("stripes"):   # muzzle patch
        g.ellipse(box(hx, hy + 40, 50, 36), fill=sp["muzzle"])

    # --- eyes
    ex, ey, er = (34 if kind != "marco" else 30), hy - 6 - (8 if kind == "marco" else 0), (22 if kind != "gufo" else 30)
    big = mood == "shock"
    for s in (-1, 1):
        cx = hx + s * ex
        rx, ry = er * (1.15 if big else 1.0), er * (1.25 if big else 1.15)
        if blink:
            g.arc(box(cx, ey, rx, ry * 0.4), 200, 340, fill=INK, width=lw(3.4))
            continue
        g.ellipse(box(cx, ey, rx, ry), fill=WH, outline=INK, width=lw(3.0))
        pr = er * (0.5 if kind != "gufo" else 0.62)
        px = cx + look * er * 0.35 + (2 if s < 0 else -2)
        if sp.get("iris"):
            g.ellipse(box(px, ey + 3, pr, pr), fill=sp["iris"])
        g.ellipse(box(px, ey + 3, pr * 0.55, pr * 0.55), fill=INK)
        g.ellipse(box(px + pr * 0.35, ey - pr * 0.3, pr * 0.22, pr * 0.22), fill=WH)
        if sp.get("lids") or mood == "smirk":          # half-closed lid: the clever look
            g.chord(box(cx, ey, rx + 1, ry + 1), 180, 360, fill=sp["fur"], outline=INK, width=lw(3.0))
    # brows
    bw = lw(5.0)
    if sp.get("brows") == "white":
        for s in (-1, 1):
            g.line([P(hx + s * 16, ey - 34), P(hx + s * 54, ey - 40)], fill=(245, 245, 245), width=lw(9))
    if mood == "angry" or sp.get("brows") == "sly":
        for s in (-1, 1):
            up = -6 if mood != "angry" else 8
            g.line([P(hx + s * 14, ey - 30 + (0 if mood != "angry" else 6)), P(hx + s * 50, ey - 36 - up)],
                   fill=INK, width=bw)
    if mood == "sad":
        for s in (-1, 1):
            g.line([P(hx + s * 16, ey - 36), P(hx + s * 48, ey - 28)], fill=INK, width=bw)

    # glasses
    if sp.get("glasses") == "round":
        for s in (-1, 1):
            g.ellipse(box(hx + s * ex, ey, er + 8, er + 8), outline=(60, 50, 40), width=lw(3.4))
        g.line([P(hx - ex + er + 8, ey), P(hx + ex - er - 8, ey)], fill=(60, 50, 40), width=lw(3.0))
    if sp.get("glasses") == "half":
        for s in (-1, 1):
            g.chord(box(hx + s * ex, ey + 18, er + 4, 14), 0, 180, outline=(200, 170, 60), width=lw(3.2))
        g.line([P(hx - ex + er, ey + 18), P(hx + ex - er, ey + 18)], fill=(200, 170, 60), width=lw(3.0))

    # --- nose / beak, mouth
    if sp.get("beak"):
        g.polygon([P(hx - 14, hy + 30), P(hx + 14, hy + 30), P(hx, hy + 58)], fill=(246, 190, 40), outline=INK,
                  width=lw(2.8))
        my = hy + 66
    elif kind == "marco":
        g.ellipse(box(hx, hy + 38, 11, 8), fill=INK)
        my = hy + 56
    else:
        g.ellipse(box(hx, hy + 22, 12, 9), fill=INK)
        my = hy + 46
    mw = 22
    if mood == "shock":
        g.ellipse(box(hx, my + 8, 12, 15), fill=(110, 30, 50), outline=INK, width=lw(3.0))
    elif mood == "smile":
        g.chord(box(hx, my - 2, mw, 16), 0, 180, fill=(110, 30, 50), outline=INK, width=lw(3.0))
    elif mood == "smirk":
        g.arc(box(hx + 6, my - 6, mw, 12), 10, 150, fill=INK, width=lw(3.6))
    elif mood == "sad":
        g.arc(box(hx, my + 12, 16, 10), 200, 340, fill=INK, width=lw(3.4))
    elif mood == "angry":
        g.line([P(hx - 16, my + 6), P(hx + 16, my + 2)], fill=INK, width=lw(3.6))
    else:
        g.arc(box(hx, my - 4, 14, 8), 20, 160, fill=INK, width=lw(3.4))
    if sp.get("whiskers"):
        for s in (-1, 1):
            for dy in (-4, 8):
                g.line([P(hx + s * 30, hy + 30 + dy), P(hx + s * 82, hy + 24 + dy * 1.6)], fill=INK, width=lw(2.2))
    if sp.get("cheeks"):
        for s in (-1, 1):
            g.ellipse(box(hx + s * 52, hy + 32, 14, 8), fill=(250, 170, 190))

    # accessories over the body
    if acc == "pearls":
        for i in range(9):
            a = math.radians(200 + i * 17.5)
            g.ellipse(box(nx + math.cos(a) * 50, 268 - math.sin(a) * 26, 7, 7), fill=WH, outline=INK, width=lw(1.8))
    if acc == "chain":
        g.arc(box(nx, 300, 46, 40), 20, 160, fill=(250, 200, 40), width=lw(6))
        g.ellipse(box(nx, 342, 12, 12), fill=(250, 200, 40), outline=INK, width=lw(2.4))

    out = img.resize((int(W * height / H), int(height)), Image.LANCZOS)
    return out.transpose(Image.FLIP_LEFT_RIGHT) if flip else out


if __name__ == "__main__":
    import sys
    sys.path.insert(0, "/home/claude/v5")
    import vito5
    moods = {"giulia": "smirk", "marco": "smirk", "sara": "neutral", "gufo": "neutral", "ettore": "smile"}
    sheet = Image.new("RGBA", (300 * 6 + 40, 520), (60, 46, 110, 255))
    try:
        v = vito5.figure(height=420)
        sheet.alpha_composite(v.convert("RGBA"), (20, 60))
    except Exception as ex:  # noqa: BLE001
        print("vito:", ex)
    for i, kd in enumerate(["ettore", "gufo", "giulia", "marco", "sara"]):
        sheet.alpha_composite(critter(kd, moods[kd]), (320 + i * 300, 60))
    sheet.convert("RGB").save("/tmp/cast_sheet.jpg", quality=90)
    alt = Image.new("RGBA", (300 * 5, 470), (60, 46, 110, 255))
    for i, md in enumerate(["neutral", "smile", "smirk", "shock", "sad"]):
        alt.alpha_composite(critter("sara", md), (i * 300, 20))
    alt.convert("RGB").save("/tmp/cast_moods.jpg", quality=90)
    print("ok")
