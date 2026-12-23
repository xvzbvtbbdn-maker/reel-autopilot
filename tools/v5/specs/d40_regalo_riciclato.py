"""d40 — 26/12/2026 18:30. Un regalo che non ti piace: riciclarlo, o buttarlo?
Adams, Flynn & Norton, Psychological Science 23(10), 2012 (regifting taboo)."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import props5 as P  # noqa: E402
from lines_2612 import D40  # noqa: E402
from scenes5 import bars, bob, pk, popin, slide  # noqa: E402

SPEC = dict(
    work="/home/claude/v5/work/d40", stem="d40_regalo_riciclato", lines=D40,
    caps={}, title=("Un regalo che non ti piace:", "riciclarlo o buttarlo?"), accent="#FFD23F",
    src="Fonte: Adams, Flynn e Norton, Psychological Science (2012)",
    src_screen="Fonte: Psychological Science (2012)",   # one line on screen; authors in the description
    set="/home/claude/assets/sets/gemini_salotto.jpg", tint=("#2a2160", "#0c0a26"),
    out_dir="/mnt/user-data/outputs/v5", file="d40_regalo_riciclato", bpm=112, sfx=[("t4", 0, 0.45, "trash", 0.40), ("t3", 2, 0.0, "correct", 0.30), ("t5", 2, 0.0, "ding", 0.32), ("t6", 1, 0.0, "boing", 0.22)])

UGLY = P.gift(200, 165, (150, 130, 90), (110, 90, 60))     # the gift nobody wanted: dull colours
GIFT = P.gift(170, 140, P.RED, P.YELLOW)
BIN = P.bin_(190)


def choice(ctx):
    ctx.put(UGLY, 540, 250 + bob(ctx, 0.0))
    ctx.put(P.arrow(150, P.YELLOW, 215, 40), 360, 400)
    ctx.put(P.arrow(150, P.YELLOW, -35, 40), 720, 400)
    ctx.put(P.person(P.BLUE, 118), 215, 560 + bob(ctx, 1.0, 3))
    ctx.put(P.label("RICICLARLO", P.GREEN, P.WHITE, size=46), 215, 690)
    ctx.put(BIN, 865, 560)
    ctx.put(P.label("BUTTARLO", P.RED, P.WHITE, size=46), 865, 690)


def scene(key, u, ctx):
    if key == "hook":
        choice(ctx)
        pose = "shrug" if u >= pk(ctx, 2) else "think"
        ctx.vito(540, 1068, pose, "smile", height=400)
    elif key == "t1":
        # receivers think: regifted = thrown away
        ctx.put(P.person(P.BLUE, 120), 395, 230)
        ctx.put(P.arrow(90, P.YELLOW, 0, 34), 480, 230)
        ctx.put(UGLY, 575, 225, 0.6)
        ctx.put(P.sign("=", P.YELLOW, 96), 715, 230, popin(ctx, 0.15))
        ctx.put(BIN, 860, 225, 0.85)
        if u >= pk(ctx, 1):
            ctx.put(P.person(P.PINK, 132), 660, 560 + bob(ctx, 0.4, 3), popin(ctx, pk(ctx, 1)))
            ctx.put(P.label("CHI L'HA FATTO", P.WHITE, size=40), 660, 700, popin(ctx, pk(ctx, 1) + 0.1))
        if u >= pk(ctx, 2):
            ctx.put(P.face_icon(False, 130, P.ORANGE), 820, 440, popin(ctx, pk(ctx, 2)))
        ctx.vito(205, 1068, "point", "smile", height=420)
    elif key == "t2":
        ctx.put(P.label("STUDIO", P.YELLOW, size=50), 540, 70, popin(ctx, 0.05))
        ctx.put(P.person(P.BLUE, 140), 270, 420 + bob(ctx, 0.0, 3), popin(ctx, 0.1))
        ctx.put(P.label("CHI RICEVE", P.WHITE, size=42), 270, 580, popin(ctx, 0.15))
        hl = u >= pk(ctx, 1)
        k = popin(ctx, pk(ctx, 1)) if hl else 0.0
        ctx.put(P.person(P.PINK, 140, hl), 810, 420 + bob(ctx, 1.2, 3), popin(ctx, 0.25))
        ctx.put(P.label("CHI REGALA", P.YELLOW if hl else P.WHITE, size=42), 810, 580, popin(ctx, 0.3))
        if hl:
            ctx.put(GIFT, 900, 330, 0.55 * k)
            ctx.put(P.sign("?", P.YELLOW, 100), 810, 220, k)
        ctx.vito(540, 1072, "talk", "smile", height=380)
    elif key == "t3":
        ctx.put(P.person(P.BLUE, 118), 300, 190)
        ctx.put(P.arrow(100, P.YELLOW, 0, 34), 405, 190)
        ctx.put(UGLY, 520, 185, 0.6)
        ctx.put(P.arrow(100, P.YELLOW, 0, 34), 640, 190)
        ctx.put(P.person(P.GREEN, 118), 750, 190)
        # how offended: what you think vs what givers say
        bars(ctx, 380, 720, [0.85], [P.ORANGE], w=130, hmax=380)
        ctx.put(P.label("QUANTO CREDI", P.WHITE, size=38), 380, 770)
        if u >= pk(ctx, 1):
            ctx.put(P.label("IN REALTÀ", P.GREEN, P.WHITE, size=38), 700, 770, popin(ctx, pk(ctx, 1)))
        if u >= pk(ctx, 2):
            bars(ctx, 700, 720, [0.40], [P.GREEN], w=130, hmax=380, grow_t0=pk(ctx, 2))
        ctx.vito(900, 1072, "point", "smile", flip=True, height=360)
    elif key == "t4":
        t0 = 0.15
        gy = slide(ctx, t0, 230, 520, 0.45)
        sc = slide(ctx, t0, 0.8, 0.45, 0.45)
        ctx.put(BIN, 420, 600)
        if u < t0 + 0.42:
            ctx.put(UGLY, 420, gy, sc)
        if u >= pk(ctx, 1):
            k = popin(ctx, pk(ctx, 1))
            ctx.put(P.person(P.PINK, 132), 760, 560, k)
            ctx.put(P.face_icon(False, 150, P.RED), 790, 330, popin(ctx, pk(ctx, 1) + 0.15))
            ctx.put(P.label("OFFESO", P.RED, P.WHITE, size=46), 760, 700, popin(ctx, pk(ctx, 1) + 0.25))
        shock = u >= pk(ctx, 1)
        ctx.vito(200, 1068, "shock" if shock else "talk", "shock" if shock else "smile", height=400)
    elif key == "t5":
        ctx.put(P.person(P.PINK, 132), 230, 500 + bob(ctx, 0.0, 3), popin(ctx, 0.05))
        ctx.put(P.person(P.BLUE, 132), 850, 500 + bob(ctx, 1.0, 3), popin(ctx, 0.12))
        x = slide(ctx, pk(ctx, 1), 330, 750, 0.6)
        ctx.put(GIFT, x, 440 + bob(ctx, 0.5, 5), 0.75)
        if u >= pk(ctx, 2):
            k = popin(ctx, pk(ctx, 2))
            ctx.put(P.label("È TUO", P.GREEN, P.WHITE, size=56), 850, 300, k)
            ctx.put(P.sign("v", P.GREEN, 100), 980, 300, popin(ctx, pk(ctx, 2) + 0.2))
        pose = "point" if u >= pk(ctx, 2) else "talk"
        ctx.vito(540, 1072, pose, "smile", height=380)
    elif key == "t6":
        ctx.put(P.person(P.BLUE, 140), 300, 520 + bob(ctx, 0.0, 3), popin(ctx, 0.05))
        ctx.put(GIFT, 390, 500, 0.62)
        ctx.put(P.person(P.PINK, 132), 860, 520, popin(ctx, 0.15))
        if u >= pk(ctx, 1):
            k = popin(ctx, pk(ctx, 1), 0.4)
            if k > 0.05:
                ctx.img.alpha_composite(P.rope(420, 500, 830, 470))
        if u >= pk(ctx, 2):
            ctx.put(P.bubble("ANCORA SUO?", P.WHITE, P.INK, 330, 120), 330, 290, popin(ctx, pk(ctx, 2)))
        pose = "shrug" if u >= pk(ctx, 2) else "talk"
        ctx.vito(600, 1072, pose, "sly" if u >= pk(ctx, 2) else "smile", height=360)
    elif key == "cta":
        choice(ctx)
        pose = "think" if u >= pk(ctx, 1) else "talk"
        ctx.vito(540, 1068, pose, "smile", height=400)
