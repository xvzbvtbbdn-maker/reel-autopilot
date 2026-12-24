"""Il veleno del re, puntata 2 (serie medievale, dal 27/12/2026). Pictures by Gemini (Drive: Gemini_immagini/
veleno_del_re, her folder 1qzisogrKyb2kzOJd-mJY0qGUmnYTnLY0), arrived 24/12 15:45; paper margins trimmed (trim5.py),
upscaled 3x in /home/claude/assets/veleno/hi. Same layout as puntata 1: shots that follow the voice, Vito's medallion.
Previous version (placeholders): /tmp/e02_veleno_v1.py."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines_serie import E02  # noqa: E402
from narrator5 import Narrator  # noqa: E402

HI = "/home/claude/assets/veleno/hi/"
NAMES = ["campanile", "porta_campanile", "impronte", "moneta", "lorenzo_forziere", "bianca_spia", "bianca_sorriso",
         "lettera", "coppa"]
PICS = {n: HI + n + ".jpg" for n in NAMES}
CA, PO, IM, MO, LO, BS, BR, LE, K = NAMES

# (piece, picture or None = same as before, framing at the start, framing at the end[, effects]); framing = (x, y, zoom)
SHOTS = {
    "hook": [(0, CA, (0.53, 0.42, 2.20), (0.50, 0.45, 1.45)),            # from the bell of puntata 1 back to the tower
             (1, PO, (0.40, 0.52, 1.10), (0.40, 0.50, 1.35)),
             (2, None, (0.477, 0.51, 2.20), (0.477, 0.505, 2.50))],      # the bolt: shut from the inside
    "t1": [(0, IM, (0.52, 0.66, 1.15), (0.56, 0.70, 1.50)),               # wet footprints on the steps
           (1, None, (0.60, 0.42, 1.50), (0.66, 0.36, 1.75))],           # up the stairs
    "t2": [(0, MO, (0.50, 0.52, 1.10), (0.49, 0.50, 1.45), {"glint": (0.52, 0.43, 220)}),
           (1, None, (0.50, 0.49, 2.30), (0.50, 0.485, 2.60))],          # the wolf
    "t3": [(0, LO, (0.52, 0.48, 1.08), (0.55, 0.42, 1.45))],
    "t4": [(0, None, (0.38, 0.62, 2.00), (0.375, 0.615, 2.30), {"glint": (0.36, 0.60, 170)}),
           (1, MO, (0.50, 0.49, 2.40), (0.50, 0.485, 2.70))],
    "t5": [(0, LO, (0.58, 0.36, 2.10), (0.58, 0.355, 2.30)),
           (1, BS, (0.50, 0.52, 1.10), (0.54, 0.40, 1.75))],
    "t6": [(0, None, (0.542, 0.37, 2.20), (0.542, 0.365, 2.40)),
           (1, BR, (0.52, 0.38, 1.30), (0.52, 0.37, 1.60))],
    "t7": [(0, LE, (0.50, 0.50, 1.04), (0.56, 0.42, 1.28)),
           (1, K, (0.42, 0.44, 1.20), (0.38, 0.36, 1.55)),
           (2, LE, (0.39, 0.46, 1.60), (0.385, 0.44, 2.20))],
    "cta": [(0, None, (0.384, 0.425, 2.60), (0.384, 0.42, 2.80))],       # the broken seal
}

POSES = {"hook": ["racconta", "racconta", "sorpreso"], "t1": ["racconta", "indica"], "t2": ["indica", "racconta"],
         "t3": ["racconta"], "t4": ["racconta", "sorpreso"], "t5": ["racconta", "indica"], "t6": ["pensa", "sorpreso"],
         "t7": ["racconta", "pensa", "sorpreso"], "cta": ["pensa"]}

SPEC = dict(
    work="/home/claude/v5/work/v02", stem="e02_veleno", lines=E02,
    voice="a3", voice_target=40.0, tempo_above=40.5,      # stories: 30-40 s
    story=True, theme="medievale", bpm=82, xfade=0.22, glide=0.42, flicker=0.035, scene_pop=False,
    pause_comma=0.17, pause_stop=0.21,     # 24/12 20:39 «ritmo leggermente più incalzante» (were 0.24/0.28, bpm 72)
    title=("Chiuso", "da dentro"), accent="#ECB94C",
    src="Il veleno del re · Puntata 2", src_screen="Il veleno del re · Puntata 2",
    set=PICS[CA], pics=PICS, shots=SHOTS,
    sfx=[("hook", 0, 0.0, "bell", 0.22), ("hook", 2, 0.0, "lock", 0.45), ("t1", 0, 0.0, "step", 0.40),
         ("t1", 1, 0.0, "rain", 0.20), ("t2", 0, 0.15, "glint", 0.28), ("t2", 1, 0.0, "boom", 0.40),
         ("t3", 0, 0.0, "creak", 0.35), ("t4", 0, 0.0, "coins", 0.45), ("t5", 1, 0.0, "heart", 0.32),
         ("t6", 1, 0.0, "timpani", 0.40), ("t7", 0, 0.0, "step", 0.35), ("t7", 2, 0.0, "swell_dark", 0.35),
         ("cta", 0, 0.2, "thunder_roll", 0.35)],
    out_dir="/home/claude/serie/render", file="e02_veleno",
)

NARR = Narrator(POSES, SPEC["work"])


SHOW_VITO = False           # 24/12 20:16 Emmanuele: «La volpe lì all'angolo è un po' inutile» → no medallion


from narrator5 import Host  # noqa: E402

HOST = Host(POSES, SPEC["work"])      # Vito opens the story and asks the closing question


def scene(key, u, ctx):
    if SHOW_VITO:                     # 24/12 20:39: the host version «non mi piace molto» either → no Vito for now
        NARR.scene(key, u, ctx)
