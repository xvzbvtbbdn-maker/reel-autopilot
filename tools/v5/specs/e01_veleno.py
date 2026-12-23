"""Il veleno del re, puntata 1 (serie medievale, dal 27/12/2026). Pictures by Gemini (Drive:
Progetti_Condivisi/Gemini_immagini/veleno_del_re), downloaded to /home/claude/assets/veleno; until they arrive,
placeholders are used for layout tests only (never sent)."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines_serie import E01  # noqa: E402
from scenes5 import pk  # noqa: E402

IMG = "/home/claude/assets/veleno/"
PH = "/home/claude/assets/sets/"
PLACEHOLDER = {"castello_notte": "gemini_salotto_notte", "re_morto": "gemini_salotto_notte", "pergamena": "gemini_ufficio",
               "tre_figli": "gemini_negozio", "coppa": "gemini_salotto", "medico_coppa": "gemini_ufficio",
               "moneta": "gemini_negozio", "campanile": "gemini_salotto_notte"}


def img(name):
    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        if os.path.exists(IMG + name + ext):
            return IMG + name + ext
    return PH + PLACEHOLDER.get(name, "gemini_salotto_notte") + ".jpg"


PICS = {"hook": "castello_notte", "t1": "re_morto", "t2": "pergamena", "t3": "tre_figli", "t4": "coppa",
        "t5": "medico_coppa", "t6": "coppa", "t7": "moneta", "t8": "campanile", "cta": "castello_notte"}
BELL = [("t8", 1, 0.05 + 0.62 * i, "bell", 0.16) for i in range(13)]      # thirteen tolls from «Tredici volte»

SPEC = dict(
    work="/home/claude/v5/work/v01", stem="e01_veleno", lines=E01,
    voice="a3", voice_target=40.0, tempo_above=40.5,      # stories: 30-40 s
    story=True, theme="medievale", bpm=72, xfade=0.30, flicker=0.035,
    title=("Chi ha avvelenato", "il re?"), accent="#ECB94C",
    src="Il veleno del re · Puntata 1", src_screen="Il veleno del re · Puntata 1",
    set=img("castello_notte"), sets={k: img(v) for k, v in PICS.items()},
    cam={"hook": "push", "t1": "in", "t2": "down", "t3": "left", "t4": "in", "t5": "push", "t6": "out", "t7": "push",
         "t8": "up", "cta": "out"},
    sfx=[("hook", 0, 0.0, "thunder", 0.55), ("t1", 0, 0.0, "swell_dark", 0.30), ("t2", 0, 0.0, "page", 0.45),
         ("t3", 0, 0.0, "heart", 0.30), ("t5", 1, 0.0, "gasp", 0.45), ("t6", 1, 0.0, "timpani", 0.40),
         ("t7", 0, 0.0, "creak", 0.25), ("t7", 2, 0.0, "boom", 0.45)] + BELL + [("cta", 0, 0.3, "thunder_roll", 0.35)],
    out_dir="/home/claude/serie/render", file="e01_veleno",
)


def scene(key, u, ctx):
    """Vito the storyteller, small, above the captions on the left; he points at the twists"""
    pose = "talk"
    if key in ("t6", "t7") and u >= pk(ctx, 1):
        pose = "point"
    if key == "cta":
        pose = "shrug"
    ctx.vito(112, 958, pose, "smile", height=300)
