"""Il veleno del re, puntata 1 (serie medievale, dal 27/12/2026). Pictures by Gemini (Drive: Gemini_immagini/
veleno_del_re, her folder 1qzisogrKyb2kzOJd-mJY0qGUmnYTnLY0), upscaled 3x in /home/claude/assets/veleno/hi; Vito's
four poses keyed off the green in /home/claude/assets/veleno/vito (key5.py).
Shots follow the voice: the camera glides to whoever is named (story_shots in render5). medico_coppa, moneta and
campanile had not arrived on 24/12 00:30: the doctor is a card cut from Gemini's character sheet over her cup
(compose_veleno.py), the coin is a glint in the king's paws, the bell tower is a close-up of the castle's tallest tower.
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
PICS = {C: hi(C), R: hi(R), P: hi(P), F: hi(F), K: hi(K), M: hi("medico_coppa", "medico_coppa_sub")}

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
    "t5": [(0, M, (0.55, 0.40, 1.02), (0.68, 0.30, 1.28)),
           (1, None, (0.755, 0.20, 2.00), (0.755, 0.195, 2.25), {"desat": 0.6})],
    "t6": [(0, K, (0.38, 0.33, 1.80), (0.38, 0.33, 1.95)),
           (1, None, (0.38, 0.31, 2.35), (0.38, 0.31, 2.55))],
    "t7": [(0, F, (0.80, 0.44, 1.70), (0.81, 0.43, 2.05)),
           (1, R, (0.50, 0.53, 1.60), (0.50, 0.52, 2.10), {"glint": (0.50, 0.473, 230)}),
           (2, None, (0.50, 0.51, 2.60), (0.50, 0.505, 2.90), {"glint": (0.50, 0.473, 380)})],
    "t8": [(0, C, (0.42, 0.34, 1.15), (0.34, 0.25, 2.05)),
           (1, None, (0.335, 0.22, 2.45), (0.335, 0.21, 2.70))],
    "cta": [(0, None, (0.50, 0.42, 1.06), (0.50, 0.42, 1.12))],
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
    story=True, theme="medievale", bpm=72, xfade=0.30, flicker=0.035, scene_pop=False,
    title=("Chi ha avvelenato", "il re?"), accent="#ECB94C",
    src="Il veleno del re · Puntata 1", src_screen="Il veleno del re · Puntata 1",
    set=PICS[C], pics=PICS, shots=SHOTS,
    sfx=[("hook", 0, 0.0, "thunder", 0.55), ("t1", 0, 0.0, "swell_dark", 0.30), ("t2", 0, 0.0, "page", 0.45),
         ("t3", 0, 0.0, "heart", 0.30), ("t5", 0, 0.05, "owl", 0.14), ("t5", 1, 0.0, "gasp", 0.45),
         ("t6", 1, 0.0, "timpani", 0.40), ("t7", 0, 0.0, "creak", 0.25), ("t7", 1, 0.12, "glint", 0.30),
         ("t7", 2, 0.0, "boom", 0.45)] + BELL + [("cta", 0, 0.3, "thunder_roll", 0.35)],
    out_dir="/home/claude/serie/render", file="e01_veleno",
)

_SCHED = []


def schedule():
    """[(time, pose)] over the whole film: each pose starts just before its sentence"""
    if not _SCHED:
        tim = json.load(open(os.path.join(SPEC["work"], "timing.json")))
        for b in tim["beats"]:
            for i, p in enumerate(b["pieces"]):
                _SCHED.append((p["t0"] - 0.08, POSES[b["key"]][min(i, len(POSES[b["key"]]) - 1)]))
    return _SCHED


NARRATOR = "badge"          # "badge": Vito's bust in a medallion, left above the captions; "figure": standing


def scene(key, u, ctx):
    if NARRATOR == "badge":
        return scene_badge(key, u, ctx)
    return scene_figure(key, u, ctx)


def scene_badge(key, u, ctx):
    """the medallion sits on the left just above the captions (x 35-265, y 830-1060 on the frame: over bodies, not
    faces; top right it covered Bianca's face); on a new pose the bust cross-fades and the medallion bounces a little"""
    from badge5 import badge
    sch = schedule()
    j = max([i for i, (t0, _) in enumerate(sch) if t0 <= ctx.t] or [0])
    pose, since = sch[j][1], ctx.t - sch[j][0]
    prev = sch[j - 1][1] if j > 0 and sch[j - 1][1] != pose else None
    k = min(1.0, max(0.0, since / 0.16))
    cx, cy, d = 150, 945, 230
    cy += 2.5 * math.sin(2 * math.pi * ctx.t / 3.1)
    s = 1.0 + 0.06 * math.sin(math.pi * min(1.0, since / 0.30)) if prev and since < 0.30 else 1.0
    def put(p_, al):
        im = badge(VITO + f"vito_{p_}.png", d)
        if s != 1.0:
            im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        ctx.over.append((im, int(cx - im.width / 2), int(cy - im.height / 2), al, None, 0))
    if prev and k < 1:
        put(prev, 1.0)
        put(pose, k)
    else:
        put(pose, 1.0)


def scene_figure(key, u, ctx):
    """Vito on the left above the captions, feet at (172, 1064) on the frame, 360 px tall; a quick cross-fade and a
    small lift when the pose changes, a slow breathing bob"""
    sch = schedule()
    j = max([i for i, (t0, _) in enumerate(sch) if t0 <= ctx.t] or [0])
    pose, since = sch[j][1], ctx.t - sch[j][0]
    prev = sch[j - 1][1] if j > 0 and sch[j - 1][1] != pose else None
    k = min(1.0, max(0.0, since / 0.16))
    x, y, h = 172, 1064, 360
    y += 3.0 * math.sin(2 * math.pi * ctx.t / 2.6)
    lift = 1.0 + 0.035 * math.sin(math.pi * k) if prev else 1.0
    if prev and k < 1:
        ctx.cutout(VITO + f"vito_{prev}.png", x, y, h, alpha=1 - k * k)
        ctx.cutout(VITO + f"vito_{pose}.png", x, y, h * lift, alpha=k, shadow=False)
    else:
        ctx.cutout(VITO + f"vito_{pose}.png", x, y, h * lift)
