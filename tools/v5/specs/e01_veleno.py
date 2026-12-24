"""Il veleno del re, puntata 1 (serie medievale, dal 27/12/2026). Pictures by Gemini (Drive: Gemini_immagini/
veleno_del_re, her folder 1qzisogrKyb2kzOJd-mJY0qGUmnYTnLY0), upscaled 3x in /home/claude/assets/veleno/hi; Vito's
four poses keyed off the green in /home/claude/assets/veleno/vito (key5.py).
Shots follow the voice: the camera glides to whoever is named (story_shots in render5). medico_coppa, moneta and
campanile arrived on 24/12 at 15:45 and replaced the stand-ins of the first cut (doctor's card, glint in the paws,
castle tower).
Previous layout (placeholders, code-drawn Vito): /tmp/e01_veleno_v1.py."""
import json
import math
import os
import sys

from PIL import Image

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines_serie import E01  # noqa: E402

HI = "/home/claude/assets/veleno/hi/"
VITO = "/home/claude/assets/veleno/vito/"


def hi(name, sub=None):
    p = HI + name + ".jpg"
    return p if os.path.exists(p) or sub is None else HI + sub + ".jpg"


C, R, P, F, K, M = "castello_notte", "re_morto", "pergamena", "tre_figli", "coppa", "medico"
MO, CA = "moneta", "campanile"
PICS = {C: hi(C), R: hi(R), P: hi(P), F: hi(F), K: hi(K), M: hi("medico_coppa", "medico_coppa_sub"), MO: hi(MO),
        CA: hi(CA)}

# (piece, picture or None = same as before, framing at the start, framing at the end[, effects]); framing = (x, y, zoom)
SHOTS = {
    "hook": [(0, C, (0.50, 0.42, 1.04), (0.40, 0.31, 1.24)),
             (1, None, (0.37, 0.28, 1.45), (0.36, 0.26, 1.62))],
    "t1": [(0, R, (0.42, 0.50, 1.10), (0.32, 0.47, 1.50))],
    "t2": [(0, P, (0.50, 0.52, 1.04), (0.50, 0.49, 1.22)),
           (1, None, (0.52, 0.49, 1.70), (0.52, 0.485, 1.95))],
    "t3": [(0, F, (0.36, 0.42, 1.30), (0.23, 0.36, 1.95)),
           (1, None, (0.53, 0.40, 1.90), (0.53, 0.39, 2.05)),
           (2, None, (0.81, 0.43, 1.90), (0.80, 0.42, 2.10))],
    "t4": [(0, K, (0.48, 0.47, 1.04), (0.42, 0.43, 1.22)),
           (1, None, (0.38, 0.33, 1.75), (0.38, 0.32, 1.95))],
    "t5": [(0, M, (0.50, 0.44, 1.04), (0.50, 0.38, 1.30)),
           (1, None, (0.45, 0.33, 2.00), (0.45, 0.32, 2.25), {"desat": 0.6})],
    "t6": [(0, K, (0.38, 0.33, 1.80), (0.38, 0.33, 1.95)),
           (1, None, (0.38, 0.31, 2.35), (0.38, 0.31, 2.55))],
    "t7": [(0, F, (0.80, 0.44, 1.70), (0.81, 0.43, 2.05)),
           (1, MO, (0.50, 0.52, 1.10), (0.49, 0.50, 1.45), {"glint": (0.52, 0.43, 230)}),
           (2, None, (0.50, 0.49, 2.30), (0.50, 0.485, 2.60), {"glint": (0.535, 0.425, 330)})],
    "t8": [(0, CA, (0.47, 0.46, 1.06), (0.52, 0.42, 1.40)),
           (1, None, (0.53, 0.40, 2.10), (0.53, 0.395, 2.40))],
    "cta": [(0, C, (0.50, 0.42, 1.06), (0.50, 0.42, 1.12))],
}

# Vito the storyteller: one pose per sentence, surprised on the twists
POSES = {"hook": ["racconta", "sorpreso"], "t1": ["racconta"], "t2": ["racconta", "indica"],
         "t3": ["indica", "indica", "indica"], "t4": ["racconta", "pensa"], "t5": ["racconta", "sorpreso"],
         "t6": ["indica", "sorpreso"], "t7": ["racconta", "indica", "sorpreso"], "t8": ["racconta", "sorpreso"],
         "cta": ["pensa"]}
BELL = [("t8", 1, 0.05 + 0.62 * i, "bell", 0.16) for i in range(13)]      # thirteen tolls from «Tredici volte»

SPEC = dict(
    work="/home/claude/v5/work/v01", stem="e01_veleno", lines=E01,
    voice="a3", voice_target=40.0, tempo_above=40.5,      # stories: 30-40 s
    story=True, theme="medievale", bpm=82, xfade=0.22, glide=0.42, flicker=0.035, scene_pop=False,
    pause_comma=0.17, pause_stop=0.21,     # 24/12 20:39 «ritmo leggermente più incalzante» (were 0.24/0.28, bpm 72)
    title=("Chi ha avvelenato", "il re?"), accent="#ECB94C",
    src="Il veleno del re · Puntata 1", src_screen="Il veleno del re · Puntata 1",
    set=PICS[C], pics=PICS, shots=SHOTS,
    sfx=[("hook", 0, 0.0, "thunder", 0.55), ("t1", 0, 0.0, "swell_dark", 0.30), ("t2", 0, 0.0, "page", 0.45),
         ("t3", 0, 0.0, "heart", 0.30), ("t5", 0, 0.05, "owl", 0.14), ("t5", 1, 0.0, "gasp", 0.45),
         ("t6", 1, 0.0, "timpani", 0.40), ("t7", 0, 0.0, "creak", 0.25), ("t7", 1, 0.12, "glint", 0.30),
         ("t7", 2, 0.0, "boom", 0.45)] + BELL + [("cta", 0, 0.3, "thunder_roll", 0.35)],
    out_dir="/home/claude/serie/render", file="e01_veleno",
)

from narrator5 import Narrator  # noqa: E402

NARR = Narrator(POSES, SPEC["work"])


SHOW_VITO = False           # 24/12 20:16 Emmanuele: «La volpe lì all'angolo è un po' inutile» → no medallion


from narrator5 import Host  # noqa: E402

HOST = Host(POSES, SPEC["work"])      # Vito opens the story and asks the closing question


def scene(key, u, ctx):
    if SHOW_VITO:                     # 24/12 20:39: the host version «non mi piace molto» either → no Vito for now
        NARR.scene(key, u, ctx)
