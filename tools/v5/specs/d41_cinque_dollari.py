"""d41 — 26/12/2026 23:30. Cinque dollari di sconto, ma il negozio è a venti minuti: ci vai, o rinunci?
Tversky & Kahneman, Science 211(4481), 1981: 68% for 5 $ off a 15 $ calculator, 29% when it costs 125 $."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import props5 as P  # noqa: E402
from lines_2612 import D41  # noqa: E402
from scenes5 import bob, pk, popin, slide  # noqa: E402

SPEC = dict(
    work="/home/claude/v5/work/d41", stem="d41_cinque_dollari", lines=D41,
    caps={"hook": "5 dollari di sconto, | ma il negozio è a 20 minuti: | ^ci vai, o rinunci?",
          "t2": "In un esperimento famoso, | una calcolatrice da 15 dollari | ^costa 10 nell'altro negozio.",
          "t3": "Ci vai? | ^Quasi 7 su 10: sì.",
          "t4": "Poi lo stesso sconto, | ma la calcolatrice ne costa 125.",
          "t5": "Ci vai? | ^Meno di 3 su 10.",
          "t6": "Il motivo? | 5 su 15 sembrano tanti, | ^5 su 125, quasi niente.",
          "t7": "Ma sono sempre 5 dollari, | ^e sempre 20 minuti."},
    title=("5 dollari di sconto", "a 20 minuti: ci vai?"), accent="#FFD23F",
    src="Fonte: Tversky e Kahneman, Science (1981)",
    set="/home/claude/assets/sets/gemini_ufficio.jpg", tint=("#1e2a55", "#0b0c22"),
    out_dir="/mnt/user-data/outputs/v5", file="d41_cinque_dollari", bpm=112, sfx=[("hook", 1, 0.0, "tick", 0.16), ("t2", 2, 0.2, "cash", 0.28), ("t3", 1, 0.0, "correct", 0.30), ("t5", 1, 0.0, "wrong", 0.30), ("t7", 1, 0.0, "tick", 0.16)],
    force={"t4": "d41_cinque_dollari__t4.wav"})

CALC = P.calc(170, 236)
CLOCK = P.clock(150)


def offer(ctx):
    ctx.put(P.tag("-5 $", P.GREEN, 330, 165, P.WHITE), 280, 380 + bob(ctx, 0.0), rot=-6)
    ctx.put(P.text("ma", 70, P.WHITE, 9), 540, 380)
    ctx.put(CLOCK, 800, 400 + bob(ctx, 1.3, 4), 1.3)


def people(ctx, n_yes, t0, pct):
    for i in range(10):
        r, c = divmod(i, 5)
        x, y = 190 + c * 175, 230 + r * 230
        yes = i < n_yes
        ctx.put(P.person(P.ORANGE if yes else P.GREY, 108), x, y, popin(ctx, t0 + i * 0.03))
        if yes:
            ctx.put(P.sign("v", P.GREEN, 54), x + 42, y - 62, popin(ctx, t0 + 0.2 + i * 0.03))
    ctx.put(P.label(pct, P.YELLOW, size=70, pad=26), 540, 615, popin(ctx, t0 + 0.35))


def scene(key, u, ctx):
    if key == "hook":
        offer(ctx)
        pose = "shrug" if u >= pk(ctx, 2) else "think"
        ctx.vito(540, 1068, pose, "smile", height=420)
        if u >= pk(ctx, 2):
            ctx.put(P.sign("?", P.YELLOW, 120), 540, 560, popin(ctx, pk(ctx, 2)))
    elif key == "t1":
        k = popin(ctx, 0.05)
        ctx.put(P.sign("?", P.YELLOW, 260), 650, 380, k, rot=8 * bob(ctx, 0.0, 1.0, 0.9))
        ctx.vito(220, 1068, "point" if u >= pk(ctx, 1) else "talk", "sly", height=430)
    elif key == "t2":
        ctx.put(P.label("ESPERIMENTO", P.YELLOW, size=50), 540, 70, popin(ctx, 0.05))
        if u >= pk(ctx, 1):
            k = popin(ctx, pk(ctx, 1))
            ctx.put(CALC, 230, 380, k)
            ctx.put(P.tag("$15", P.YELLOW, 220, 112), 230, 600, popin(ctx, pk(ctx, 1) + 0.2), rot=-6)
        if u >= pk(ctx, 2):
            k = popin(ctx, pk(ctx, 2))
            ctx.put(P.arrow(190, P.WHITE, 0, 40), 540, 380, k)
            ctx.put(P.label("20 MIN", P.WHITE, size=40), 540, 300, k)
            ctx.put(CALC, 850, 380, k)
            ctx.put(P.tag("$10", P.GREEN, 220, 112, P.WHITE), 850, 600, popin(ctx, pk(ctx, 2) + 0.2), rot=6)
        ctx.vito(540, 1072, "talk", "smile", height=360)
    elif key == "t3":
        if u < pk(ctx, 1):
            ctx.put(P.sign("?", P.YELLOW, 150), 540, 420, popin(ctx, 0.05))
        else:
            people(ctx, 7, pk(ctx, 1), "68%")
        ctx.vito(540, 1072, "point" if u >= pk(ctx, 1) else "think", "smile", height=360)
    elif key == "t4":
        ctx.put(CALC, 230, 380, popin(ctx, 0.05))
        ctx.put(P.tag("$125", P.YELLOW, 240, 112), 230, 600, popin(ctx, max(0.05, pk(ctx, 1))), rot=-6)
        if u >= pk(ctx, 1):
            k = popin(ctx, pk(ctx, 1) + 0.3)
            ctx.put(P.arrow(190, P.WHITE, 0, 40), 540, 380, k)
            ctx.put(P.label("20 MIN", P.WHITE, size=40), 540, 300, k)
            ctx.put(CALC, 850, 380, k)
            ctx.put(P.tag("$120", P.GREEN, 240, 112, P.WHITE), 850, 600, popin(ctx, pk(ctx, 1) + 0.5), rot=6)
        ctx.vito(540, 1072, "talk", "smile", height=360)
    elif key == "t5":
        if u < pk(ctx, 1):
            ctx.put(P.sign("?", P.YELLOW, 150), 540, 420, popin(ctx, 0.05))
        else:
            people(ctx, 3, pk(ctx, 1), "29%")
        shock = u >= pk(ctx, 1)
        ctx.vito(540, 1072, "shock" if shock else "think", "shock" if shock else "smile", height=360)
    elif key == "t6":
        ctx.put(P.text("5 su 15", 72, P.WHITE, 9), 540, 120, popin(ctx, 0.05))
        if u < pk(ctx, 2):
            ctx.put(P.brain(260), 540, 470, popin(ctx, 0.1) * (1.0 if u < pk(ctx, 1) else 0.0))
        if u >= pk(ctx, 1):
            ctx.put(P.hbar(5, 15, 760, 96), 540, 240, popin(ctx, pk(ctx, 1)))
            ctx.put(P.label("TANTI", P.GREEN, P.WHITE, size=46), 540, 340, popin(ctx, pk(ctx, 1) + 0.35))
        if u >= pk(ctx, 2):
            k = popin(ctx, pk(ctx, 2))
            ctx.put(P.text("5 su 125", 72, P.WHITE, 9), 540, 470, k)
            ctx.put(P.hbar(5, 125, 760, 96, P.ORANGE), 540, 590, k)
            ctx.put(P.label("QUASI NIENTE", P.ORANGE, P.WHITE, size=46), 540, 690, popin(ctx, pk(ctx, 2) + 0.35))
        ctx.vito(900, 1072, "talk", "smile", flip=True, height=330)
    elif key == "t7":
        ctx.put(P.tag("-5 $", P.GREEN, 240, 120, P.WHITE), 300, 270, popin(ctx, 0.05), rot=-5)
        ctx.put(P.sign("=", P.YELLOW, 90), 540, 270, popin(ctx, 0.2))
        ctx.put(P.tag("-5 $", P.GREEN, 240, 120, P.WHITE), 790, 270, popin(ctx, 0.3), rot=5)
        if u >= pk(ctx, 1):
            k = popin(ctx, pk(ctx, 1))
            ctx.put(CLOCK, 300, 560, k * 0.85)
            ctx.put(P.sign("=", P.YELLOW, 90), 540, 540, popin(ctx, pk(ctx, 1) + 0.15))
            ctx.put(CLOCK, 790, 560, popin(ctx, pk(ctx, 1) + 0.25) * 0.85)
        ctx.vito(540, 1072, "point" if u >= pk(ctx, 1) else "talk", "smile", height=330)
    elif key == "cta":
        offer(ctx)
        pose = "think" if u >= pk(ctx, 1) else "talk"
        ctx.vito(540, 1068, pose, "smile", height=420)
