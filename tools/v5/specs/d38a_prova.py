"""d38 — 25/12/2026 18:30. Un regalo, o lo stesso regalo con un omaggio: quale vale di più?
Weaver, Garcia & Schwarz, Journal of Consumer Research 39(3), 2012 (Presenter's paradox), Study 1."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import props5 as P  # noqa: E402
from lines_2512 import D38  # noqa: E402
from scenes5 import bars, bob, group, pk, popin, slide  # noqa: E402

SPEC = dict(
    work="/home/claude/v5/work/d38a", stem="d38a_prova", lines={k: D38[k] for k in ("hook", "t1")},
    voice="a", voice_chain="a", ref_hz=115.7,   # pitch of the sample Emmanuele chose
    rate_target=6.03,   # ElevenLabs pace on these same two lines (syllables per talk second)
    caps={"t4": "Da solo: $242. | Con la canzone? | ^$177.",
          "t6": "E chi prepara il pacchetto? | 11 su 12 | ^ci avevano messo l'omaggio."},
    title=("Un regalo da solo", "o con un omaggio?"), accent="#FFD23F",
    src="Fonte: Weaver, Garcia e Schwarz, Journal of Consumer Research (2012)",
    src_screen="Fonte: Journal of Consumer Research (2012)",   # one line on screen; authors in the description
    set="/home/claude/assets/sets/gemini_negozio.jpg", tint=("#3a2266", "#100a28"),
    out_dir="/home/claude/prova_metodo/reel/render", file="d38a_prova", bpm=112, sfx=[("t4", 0, 0.81, "cash", 0.26), ("t4", 2, 0.0, "wrong", 0.30), ("t6", 1, 0.05, "click", 0.40), ("t2", 2, 0.25, "paper", 0.30)])

GIFT = P.gift(270, 220, P.RED, P.YELLOW)
SMALL = P.gift(130, 108, P.GREEN, P.YELLOW)
PLAYER = P.player(190, 304)
NOTE = P.note(P.PURPLE, 124)


def two_gifts(ctx, s=1.0, dim=0.0):
    """left: the gift alone; right: the same gift + a small extra gift."""
    ctx.put(GIFT, 235, 395 + bob(ctx, 0.0), s)
    ctx.put(P.label("REGALO", P.WHITE, size=48), 235, 612, s)
    ctx.put(GIFT, 745, 395 + bob(ctx, 1.4), s)
    ctx.put(P.sign("+", P.YELLOW, 76), 905, 380, s)
    ctx.put(SMALL, 985, 440 + bob(ctx, 2.2, 8), s)
    ctx.put(P.label("REGALO + OMAGGIO", P.YELLOW, size=48), 800, 612, s)


def scene(key, u, ctx):
    if key == "hook":
        two_gifts(ctx)
        pose = "shrug" if u >= pk(ctx, 2) else "think"
        ctx.vito(540, 1068, pose, "smile", height=420)
        if u >= pk(ctx, 2):
            ctx.put(P.sign("?", P.YELLOW, 120), 540, 300, popin(ctx, pk(ctx, 2)))
    elif key == "t1":
        # what we expect: more things, more value
        base = 760
        bars(ctx, 690, base, [0.42, 0.42], [P.BLUE, P.GREEN], w=120, hmax=430, gap=110)
        if u >= pk(ctx, 1):
            bars(ctx, 690, base, [0.42, 0.86], [P.BLUE, P.GREEN], w=120, hmax=430, gap=110,
                 grow_t0=pk(ctx, 1), frm=[0.42, 0.42])
            ctx.put(P.sign("?", P.YELLOW, 110), 805, 230, popin(ctx, pk(ctx, 1) + 0.35))
        ctx.put(GIFT, 575, 850, 0.45)
        ctx.put(GIFT, 770, 850, 0.45)
        ctx.put(SMALL, 870, 866, 0.55)
        ctx.put(P.sign("+", P.YELLOW, 70), 825, 830, 0.55)
        pose = "point" if u >= pk(ctx, 1) else "talk"
        ctx.vito(215, 1068, pose, "smile", height=440)
    elif key == "t2":
        ctx.put(P.label("STUDIO", P.YELLOW, size=50), 540, 70, popin(ctx, 0.05))
        group(ctx, 265, 610, P.BLUE, t0=0.10, size=118, gap=130)
        group(ctx, 815, 610, P.PINK, t0=0.25, size=118, gap=130)
        if u >= pk(ctx, 1):
            ctx.put(PLAYER, 265, 330 + bob(ctx, 0.3), popin(ctx, pk(ctx, 1)))
        if u >= pk(ctx, 2):
            k = popin(ctx, pk(ctx, 2))
            ctx.put(PLAYER, 780, 330 + bob(ctx, 1.1), k)
            ctx.put(NOTE, 905, 270 + bob(ctx, 2.0, 8), k)
            ctx.put(P.label("GRATIS", P.GREEN, P.WHITE), 905, 160, popin(ctx, pk(ctx, 2) + 0.3))
        ctx.vito(540, 1072, "talk", "smile", height=380)
    elif key == "t3":
        ctx.put(PLAYER, 230, 320, 0.8)
        ctx.put(PLAYER, 820, 320, 0.8)
        ctx.put(NOTE, 925, 270, 0.75)
        if u >= pk(ctx, 1):
            ctx.put(P.tag("$ ?", P.YELLOW, 300, 150), 540, 560 + bob(ctx, 0.5), popin(ctx, pk(ctx, 1)), rot=-8)
        mood = "smile"
        ctx.vito(540, 1068, "think", mood, height=420)
    elif key == "t4":
        ctx.put(PLAYER, 250, 300, 0.85)
        ctx.put(PLAYER, 790, 300, 0.85)
        ctx.put(NOTE, 905, 245, 0.8)
        ctx.put(P.tag("$242", P.GREEN, 270, 140, P.WHITE), 250, 560, popin(ctx, max(0.02, pk(ctx, 0) + 0.25)), rot=-6)
        if u >= pk(ctx, 2):
            k = popin(ctx, pk(ctx, 2))
            ctx.put(P.tag("$177", P.RED, 270, 140, P.WHITE), 790, 560, k, rot=6)
            ctx.put(P.arrow(150, P.RED, -90, 40), 975, 560, k)
        shock = u >= pk(ctx, 2)
        ctx.vito(540, 1068, "shock" if shock else "talk", "shock" if shock else "smile", height=420)
    elif key == "t5":
        ctx.put(P.brain(330), 540, 200 + bob(ctx, 0.0, 5), popin(ctx, 0.05))
        if u >= pk(ctx, 1):
            k = popin(ctx, pk(ctx, 1))
            ctx.put(P.sign("+", P.YELLOW, 130), 290, 500, k)
            ctx.put(P.sign("x", P.RED, 96), 370, 430, popin(ctx, pk(ctx, 1) + 0.45))
            ctx.put(P.label("NON SOMMA", P.WHITE), 290, 650, k)
        if u >= pk(ctx, 2):
            k = popin(ctx, pk(ctx, 2))
            bars(ctx, 790, 600, [0.9, 0.3], [P.GREEN, P.ORANGE], w=90, hmax=260, gap=44)
            ctx.put(P.bar(0.06, P.WHITE, 290, 260), 790, 600 - 0.6 * 260, k)
            ctx.put(P.label("FA LA MEDIA", P.YELLOW), 790, 650, k)
        pose = "point" if u >= pk(ctx, 2) else "talk"
        ctx.vito(540, 1072, pose, "smile", height=370)
    elif key == "t6":
        if u < pk(ctx, 1):
            ctx.put(GIFT, 540, 330 + bob(ctx, 0.0), popin(ctx, 0.05))
            ctx.put(P.sign("?", P.YELLOW, 120), 700, 190, popin(ctx, 0.25))
        else:
            for i in range(12):
                r, c = divmod(i, 6)
                x, y = 120 + c * 168, 300 + r * 230
                on = i != 9
                k = popin(ctx, pk(ctx, 1) + i * 0.035)
                ctx.put(P.person(P.ORANGE if on else P.GREY, 112), x, y, k)
                if on:
                    ctx.put(SMALL, x + 44, y + 54, 0.42 * popin(ctx, pk(ctx, 1) + 0.25 + i * 0.035))
        pose = "shrug" if u >= pk(ctx, 2) else "talk"
        ctx.vito(540, 1072, pose, "sly" if u >= pk(ctx, 2) else "smile", height=370)
    elif key == "cta":
        two_gifts(ctx)
        pose = "think" if u >= pk(ctx, 1) else "talk"
        ctx.vito(540, 1068, pose, "smile", height=420)
