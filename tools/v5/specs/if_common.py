"""Shared helpers for «Il prigioniero del Castello d'If» (serie 2, dal 1/1/2027): pictures, framing, closing block.
Everything else (framing, marks) comes from s1_common; same captions, badge and voice as the first series."""
import os

from s1_common import LIGHT, ON, RED, at, line, ring, under  # noqa: F401
from s1_common import BASE as _BASE

LO = os.environ.get("IF_DIR", "/home/claude/assets/castello_if/")
HI = LO + "hi/"
SERIE = "Il prigioniero del Castello d'If"
OUT = "/home/claude/assets/castello_if/outro/"


def pic(name):
    """the corrected version (<name>_x) first, then the upscaled picture, then Gemini's original"""
    for p in (HI + name + "_x.jpg", HI + name + ".jpg", LO + name + ".jpg"):
        if os.path.exists(p):
            return p
    if os.environ.get("IF_NOPICS"):                   # voice built before the pictures arrive
        return LO + name + ".jpg"
    raise FileNotFoundError(name)


def g(px, py, w=756, h=1344):
    """a point measured on Gemini's 756x1344 picture, as fractions"""
    return (px / w, py / h)


def outro_shots(f, n_next, fine=False):
    """closing block over the last picture: dimmed, «CONTINUA / PUNTATA N» (or «FINE»), then the follow button"""
    top = OUT + ("top_fine.png" if fine else f"top_{n_next}.png")
    btn = OUT + "button.png"
    x, y, Z = f
    return [(0, None, (x, y, Z), (x, y, Z * 1.06),
             {"desat0": 0.0, "desat": 0.45, "dim": 0.50, "cards": [(top, 540, 730, 0.05, False)]}),
            (1, None, (x, y, Z * 1.06), (x, y, Z * 1.11),
             {"desat0": 0.45, "desat": 0.45, "dim0": 0.50, "dim": 0.50,
              "cards": [(top, 540, 730, ON, False), (btn, 540, 935, 0.06, True)]})]


# a little more air between sentences than in the 30 s stories (0.17/0.21); the final video stays just above the minute
BASE = dict(_BASE, voice_target=64.0, tempo_above=74.0, pause_comma=0.20, pause_stop=0.26)


def spec(n, lines, caps, file, **kw):
    """the part of SPEC that is the same in every episode"""
    d = dict(BASE, work=f"/home/claude/v5/work/if{n:02d}", stem=f"if{n:02d}", lines=lines, caps=caps,
             src=f"{SERIE} · {n}", src_screen=f"{SERIE} · {n}", series=(SERIE, n), file=file, sfx=[],
             gap_after=dict({"recap": 0.30, "cta": 0.6}, **kw.pop("gaps", {})))
    d.update(kw)
    return d
