"""Vito, the fixed character of «Vito Spiega» (orange fox, teal hoodie with a yellow «?»).

Redrawn on 23/12/2026 after the workspace reset, from measurements of Vito_pose.png (the sheet rendered on 22/12 by
the original vito.py), so that he stays the same. Geometry is in sheet pixels (cell 320 x 470, head centre 159.5, 186.5).
Animation (approved by Emmanuele on 23/12): arms glide between poses with a small overshoot, the tail sways, irregular
blinks, the mouth opens while he talks, a soft contact shadow keeps him on the ground.

figure(pose, mood, open_mouth, blink, height_px, flip, prev=None, k=1.0, tail_deg=0.0) -> RGBA PIL image
anchor: the returned image is 320 x 350 sheet units scaled; (159.5, 401) is the point between the shoes.
"""
import functools
import math

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OR, CR, TE, YE = (245, 130, 40), (255, 248, 238), (20, 150, 140), (255, 210, 63)
LG, WH, INK, EAR_IN = (40, 40, 70), (255, 255, 255), (24, 14, 56), (80, 40, 60)
MOUTH_IN, TONGUE = (112, 26, 44), (240, 100, 115)
X0, Y0, CW, CH = 0.0, 70.0, 320.0, 350.0      # canvas in sheet units
HX, HY, HR = 159.5, 186.5, 62.5               # head centre and fill radius
SHOULDER = {"L": (132.0, 263.0), "R": (187.0, 263.0)}
HANDS = {   # (left hand, right hand) as seen on screen, Vito facing right
    "idle": ((103.3, 332.0), (215.9, 332.0)),
    "talk": ((93.2, 323.2), (233.6, 245.9)),
    "point": ((97.5, 330.8), (279.0, 259.0)),
    "shock": ((76.7, 204.4), (242.5, 204.3)),
    "shrug": ((70.8, 272.7), (248.5, 272.7)),
    "think": ((100.4, 332.1), (177.4, 237.1)),
    "cheer": ((87.5, 192.6), (231.7, 192.6)),
    "hold": ((100.4, 330.8), (248.5, 290.5)),
}
FONT_Q = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"


def _back(k, s=1.5):
    k -= 1.0
    return 1.0 + k * k * ((s + 1.0) * k + s)


def _mirror_pts(pts):
    return [(2 * HX - x, y) for x, y in pts]


def _rot(pts, c, deg):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    return [(c[0] + (x - c[0]) * ca - (y - c[1]) * sa, c[1] + (x - c[0]) * sa + (y - c[1]) * ca) for x, y in pts]


def _hands(prev, pose, k):
    a = HANDS.get(pose, HANDS["idle"])
    if not prev or prev == pose or k >= 1.0:
        return a
    b, e = HANDS.get(prev, HANDS["idle"]), _back(k)
    return tuple((p0[0] + (p1[0] - p0[0]) * e, p0[1] + (p1[1] - p0[1]) * e) for p0, p1 in zip(b, a))


def _bezier(p0, p1, p2, n=24):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in (i / n for i in range(n + 1))]


@functools.lru_cache(maxsize=512)
def figure(pose="idle", mood="smile", open_mouth=False, blink=False, height=360, flip=False, prev=None, k=1.0,
           tail_deg=0.0):
    S = height / 315.0 * 3                      # supersampling x3, 315 sheet units = ear tip to shoe bottom
    W, H = int(CW * S), int(CH * S)
    P = lambda x, y: ((x - X0) * S, (y - Y0) * S)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lw = lambda w: max(1, int(round(w * S)))

    # contact shadow under the shoes
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).ellipse([*P(100, 391), *P(219, 404)], fill=90)
    sh = sh.filter(ImageFilter.GaussianBlur(4 * S))
    im.paste((0, 0, 0, 255), (0, 0), sh)
    g = ImageDraw.Draw(im)

    # tail, behind the body, swaying around its root
    root = (186.0, 348.0)
    tail = _rot([(186.0, 352.0), (262.0, 318.0), (277.5, 364.0)], root, tail_deg)
    g.polygon([P(*p) for p in tail], fill=OR, outline=INK)
    (tx, ty), = _rot([(282.5, 311.5)], root, tail_deg)
    g.ellipse([*P(tx - 21.5, ty - 15.5), *P(tx + 21.5, ty + 15.5)], fill=CR, outline=INK, width=lw(2.8))

    # legs and shoes
    for x0 in (129.0, 172.0):
        g.polygon([P(x0, 326), P(x0 + 18, 326), P(x0 + 17, 391), P(x0 + 1, 391)], fill=LG, outline=INK)
    for cx in (128.5, 190.5):
        g.ellipse([*P(cx - 19, 387.5), *P(cx + 19, 401.5)], fill=WH, outline=INK, width=lw(2.4))

    # hoodie and «?»
    g.rounded_rectangle([*P(121, 243), *P(199, 336)], radius=16 * S, fill=TE, outline=INK, width=lw(3.0))
    f = ImageFont.truetype(FONT_Q, int(40 * S))
    g.text(P(160, 292), "?", font=f, fill=YE, anchor="mm")

    # arms
    hands = _hands(prev, pose, k)
    for side, hand in zip(("L", "R"), hands):
        a = P(*SHOULDER[side]); b = P(*hand)
        g.line([a, b], fill=INK, width=lw(18.5))
        for q in (a, b):
            r = 9.25 * S
            g.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=INK)
        g.line([a, b], fill=TE, width=lw(13.0))
        r = 6.5 * S
        g.ellipse([a[0] - r, a[1] - r, a[0] + r, a[1] + r], fill=TE)
    pointing = (pose == "point" and k > 0.6) or (prev == "point" and k < 0.4)
    for side, hand in zip(("L", "R"), hands):
        if side == "R" and pose == "think" and k > 0.5:
            continue                              # drawn in front of the face
        _hand(g, P, hand, S, finger=(side == "R" and pointing))

    # head: ears, circle, cream muzzle, outline
    for pts, inner in (([(91.5, 89), (89, 162), (134, 139)], [(96, 106), (96, 151), (119, 142)]),):
        for mirror in (False, True):
            o = _mirror_pts(pts) if mirror else pts
            i = _mirror_pts(inner) if mirror else inner
            g.polygon([P(*p) for p in o], fill=OR)
            g.line([P(*p) for p in o + [o[0]]], fill=INK, width=lw(3.0), joint="curve")
            g.polygon([P(*p) for p in i], fill=EAR_IN)
    hb = [*P(HX - HR, HY - HR), *P(HX + HR, HY + HR)]
    g.ellipse(hb, fill=OR)
    cream = Image.new("L", (W, H), 0)
    ImageDraw.Draw(cream).ellipse(hb, fill=255)
    ImageDraw.Draw(cream).rectangle([0, 0, W, P(0, 213.5)[1]], fill=0)
    im.paste(CR + (255,), (0, 0), cream)
    g = ImageDraw.Draw(im)
    g.ellipse([*P(HX - HR - 1.6, HY - HR - 1.6), *P(HX + HR + 1.6, HY + HR + 1.6)], outline=INK, width=lw(3.4))

    _face(g, P, S, lw, mood, open_mouth, blink)
    if pose == "think" and k > 0.5:
        _hand(g, P, hands[1], S)

    out = im.resize((W // 3, H // 3), Image.LANCZOS)
    # soft drop shadow, as on the original sheet
    a = out.getchannel("A").filter(ImageFilter.GaussianBlur(max(1, height / 315 * 4)))
    shadow = Image.new("RGBA", out.size, (20, 14, 50, 0))
    shadow.putalpha(a.point(lambda v: int(v * 0.32)))
    base = Image.new("RGBA", out.size, (0, 0, 0, 0))
    off = (int(round(height / 315 * 4)), int(round(height / 315 * 3)))
    base.alpha_composite(shadow, off)
    base.alpha_composite(out)
    return base.transpose(Image.FLIP_LEFT_RIGHT) if flip else base


def _hand(g, P, hand, S, finger=False):
    c = P(*hand)
    if finger:
        tip = P(hand[0] + 15, hand[1] - 1.5)
        g.line([c, tip], fill=INK, width=max(1, int(7.5 * S)))
        g.line([c, tip], fill=OR, width=max(1, int(3.6 * S)))
    r, ri = 9.9 * S, 7.5 * S
    g.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=INK)
    g.ellipse([c[0] - ri, c[1] - ri, c[0] + ri, c[1] + ri], fill=OR)


def _face(g, P, S, lw, mood, open_mouth, blink):
    w = lw(3.6)
    line = lambda a, b: g.line([P(*a), P(*b)], fill=INK, width=w)
    if mood == "shock" and not blink:
        line((120, 143), (146, 143)); line((174, 143), (200, 143))
        for cx in (132.0, 187.0):
            g.ellipse([*P(cx - 15, 156), *P(cx + 15, 194)], fill=WH, outline=INK, width=lw(3.0))
            g.ellipse([*P(cx + 2 - 5.6, 174 - 5.6), *P(cx + 2 + 5.6, 174 + 5.6)], fill=INK)
            g.ellipse([*P(cx + 4.5 - 1.9, 171.5 - 1.9), *P(cx + 4.5 + 1.9, 171.5 + 1.9)], fill=WH)
    else:
        if mood == "worried":
            line((120, 148), (146, 157)); line((174, 157), (200, 148))
        elif mood == "sly":
            line((120, 150), (146, 150)); line((174, 157), (200, 148))
        elif mood == "shock":
            line((120, 143), (146, 143)); line((174, 143), (200, 143))
        else:
            line((120, 150), (146, 150)); line((174, 150), (200, 150))
        for cx in (133.0, 187.0):               # happy closed eyes (also the blink)
            g.arc([*P(cx - 15, 168), *P(cx + 15, 182)], 200, 340, fill=INK, width=w)
    g.ellipse([*P(150.5, 199.5), *P(169.5, 212.5)], fill=INK)
    if mood == "shock" or open_mouth:
        big = mood == "shock"
        cx, ty, rx, ry = 160.0, (235.0 if big else 229.0), (19.0 if big else 12.5), (12.0 if big else 8.5)
        box = [*P(cx - rx, ty - ry), *P(cx + rx, ty + ry)]
        g.chord(box, 0, 180, fill=MOUTH_IN, outline=INK, width=lw(3.0))
        g.chord([*P(cx - rx * 0.5, ty + ry * 0.35), *P(cx + rx * 0.5, ty + ry * 0.98)], 180, 360, fill=TONGUE)
        g.line([P(cx - rx, ty), P(cx + rx, ty)], fill=INK, width=lw(3.0))
    elif mood == "worried":
        g.arc([*P(143, 230), *P(173, 246)], 200, 340, fill=INK, width=w)
    elif mood == "sly":
        g.line(_bezier(P(144, 232), P(156, 241), P(171, 226)), fill=INK, width=w, joint="curve")
    else:
        g.arc([*P(143, 219), *P(177, 237)], 20, 160, fill=INK, width=w)


if __name__ == "__main__":
    import sys
    ref = Image.open("/home/claude/vito_ref/Vito_pose.png").convert("RGBA")
    poses = [("idle", "smile"), ("talk", "smile"), ("point", "grin"), ("shock", "shock"), ("shrug", "smile"),
             ("think", "smile"), ("cheer", "grin"), ("hold", "sly"), ("point", "sly"), ("talk", "worried")]
    sheet = Image.new("RGBA", (1600, 1000), (246, 244, 255, 255))
    for i, (p, m) in enumerate(poses):
        f = figure(p, m, False, False, 315)
        x = 320 * (i % 5) + int(X0); y = 470 * (i // 5) + int(Y0)
        sheet.alpha_composite(f, (x, y))
    sheet.save("/home/claude/v5/vito5_sheet.png")
    # side by side with the reference for the first row
    cmp = Image.new("RGB", (1600, 760), (255, 255, 255))
    cmp.paste(ref.crop((0, 60, 1600, 440)).convert("RGB"), (0, 0))
    cmp.paste(sheet.crop((0, 60, 1600, 440)).convert("RGB"), (0, 380))
    cmp.save("/home/claude/v5/vito5_cmp.png")
    print("ok")
