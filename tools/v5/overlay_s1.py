"""Episode 1 of «Lo sconosciuto nelle foto»: bakes the readable details into Gemini's upscaled pictures (25/12/2026).
- studio: Elena's handwriting «per quando / non ci sarò più» on the blank label of the box lid, in perspective
- telefono: a lock screen on the blank phone screen (date and clock of the wake night, a message from «Marta»
  with a preview of the wake photo); the screen mask keeps fingers and the notch on top
- photo prints: an orange date imprint in the corner, like a film camera
Writes <name>_x.jpg next to the hi-res pictures; the originals are left as they are."""
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HI = "/home/claude/assets/sconosciuto/hi"
CAVEAT = "/home/claude/fonts/dl/Caveat.ttf"
INTER = "/home/claude/fonts/dl/Inter.ttf"


def caveat(size, wght=700):
    f = ImageFont.truetype(CAVEAT, size)
    f.set_variation_by_axes([wght])
    return f


def inter(size, wght=400):
    f = ImageFont.truetype(INTER, size)
    f.set_variation_by_axes([min(32, max(14, size / 2)), wght])
    return f


def find_quad(img, roi, thr_v, thr_s):
    """corners (tl, tr, br, bl) of the largest bright, colourless region inside roi=(x0,y0,x1,y1)"""
    x0, y0, x1, y1 = roi
    hsv = cv2.cvtColor(img[y0:y1, x0:x1], cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 2] > thr_v) & (hsv[..., 1] < thr_s)).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    comp = (lab == k).astype(np.uint8) * 255
    c = max(cv2.findContours(comp, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0], key=cv2.contourArea)
    hull = cv2.convexHull(c)
    for eps in (0.01, 0.015, 0.02, 0.03, 0.04, 0.05, 0.07, 0.09):
        ap = cv2.approxPolyDP(hull, eps * cv2.arcLength(hull, True), True)
        if len(ap) == 4:
            break
    p = ap.reshape(-1, 2).astype(np.float32) + [x0, y0]
    return p, comp, (x0, y0)


def tight_quad(q, comp, off):
    """refit each side of quad q to the region's contour (ignoring the rounded corners); corners = intersections"""
    c = max(cv2.findContours(comp, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)
    pts = c.reshape(-1, 2).astype(np.float32) + np.float32(off)
    lines = []
    for i in range(4):
        a, b = q[i], q[(i + 1) % 4]
        d = (b - a) / np.hypot(*(b - a))
        n = np.float32([-d[1], d[0]])
        t = (pts - a) @ d / np.hypot(*(b - a))
        dist = np.abs((pts - a) @ n)
        keep = (t > 0.15) & (t < 0.85)
        if i == 0:                                   # the top side has the notch in its middle
            keep = ((t > 0.07) & (t < 0.24)) | ((t > 0.76) & (t < 0.93))
        sel = pts[keep & (dist < 40)]
        vx, vy, x0, y0 = cv2.fitLine(sel, cv2.DIST_HUBER, 0, 0.01, 0.01).ravel()
        lines.append((np.float32([x0, y0]), np.float32([vx, vy])))
    out = []
    for i in range(4):
        (p1, d1), (p2, d2) = lines[i - 1], lines[i]
        A = np.float32([[d1[0], -d2[0]], [d1[1], -d2[1]]])
        s_, _ = np.linalg.solve(A, p2 - p1)
        out.append(p1 + s_ * d1)
    return np.float32(out)


def order(p, long_axis):
    """tl, tr, br, bl for a quad whose text runs along its longer (long_axis='w') or shorter side"""
    s = p.sum(1)
    c = p.mean(0)
    ang = np.arctan2(p[:, 1] - c[1], p[:, 0] - c[0])
    p = p[np.argsort(ang)]            # clockwise from the left (image coordinates: y down)
    # rotate so that edge 0->1 is the top edge of the text
    best = None
    for r in range(4):
        q = np.roll(p, -r, axis=0)
        top = q[1] - q[0]
        side = q[3] - q[0]
        lt, ls = np.hypot(*top), np.hypot(*side)
        ok = (lt >= ls) if long_axis == "w" else (lt <= ls)
        # the top edge must run left to right, and the side edge must go down
        if ok and top[0] > 0 and side[1] > 0:
            best = q
    return best


def warp_onto(base, layer_rgba, quad):
    h, w = layer_rgba.shape[:2]
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    M = cv2.getPerspectiveTransform(src, np.float32(quad))
    H, W = base.shape[:2]
    return cv2.warpPerspective(layer_rgba, M, (W, H), flags=cv2.INTER_AREA if w > 2 * W else cv2.INTER_LINEAR,
                               borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))


# ---------------------------------------------------------------- the label
def label():
    img = cv2.imread(f"{HI}/studio.jpg")
    p, _, _ = find_quad(img, (1200, 2700, 2160, 3480), 212, 64)
    q = order(p, "w")
    W, H = 1400, 820
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lines = ["per quando", "non ci sarò più"]
    size = 300
    while True:
        f = caveat(size)
        if max(f.getlength(t) for t in lines) < W * 0.84 and size * 2.05 < H * 0.92:
            break
        size -= 6
    rng = np.random.default_rng(3)
    y = (H - size * 2.0) / 2 - size * 0.1
    for li, t in enumerate(lines):
        x = (W - f.getlength(t)) / 2 + (-30 if li == 0 else 25)
        for word in t.split(" "):
            wl = f.getlength(word + " ")
            tile = Image.new("RGBA", (int(wl + 60), int(size * 1.6)), (0, 0, 0, 0))
            ImageDraw.Draw(tile).text((20, size * 0.15), word, font=f, fill=(26, 30, 60, 232))
            tile = tile.rotate(float(rng.uniform(-2.5, 2.5)), resample=Image.BICUBIC, expand=False)
            lay.alpha_composite(tile, (int(x - 20), int(y + rng.uniform(-8, 8))))
            x += wl
        y += size * 1.0
    lay = lay.rotate(-3, resample=Image.BICUBIC)        # the hand writes slightly uphill
    lay = lay.filter(ImageFilter.GaussianBlur(1.2))
    warped = warp_onto(img, cv2.cvtColor(np.array(lay), cv2.COLOR_RGBA2BGRA), q)
    a = warped[..., 3:4].astype(np.float32) / 255.0
    ink = warped[..., :3].astype(np.float32)
    base = img.astype(np.float32)
    mult = base * (ink / 255.0)                          # ink sits in the paper, its grain shows through
    out = base * (1 - a) + mult * a
    cv2.imwrite(f"{HI}/studio_x.jpg", out.clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
    print("label quad", q.round(1).tolist(), "font", size)
    return q


# ---------------------------------------------------------------- the lock screen
def rrect(d, box, r, fill):
    d.rounded_rectangle(box, r, fill=fill)


def lock_screen(W, H):
    im = Image.new("RGB", (W, H))
    g = np.linspace(0, 1, H)[:, None]
    top, bot = np.array([34, 46, 82]), np.array([10, 13, 26])
    grad = (top * (1 - g) + bot * g)[:, None, :].repeat(W, 1).reshape(H, W, 3)
    yy, xx = np.mgrid[0:H, 0:W]
    glow = np.exp(-(((xx - W * 0.7) / (W * 0.6)) ** 2 + ((yy - H * 0.25) / (H * 0.3)) ** 2))[..., None]
    grad = grad + glow * np.array([40, 30, 70])
    im = Image.fromarray(grad.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im, "RGBA")          # RGB base + RGBA fills = translucent shapes blend in
    # status bar: signal and battery on the right, beside the notch
    x = W - 230
    for i in range(4):
        h = 14 + i * 9
        d.rounded_rectangle((x + i * 20, 92 - h, x + i * 20 + 12, 92), 3, fill=(255, 255, 255, 235))
    d.rounded_rectangle((W - 130, 58, W - 62, 94), 9, outline=(255, 255, 255, 200), width=4)
    d.rounded_rectangle((W - 124, 64, W - 88, 88), 5, fill=(255, 255, 255, 235))
    d.rounded_rectangle((W - 58, 70, W - 52, 82), 2, fill=(255, 255, 255, 200))
    # padlock
    cx = W // 2
    d.rounded_rectangle((cx - 26, 190, cx + 26, 232), 8, fill=(255, 255, 255, 230))
    d.arc((cx - 18, 160, cx + 18, 206), 180, 360, fill=(255, 255, 255, 230), width=7)
    # date and clock
    f = inter(58, 600)
    t = "sabato 14 novembre"
    d.text((cx - f.getlength(t) / 2, 270), t, font=f, fill=(255, 255, 255, 220))
    f = inter(250, 700)
    t = "23:47"
    d.text((cx - f.getlength(t) / 2, 330), t, font=f, fill=(255, 255, 255, 245))
    # notification card
    x0, y0, x1, y1 = 46, 700, W - 46, 1520
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 14, x1, y1 + 14), 56, fill=110)
    im = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), im, sh.filter(ImageFilter.GaussianBlur(22)))
    d = ImageDraw.Draw(im, "RGBA")
    rrect(d, (x0, y0, x1, y1), 56, (246, 246, 248, 245))
    # app icon: generic speech bubble on a blue tile
    ix, iy = x0 + 44, y0 + 44
    rrect(d, (ix, iy, ix + 84, iy + 84), 22, (64, 132, 255, 255))
    d.ellipse((ix + 16, iy + 20, ix + 68, iy + 60), fill=(255, 255, 255, 255))
    d.polygon([(ix + 26, iy + 52), (ix + 20, iy + 70), (ix + 40, iy + 58)], fill=(255, 255, 255, 255))
    f = inter(36, 600)
    d.text((ix + 108, iy + 22), "MESSAGGI", font=f, fill=(120, 120, 128, 255))
    t = "ora"
    d.text((x1 - 44 - f.getlength(t), iy + 22), t, font=f, fill=(120, 120, 128, 255))
    d.text((x0 + 44, iy + 120), "Marta", font=inter(60, 700), fill=(18, 18, 22, 255))
    d.text((x0 + 44, iy + 200), "Ecco le foto di stasera", font=inter(52, 400), fill=(40, 40, 46, 255))
    # preview of the wake photo
    veg = Image.open(f"{HI}/veglia.jpg").convert("RGB")
    vw, vh = veg.size
    pw, ph = x1 - x0 - 88, 0
    ph = int(pw * 9 / 16)
    cy = int(vh * 0.40)
    crop = veg.crop((0, cy - int(vw * 9 / 32), vw, cy + int(vw * 9 / 32))).resize((pw, ph), Image.LANCZOS)
    m = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, pw - 1, ph - 1), 30, fill=255)
    im.paste(crop, (x0 + 44, iy + 300), m)
    # a second, stacked message
    d = ImageDraw.Draw(im, "RGBA")
    rrect(d, (x0 + 40, y1 + 34, x1 - 40, y1 + 150), 44, (236, 236, 240, 200))
    d.text((x0 + 90, y1 + 66), "Marta  ·  altre 3 foto", font=inter(44, 500), fill=(60, 60, 68, 255))
    # torch and camera buttons, home bar
    for bx in (150, W - 150):
        d.ellipse((bx - 72, H - 330, bx + 72, H - 186), fill=(255, 255, 255, 46))
    d.rounded_rectangle((150 - 14, H - 290, 150 + 14, H - 226), 6, outline=(255, 255, 255, 230), width=5)
    d.rounded_rectangle((W - 150 - 34, H - 280, W - 150 + 34, H - 234), 10, outline=(255, 255, 255, 230), width=5)
    d.ellipse((W - 150 - 13, H - 270, W - 150 + 13, H - 244), outline=(255, 255, 255, 230), width=5)
    d.rounded_rectangle((W // 2 - 150, H - 70, W // 2 + 150, H - 56), 7, fill=(255, 255, 255, 220))
    return im


def phone():
    img = cv2.imread(f"{HI}/telefono.jpg")
    p, comp, (ox, oy) = find_quad(img, (540, 990, 1920, 2880), 222, 40)
    q = order(p, "h")
    q = tight_quad(q, comp, (ox, oy))
    tl, tr, br, bl = q
    lw = (np.hypot(*(tr - tl)) + np.hypot(*(br - bl))) / 2
    lh = (np.hypot(*(bl - tl)) + np.hypot(*(br - tr))) / 2
    W = 1000
    H = int(W * lh / lw)
    ui = lock_screen(W, H).convert("RGBA")
    # grow the quad a little so the UI reaches into the rounded corners; the mask trims it
    c = q.mean(0)
    qg = c + (q - c) * 1.01
    warped = warp_onto(img, cv2.cvtColor(np.array(ui), cv2.COLOR_RGBA2BGRA), qg)
    # mask: the white screen pixels only (fingers, frame and notch stay on top), softened
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 2] > 200) & (hsv[..., 1] < 50)).astype(np.uint8) * 255
    roi = np.zeros_like(m)
    cv2.fillConvexPoly(roi, qg.astype(np.int32), 255)
    m = cv2.bitwise_and(m, roi)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    m = ((lab == k) * 255).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    m = cv2.erode(m, np.ones((3, 3), np.uint8))
    m = cv2.GaussianBlur(m, (0, 0), 1.6)
    a = (m.astype(np.float32) / 255.0)[..., None]
    scr = cv2.GaussianBlur(warped[..., :3], (0, 0), 0.7).astype(np.float32)
    out = img.astype(np.float32) * (1 - a) + scr * a
    # the screen lights the hand a little less than the white did: a soft cool spill around it
    cv2.imwrite(f"{HI}/telefono_x.jpg", out.clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
    print("screen quad", q.round(1).tolist(), "ui", W, H)
    return q


# ---------------------------------------------------------------- date imprints
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc",
       "7": "abc", "8": "abcdefg", "9": "abcdfg", "'": "q"}


def seven_seg(text, h):
    """orange film-camera date imprint (hexagonal seven-segment digits, slanted, glowing); returns RGBA"""
    w, t, g, sl = 0.52 * h, 0.15 * h, 0.035 * h, 0.12
    adv = {" ": 0.55 * h, "'": 0.22 * h}
    W = int(sum(adv.get(ch, w + 0.3 * h) for ch in text) + 2 * h)
    im = Image.new("RGBA", (W, 2 * h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    col = (255, 122, 24, 255)
    x, y0 = h * 0.8, h * 0.5

    def P(px, py):                                   # italic slant around the baseline
        return (px + sl * (y0 + h - py), py)

    def seg(ax, ay, bx, by):
        if ay == by:                                 # horizontal
            x1, x2, yc = ax + g, bx - g, ay
            pts = [(x1, yc), (x1 + t / 2, yc - t / 2), (x2 - t / 2, yc - t / 2), (x2, yc), (x2 - t / 2, yc + t / 2),
                   (x1 + t / 2, yc + t / 2)]
        else:
            y1, y2, xc = ay + g, by - g, ax
            pts = [(xc, y1), (xc + t / 2, y1 + t / 2), (xc + t / 2, y2 - t / 2), (xc, y2), (xc - t / 2, y2 - t / 2),
                   (xc - t / 2, y1 + t / 2)]
        d.polygon([P(*q) for q in pts], fill=col)

    for ch in text:
        if ch == " ":
            x += adv[" "]
            continue
        if ch == "'":
            d.polygon([P(x + 0.05 * h, y0), P(x + 0.15 * h, y0), P(x + 0.08 * h, y0 + 0.3 * h), P(x, y0 + 0.3 * h)], fill=col)
            x += adv["'"]
            continue
        hh = h / 2
        S = {"a": (x, y0, x + w, y0), "g": (x, y0 + hh, x + w, y0 + hh), "d": (x, y0 + h, x + w, y0 + h),
             "f": (x, y0, x, y0 + hh), "b": (x + w, y0, x + w, y0 + hh), "e": (x, y0 + hh, x, y0 + h),
             "c": (x + w, y0 + hh, x + w, y0 + h)}
        for k in SEG[ch]:
            seg(*S[k])
        x += w + 0.3 * h
    glow = im.filter(ImageFilter.GaussianBlur(h * 0.14))
    return Image.alpha_composite(glow, im.filter(ImageFilter.GaussianBlur(h * 0.015)))


DATES = {"battesimo": "'99  6 13", "compleanno": "'05  4 18", "comunione": "'07  5 20",
         "diploma": "'18  7  9", "laurea": "'21 10 22"}


def stamps():
    for name, txt in DATES.items():
        im = Image.open(f"{HI}/{name}.jpg").convert("RGB")
        W, H = im.size
        st = seven_seg(txt.replace("  ", " "), int(H * 0.018))
        x = int(W * 0.955 - st.width + st.height * 0.5)
        y = int(H * 0.962 - st.height * 0.75)
        base = im.convert("RGBA")
        # screen-like blend: the imprint is light burnt into the film
        layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
        layer.alpha_composite(st, (x, y))
        a = np.array(layer)[..., 3:4].astype(np.float32) / 255
        rgb = np.array(layer)[..., :3].astype(np.float32)
        b = np.array(base)[..., :3].astype(np.float32)
        scr = 255 - (255 - b) * (255 - rgb) / 255
        out = b * (1 - a) + scr * a
        Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(f"{HI}/{name}_x.jpg", quality=94)
        print("stamp", name, txt, (x, y), st.size)


if __name__ == "__main__":
    label()
    phone()
    stamps()
