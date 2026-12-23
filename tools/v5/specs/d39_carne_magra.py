"""d39 — 25/12/2026 23:30. 75% magra o 25% grassa: quale compri?
Levin & Gaeth, Journal of Consumer Research 15(3), 1988 (attribute framing, ground beef)."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import props5 as P  # noqa: E402
from lines_2512 import D39  # noqa: E402
from scenes5 import bars, bob, group, pk, popin, slide  # noqa: E402

SPEC = dict(
    work="/home/claude/v5/work/d39", stem="d39_carne_magra", lines=D39,
    caps={"hook": "75% magra, | o 25% grassa: | ^quale compri?",
          "t3": "Risultato? | Con «magra»: | ^più gustosa e meno unta.",
          "t4": "Con «grassa»: | ^voti più bassi.",
          "t6": "Il motivo? | «Magra» ci fa pensare a cose buone, | ^«grassa» a cose da evitare."},
    title=("75% magra", "o 25% grassa?"), accent="#FFD23F",
    src="Fonte: Levin e Gaeth, Journal of Consumer Research (1988)",
    src_screen="Fonte: Journal of Consumer Research (1988)",   # one line on screen; authors in the description
    set="/home/claude/assets/sets/gemini_salotto.jpg", tint=("#1d2a5c", "#0b0d24"),
    out_dir="/mnt/user-data/outputs/v5", file="d39_carne_magra", bpm=112, sfx=[("t1", 1, 0.0, "swipe", 0.30), ("t3", 2, 0.0, "correct", 0.30), ("t4", 1, 0.0, "wrong", 0.30), ("t5", 2, 0.0, "ding", 0.30)])

LEAN = P.tray("75% MAGRA", P.GREEN, 380, 240)
FAT = P.tray("25% GRASSA", P.ORANGE, 380, 240)


def two_trays(ctx):
    ctx.put(LEAN, 255, 420 + bob(ctx, 0.0))
    ctx.put(FAT, 825, 420 + bob(ctx, 1.4))
    ctx.put(P.text("o", 84, P.WHITE, 9), 540, 410)


def scene(key, u, ctx):
    if key == "hook":
        two_trays(ctx)
        pose = "shrug" if u >= pk(ctx, 2) else "think"
        ctx.vito(540, 1068, pose, "smile", height=420)
        if u >= pk(ctx, 2):
            ctx.put(P.sign("?", P.YELLOW, 120), 540, 250, popin(ctx, pk(ctx, 2)))
    elif key == "t1":
        # the two trays meet: same meat, said in two ways
        t0 = pk(ctx, 1)
        x1 = slide(ctx, t0, 255, 650); y1 = slide(ctx, t0, 420, 280)
        x2 = slide(ctx, t0, 825, 650); y2 = slide(ctx, t0, 420, 600)
        ctx.put(LEAN, x1, y1)
        ctx.put(FAT, x2, y2)
        if u >= t0 + 0.3:
            ctx.put(P.sign("=", P.YELLOW, 90), 650, 440, popin(ctx, t0 + 0.3))
        if u >= pk(ctx, 2):
            ctx.put(P.label("STESSA CARNE", P.YELLOW, size=48), 650, 790, popin(ctx, pk(ctx, 2)))
        ctx.vito(200, 1068, "point", "sly" if u >= pk(ctx, 1) else "smile", height=420)
    elif key == "t2":
        ctx.put(P.label("ESPERIMENTO", P.YELLOW, size=50), 540, 70, popin(ctx, 0.05))
        group(ctx, 270, 620, P.BLUE, t0=0.10, size=118, gap=130)
        group(ctx, 810, 620, P.PINK, t0=0.25, size=118, gap=130)
        if u >= pk(ctx, 1):
            ctx.put(P.bubble("75% MAGRA", P.GREEN, P.WHITE, 330, 130), 290, 340 + bob(ctx, 0.2),
                    popin(ctx, pk(ctx, 1)))
        if u >= pk(ctx, 2):
            ctx.put(P.bubble("25% GRASSA", P.ORANGE, P.WHITE, 330, 130, tail_left=False), 790, 340 + bob(ctx, 1.0),
                    popin(ctx, pk(ctx, 2)))
        ctx.vito(540, 1072, "talk", "smile", height=370)
    elif key == "t3":
        on = u >= pk(ctx, 1)
        ctx.put(LEAN, 300, 300 + bob(ctx, 0.0), popin(ctx, max(0.02, pk(ctx, 1))) if on else 0.0)
        ctx.put(FAT, 800, 300, 0.85, alpha=0.30)
        if u >= pk(ctx, 2):
            k = popin(ctx, pk(ctx, 2))
            ctx.put(P.stars(4, 5, 78), 300, 510, k)
            ctx.put(P.face_icon(True, 140), 300, 660, popin(ctx, pk(ctx, 2) + 0.2))
        pose = "point" if on else "think"
        ctx.vito(830, 1068, pose, "smile", flip=True, height=420)
    elif key == "t4":
        ctx.put(LEAN, 280, 300, 0.85, alpha=0.30)
        ctx.put(FAT, 780, 300 + bob(ctx, 0.5), popin(ctx, 0.05))
        if u >= pk(ctx, 1):
            k = popin(ctx, pk(ctx, 1))
            ctx.put(P.stars(2, 5, 78), 780, 510, k)
            ctx.put(P.face_icon(False, 140), 720, 660, popin(ctx, pk(ctx, 1) + 0.2))
            ctx.put(P.arrow(140, P.RED, -90, 40), 870, 660, popin(ctx, pk(ctx, 1) + 0.3))
        ctx.vito(240, 1068, "point", "worried" if u >= pk(ctx, 1) else "smile", height=420)
    elif key == "t5":
        # left pair: the label alone (big gap); right pair: after tasting (smaller gap)
        ctx.put(P.label("PRIMA", P.WHITE), 300, 650, popin(ctx, 0.05))
        bars(ctx, 300, 600, [0.95, 0.35], [P.GREEN, P.ORANGE], w=90, hmax=380, gap=30)
        ctx.put(P.label("DOPO L'ASSAGGIO", P.WHITE), 790, 650, popin(ctx, 0.15))
        if u < pk(ctx, 1):
            ctx.put(P.sign("?", P.YELLOW, 110), 790, 470, popin(ctx, 0.3))
        else:
            bars(ctx, 790, 600, [0.66, 0.50], [P.GREEN, P.ORANGE], w=90, hmax=380, gap=30, grow_t0=pk(ctx, 1))
        if u >= pk(ctx, 2):
            ctx.put(P.arrow(120, P.YELLOW, -90, 40), 300, 120 + bob(ctx, 0.0, 8, 0.8), popin(ctx, pk(ctx, 2)))
        mood = "sly" if u >= pk(ctx, 2) else "smile"
        ctx.vito(545, 1072, "talk", mood, height=370)
    elif key == "t6":
        ctx.put(P.brain(320), 540, 195 + bob(ctx, 0.0, 5), popin(ctx, 0.05))
        if u >= pk(ctx, 1):
            k = popin(ctx, pk(ctx, 1))
            ctx.put(P.bubble("MAGRA", P.GREEN, P.WHITE, 260, 120), 255, 430, k)
            ctx.put(P.face_icon(True, 130), 255, 610, popin(ctx, pk(ctx, 1) + 0.25))
        if u >= pk(ctx, 2):
            k = popin(ctx, pk(ctx, 2))
            ctx.put(P.bubble("GRASSA", P.ORANGE, P.WHITE, 260, 120, tail_left=False), 825, 430, k)
            ctx.put(P.sign("x", P.RED, 120), 825, 610, popin(ctx, pk(ctx, 2) + 0.25))
        pose = "shrug" if u >= pk(ctx, 2) else "talk"
        ctx.vito(540, 1072, pose, "smile", height=370)
    elif key == "cta":
        two_trays(ctx)
        pose = "think" if u >= pk(ctx, 1) else "talk"
        ctx.vito(540, 1068, pose, "smile", height=420)
