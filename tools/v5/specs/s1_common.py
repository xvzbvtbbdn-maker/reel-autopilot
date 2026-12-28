"""Shared helpers for «Lo sconosciuto nelle foto» puntate 3+ (27/12/2026): pictures, framing, marks, closing block."""
import os

LO = os.environ.get("S1_DIR", "/home/claude/assets/sconosciuto/")      # S1_DIR: dry run on placeholder pictures
HI = LO + "hi/"
RED, LIGHT = (232, 46, 40), (255, 238, 186)
ON = -1.0                                             # already on screen


def pic(name):
    """the baked version (<name>_x, with our handwriting) first, then the upscaled picture, then Gemini's original"""
    for p in (HI + name + "_x.jpg", HI + name + ".jpg", LO + name + ".jpg"):
        if os.path.exists(p):
            return p
    if os.environ.get("S1_NOPICS"):                   # voice built before the pictures arrive (28/12/2026)
        return LO + name + ".jpg"
    raise FileNotFoundError(name)


def at(x, y, Z, fy=620):
    """framing that puts the picture point (x, y) at height fy on the 1920 px frame"""
    return (x, y + (960 - fy) / (1920 * Z), Z)


def ring(p, r, col=RED, t_on=0.15):
    return ("ring", p[0], p[1], r, col, t_on)


def line(a, b, col=RED, t_on=0.10, dur=0.45):
    return ("line", a[0], a[1], b[0], b[1], col, t_on, dur)


def under(a, b, col=RED, t_on=0.10, dur=0.40):
    return ("under", a[0], a[1], b[0], b[1], col, t_on, dur)


def outro_shots(name, f, n_next):
    """closing block over the last picture: dimmed, «CONTINUA / PUNTATA N» then the button (outro_card.py)"""
    top = f"/home/claude/assets/sconosciuto/outro/top_{n_next}.png"
    btn = "/home/claude/assets/sconosciuto/outro/button.png"
    x, y, Z = f
    return [(0, name, (x, y, Z), (x, y, Z * 1.06),
             {"desat0": 0.45, "desat": 0.55, "dim": 0.50, "cards": [(top, 540, 730, 0.05, False)]}),
            (1, None, (x, y, Z * 1.06), (x, y, Z * 1.11),
             {"desat0": 0.55, "desat": 0.55, "dim0": 0.50, "dim": 0.50,
              "cards": [(top, 540, 730, ON, False), (btn, 540, 935, 0.06, True)]})]


def outro_fine(f):
    """the end of a series: the last picture stays, a little darker, «FINE», then the follow button"""
    top = "/home/claude/assets/sconosciuto/outro/top_fine.png"
    btn = "/home/claude/assets/sconosciuto/outro/button.png"
    x, y, Z = f
    return [(0, None, (x, y, Z), (x, y, Z * 1.03), {"dim": 0.42, "cards": [(top, 540, 730, 0.10, False)]}),
            (1, None, (x, y, Z * 1.03), (x, y, Z * 1.05), {"dim0": 0.42, "dim": 0.42, "cards": [(top, 540, 730, ON, False), (btn, 540, 935, 0.06, True)]}),
            (2, None, (x, y, Z * 1.05), (x, y, Z * 1.07), {"dim0": 0.42, "dim": 0.42, "cards": [(top, 540, 730, ON, False), (btn, 540, 935, ON, True)]})]


BASE = dict(voice="a3", voice_target=36.0, tempo_above=45.0, tempo_tol=0.10, story=True, theme="moderno", xfade=0.20,
            glide=0.42, scene_pop=False, pause_comma=0.17, pause_stop=0.21, title=("", ""), accent="#ff4a3d",
            last_hold=1.4, music_gain=0.22, duck=0.50, trans_sfx="whoosh_soft", trans_gain=0.20, punch_sfx=None,
            out_dir="/home/claude/serie/render")
