"""Our handwriting on Gemini's letters and photo back (puntate 3-5) and the side-by-side of the two faces (puntata 5).
Positions measured on Gemini's 756x1344 pictures, as fractions; output: hi/<name>_x.jpg (picked first by s1_common.pic)."""
from bake_text import bake
from PIL import Image, ImageDraw

HI = "/home/claude/assets/sconosciuto/hi/"
BLUE, PENCIL = (28, 46, 110), (74, 74, 82)

# puntata 3: the envelope «Per R.», the last line of the letter, the date and the first words before the scribble
bake(HI + "ep03_s4_lettera.jpg", HI + "ep03_s4_lettera_x.jpg", [
    dict(text="Per R.", x=0.755, y=0.625, size=0.034, angle=-24, weight="600", color=BLUE, alpha=0.90, seed=3),
    dict(text="Mi manchi ogni giorno.", x=0.41, y=0.876, size=0.019, angle=9, weight="600", color=BLUE, alpha=0.92, seed=5)])
bake(HI + "ep03_s5_cancellato.jpg", HI + "ep03_s5_cancellato_x.jpg", [
    dict(text="14 marzo 1999", x=0.63, y=0.468, size=0.019, angle=4, weight="600", color=BLUE, alpha=0.92, seed=2),
    dict(text="Oggi è nato tuo", x=0.43, y=0.650, size=0.021, angle=4, weight="600", color=BLUE, alpha=0.93, seed=4)])
# puntata 4: the date on the white border (pencil) and the back of the photo (Elena's blue ink, like the letters)
bake(HI + "ep04_s1_ricomposta.jpg", HI + "ep04_s1_ricomposta_x.jpg", [
    dict(text="marzo 1982", x=0.33, y=0.853, size=0.013, angle=3, weight="600", color=PENCIL, alpha=0.92, seed=6)])
bake(HI + "ep04_s2_retro.jpg", HI + "ep04_s2_retro_x.jpg", [
    dict(text="R., tre giorni", x=0.42, y=0.40, size=0.034, angle=8, weight="600", color=BLUE, alpha=0.93, seed=8)])

# puntata 5: the boy above, Elena at 16 below, same crop around the eyes
W, H = 2268, 4032
cw = int(0.80 * W); ch = int(cw * (H / 2) / W)
x0, y0 = int(0.53 * W - cw / 2), int(0.42 * H - ch / 2)
yt = y0 - int(0.055 * H * cw / W)                 # his eyes a little lower, clear of the «PUNTATA 5» badge
top = Image.open(HI + "ep05_s1_ragazzo.jpg").convert("RGB").resize((W, H)).crop((x0, yt, x0 + cw, yt + ch)).resize((W, H // 2), Image.LANCZOS)
bot = Image.open(HI + "ep05_s2_occhi_elena.jpg").convert("RGB").resize((W, H)).crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H // 2), Image.LANCZOS)
im = Image.new("RGB", (W, H)); im.paste(top, (0, 0)); im.paste(bot, (0, H // 2))
d = ImageDraw.Draw(im); d.rectangle((0, H // 2 - 7, W, H // 2 + 7), fill=(245, 240, 230))
im.save(HI + "ep05_occhi_x.jpg", quality=93)
s = W / cw
for name, (ex, ey) in {"occhio sx": (0.32, 0.40), "occhio dx": (0.74, 0.44)}.items():
    px, py, pt = (ex * W - x0) * s, (ey * H - y0) * s, (ey * H - yt) * s
    print(name, "sopra", round(px / W, 3), round(pt / H, 3), "sotto", round(px / W, 3), round((py + H / 2) / H, 3))
print("ok")
