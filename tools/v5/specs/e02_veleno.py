"""Il veleno del re, puntata 2 (serie medievale, dal 27/12/2026). Pictures by Gemini (Drive:
Progetti_Condivisi/Gemini_immagini/veleno_del_re), downloaded to /home/claude/assets/veleno; until they arrive,
placeholders are used for layout tests only (never sent)."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines_serie import E02  # noqa: E402
from scenes5 import pk  # noqa: E402

IMG = "/home/claude/assets/veleno/"
PH = "/home/claude/assets/sets/"
PLACEHOLDER = {}


def img(name):
    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        if os.path.exists(IMG + name + ext):
            return IMG + name + ext
    return PH + PLACEHOLDER.get(name, "gemini_salotto_notte") + ".jpg"


PICS = {"hook": "porta_campanile", "t1": "impronte", "t2": "moneta", "t3": "lorenzo_forziere", "t4": "lorenzo_forziere",
        "t5": "bianca_spia", "t6": "bianca_sorriso", "t7": "lettera", "cta": "castello_notte"}

SPEC = dict(
    work="/home/claude/v5/work/v02", stem="e02_veleno", lines=E02,
    voice="a3", voice_target=40.0, tempo_above=40.5,      # stories: 30-40 s
    story=True, theme="medievale", bpm=72, xfade=0.30, flicker=0.035,
    title=("Chiuso", "da dentro"), accent="#ECB94C",
    src="Il veleno del re · Puntata 2", src_screen="Il veleno del re · Puntata 2",
    set=img("castello_notte"), sets={k: img(v) for k, v in PICS.items()},
    cam={"hook": "push", "t1": "down", "t2": "push", "t3": "in", "t4": "out", "t5": "right", "t6": "push", "t7": "in",
         "cta": "out"},
    sfx=[("hook", 0, 0.0, "bell", 0.22), ("hook", 2, 0.0, "lock", 0.45), ("t1", 0, 0.0, "step", 0.40),
         ("t1", 1, 0.0, "rain", 0.20), ("t2", 1, 0.0, "boom", 0.40), ("t3", 0, 0.0, "creak", 0.35),
         ("t4", 0, 0.0, "coins", 0.45), ("t5", 1, 0.0, "heart", 0.32), ("t6", 1, 0.0, "timpani", 0.40),
         ("t7", 0, 0.0, "step", 0.35), ("t7", 2, 0.0, "swell_dark", 0.35), ("cta", 0, 0.2, "thunder_roll", 0.35)],
    out_dir="/home/claude/serie/render", file="e02_veleno",
)


def scene(key, u, ctx):
    """Vito the storyteller, small, above the captions on the left; he points at the twists"""
    pose = "talk"
    if key in ("t2", "t6", "t7") and u >= pk(ctx, 1):
        pose = "point"
    if key == "cta":
        pose = "shrug"
    ctx.vito(112, 958, pose, "smile", height=300)
