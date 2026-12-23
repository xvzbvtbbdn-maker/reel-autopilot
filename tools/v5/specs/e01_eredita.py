"""L'eredità di nonno Ettore, puntata 1 (27/12/2026 18:30)."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import functools  # noqa: E402

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import cast5 as C  # noqa: E402
import props5 as P  # noqa: E402
import sprops as SP  # noqa: E402
from lines_serie import E01  # noqa: E402
from scenes5 import bob, pk, popin, slide  # noqa: E402

SETS = "/home/claude/assets/sets/"
SPEC = dict(
    work="/home/claude/v5/work/e01", stem="e01_eredita", lines=E01,
    voice="a3", voice_target=40.0, tempo_above=40.5,      # stories: 30-40 s
    title=("Un milione,", "tre nipoti"), accent="#FFD23F",
    src="L'eredità di nonno Ettore · Puntata 1", src_screen="L'eredità di nonno Ettore · Puntata 1",
    set=SETS + "gemini_ufficio.jpg",
    sets={"t2": SETS + "gemini_salotto.jpg", "t7": SETS + "gemini_salotto_notte.jpg",
          "cta": SETS + "gemini_salotto_notte.jpg"},
    tint=("#3a2266", "#100a28"), bpm=100,
    out_dir="/home/claude/serie/render", file="e01_eredita",
)
BASE = 1100            # bottom of the scene area: the half figures stand on it


def blink(ctx, ph):
    return ((ctx.t + ph) % 3.3) < 0.12


@functools.lru_cache(maxsize=256)
def _faded(kind, mood, h, look, bl, flip):
    """half figure whose lower 22% fades out, so the cut at the waist never shows as a hard edge"""
    im = C.critter(kind, mood, height=h, look=look, blink=bl, flip=flip).copy()
    a = np.asarray(im.getchannel("A")).astype(np.float32)
    n = int(im.height * 0.22)
    a[-n:] *= np.linspace(1, 0, n, dtype=np.float32)[:, None]
    im.putalpha(Image.fromarray(a.astype(np.uint8)))
    return im


def ch(ctx, kind, x, h=460, mood="neutral", t0=0.0, look=0.0, flip=False, alpha=1.0, ph=0.0, base=BASE):
    im = _faded(kind, mood, int(h), round(look, 2), blink(ctx, ph), flip)
    ctx.put(im, x, base - h / 2 + 8 + bob(ctx, ph, 4, 2.3), popin(ctx, t0), alpha=alpha)


def scene(key, u, ctx):
    if key == "hook":
        ctx.put(SP.frame("ettore", "smile", 250, 300), 640, 440 + bob(ctx, 0.4, 4), popin(ctx, 0.0))
        ctx.put(SP.money_tag("1.000.000 €", 70), 640, 640, popin(ctx, 0.15), rot=-4)
        if u >= pk(ctx, 1):
            for i, (kd, md) in enumerate((("giulia", "smirk"), ("marco", "smirk"), ("sara", "neutral"))):
                ch(ctx, kd, 470 + i * 190, 330, md, t0=pk(ctx, 1) + i * 0.08, ph=i)
            ctx.put(P.sign("?", P.YELLOW, 100), 845, 560, popin(ctx, pk(ctx, 1) + 0.35))
        ctx.vito(185, 1068, "shrug" if u >= pk(ctx, 1) else "talk", "smile", height=380)
    elif key == "t1":
        on = u >= pk(ctx, 1)
        ctx.put(SP.tv("ettore" if on else None, "smile", 520, 410), 350, 540 + bob(ctx, 0.2, 3), popin(ctx, 0.0))
        ch(ctx, "gufo", 790, 520, "neutral", look=-0.8, ph=0.5)
        if on:
            ctx.put(P.label("TESTAMENTO", P.WHITE, size=50), 350, 290, popin(ctx, pk(ctx, 1) + 0.2))
    elif key == "t2":
        for i, (kd, md, nm) in enumerate((("giulia", "smirk", "GIULIA"), ("marco", "smirk", "MARCO"),
                                          ("sara", "sad", "SARA"))):
            x = 220 + i * 320
            ch(ctx, kd, x, 470, md, t0=pk(ctx, i), ph=i * 0.7)
            ctx.put(P.label(nm, (P.PURPLE, P.YELLOW, P.BLUE)[i], P.WHITE, size=52), x, 545,
                    popin(ctx, pk(ctx, i) + 0.12))
    elif key == "t3":
        ctx.put(P.label("10 PROVE", P.YELLOW, size=70), 600, 230, popin(ctx, 0.0))
        if u >= pk(ctx, 1):
            ctx.put(SP.key(220), 600, 450 + bob(ctx, 0.6, 5), popin(ctx, pk(ctx, 1)), rot=-12)
        if u >= pk(ctx, 2):
            for i in range(5):
                ctx.put(SP.key(120), 420 + i * 95, 650, popin(ctx, pk(ctx, 2) + i * 0.07), rot=60)
            ctx.put(SP.safe(250), 840, 470, popin(ctx, pk(ctx, 2) + 0.4))
        ctx.vito(175, 1068, "point" if u >= pk(ctx, 1) else "talk", "smile", height=370)
    elif key == "t4":
        ch(ctx, "gufo", 860, 440, "neutral", look=-0.9, ph=0.3)
        for i in range(3):
            x = 190 + i * 220
            ctx.put(SP.envelope(200), x, 640 + bob(ctx, i * 0.8, 4), popin(ctx, pk(ctx, 1) + i * 0.1))
            ctx.put(P.label("10.000 €", P.YELLOW, size=38), x, 520, popin(ctx, pk(ctx, 1) + 0.25 + i * 0.1))
        ctx.put(P.label("PRIMA PROVA", P.WHITE, size=52), 420, 260, popin(ctx, 0.0))
    elif key == "t5":
        for i in range(3):
            ctx.put(SP.envelope(170), 330 + i * 190, 600 + bob(ctx, i * 0.8, 4), 1.0)
        ctx.put(P.label("ADESSO", P.WHITE, size=46), 360, 300, popin(ctx, 0.0))
        if u >= pk(ctx, 1):
            ctx.put(P.label("DOMANI", P.GREEN, P.WHITE, size=46), 760, 300, popin(ctx, pk(ctx, 1)))
        if u >= pk(ctx, 2):
            ctx.put(P.label("× 2", P.YELLOW, size=80), 760, 430, popin(ctx, pk(ctx, 2)), rot=-6)
        ctx.vito(160, 1068, "think" if u < pk(ctx, 1) else "talk", "smile", height=360)
    elif key == "t6":
        gone = u >= pk(ctx, 1)
        fade = 1.0 - slide(ctx, pk(ctx, 1) + 0.2, 0.0, 1.0, 0.5) if gone else 1.0
        ctx.put(SP.envelope(200), 540, 270 + bob(ctx, 0.0, 5), 1.0)
        ctx.put(SP.envelope(170), 290, 300, 1.0, alpha=fade)
        ctx.put(SP.envelope(170), 790, 300, 1.0, alpha=fade)
        ch(ctx, "giulia", 230, 440, "smirk", look=0.6, ph=0.2)
        ch(ctx, "marco", 540, 470, "smirk", look=0.0, ph=1.1)
        ch(ctx, "sara", 850, 440, "shock" if gone else "neutral", look=-0.6, ph=2.0)
    elif key == "t7":
        k = slide(ctx, pk(ctx, 1), 0.0, 0.45, 1.2) if u >= pk(ctx, 1) else 0.0
        ctx.put(SP.door(360, 620, round(k * 20) / 20), 640, 640, 1.0)
        ctx.put(SP.clock_face("3:00", 220), 250, 420 + bob(ctx, 0.0, 3), popin(ctx, 0.0))
    elif key == "cta":
        ctx.put(SP.envelope(220), 540, 300 + bob(ctx, 0.3, 5), 1.0)
        ctx.put(P.label("ASPETTI", P.GREEN, P.WHITE, size=46), 300, 520, popin(ctx, 0.05))
        ctx.put(P.label("PRENDI", P.RED, P.WHITE, size=46), 780, 520, popin(ctx, 0.15))
        ctx.vito(540, 1068, "point", "smile", height=430)
