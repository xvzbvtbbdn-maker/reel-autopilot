"""Lo sconosciuto nelle foto · Puntata 2 «Guarda me» (27/12/2026 23:30).
Script: lines_s1.S1E02, written with the content-engine and brand-voice skills (ECC) and Gemini's critique
(/home/claude/contenuti/serie_nuova/ep02_content_engine.md). One idea: the stranger never looks at the party, he looks
at Luca; at the communion the only one looking at him is the mother. Ending from the bible: the father, «Buttale.»
Proof on screen: red rings and dashed gaze lines (render5 marks) from his face to Luca in every photo; a light line
from Elena to him at the communion. New pictures from Gemini (R20): ep02_s1_cucina, ep02_s2_mani, ep02_s3_giorgio,
ep02_s4_ritratto in /home/claude/assets/sconosciuto/hi; until they arrive, FALLBACK pictures stand in (test only)."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines_s1 import CAPS_S1E02, S1E02  # noqa: E402

HI = "/home/claude/assets/sconosciuto/hi/"
FALLBACK = {"cucina": "studio", "mani": "studio", "giorgio": "viso", "ritratto": "veglia"}


def hi(name):
    for n in (name + "_x", name, "ep02_s1_" + name, "ep02_s2_" + name, "ep02_s3_" + name, "ep02_s4_" + name):
        if os.path.exists(HI + n + ".jpg"):
            return HI + n + ".jpg"
    return hi(FALLBACK[name]) if name in FALLBACK else None


NAMES = ("compleanno", "studio", "battesimo", "comunione", "diploma", "laurea", "viso", "veglia",
         "cucina", "mani", "giorgio", "ritratto")
PICS = {n: hi(n) for n in NAMES}
MISSING = [n for n in FALLBACK if not any(os.path.exists(HI + f"ep02_s{i}_{n}.jpg") for i in range(1, 5))]


def at(x, y, Z, fy=620):
    """framing that puts the picture point (x, y) at height fy on the 1920 px frame"""
    return (x, y + (960 - fy) / (1920 * Z), Z)


RED, LIGHT = (232, 46, 40), (255, 238, 186)
# faces, picture coordinates (measured on the 0.1 grid, /tmp/ep2_grid.jpg)
GATE, KID6 = (0.221, 0.32), (0.348, 0.579)            # compleanno: the stranger at the gate, Luca at the cake
BOY, BABY = (0.311, 0.262), (0.466, 0.59)             # battesimo: Riccardo at 17 at the door, baby Luca
LAMP, GRAD = (0.823, 0.32), (0.542, 0.557)            # diploma: by the lamppost, Luca in the middle
CAM, LAUR = (0.183, 0.491), (0.513, 0.448)            # laurea: his camera, Luca with the laurel wreath
TREE, KID8, MUM = (0.188, 0.409), (0.534, 0.546), (0.447, 0.431)   # comunione: him, Luca, Elena
PORTRAIT = (0.546, 0.328)                             # ep02_s4_ritratto: Elena's face in the frame
HELD = (0.38, 0.385)                                  # ep02_s2_mani: the stranger in the photo Giorgio holds
FACE = (0.454, 0.4375)                                # ep02_s3_giorgio: his face (nose)


def ring(p, r, col=RED, t_on=0.15):
    return ("ring", p[0], p[1], r, col, t_on)


def line(a, b, col=RED, t_on=0.10, dur=0.45):
    return ("line", a[0], a[1], b[0], b[1], col, t_on, dur)


ON = -1.0                                             # already on screen
OUT_TOP, OUT_BTN = "/home/claude/assets/sconosciuto/outro/top_3.png", "/home/claude/assets/sconosciuto/outro/button.png"
RIC = (0.61, 0.318)                                   # veglia: Riccardo in the doorway (the end of puntata 1)
SHOTS = {
    # 27/12: «Nella puntata precedente»: the last picture of puntata 1, same framing, pulling back in black and
    # white; a ring on him, then the christening with the ring on the boy at the door. Colour comes back on the hook
    "recap": [(0, "veglia", at(*RIC, 3.60, 640), at(*RIC, 2.70, 640), {"desat0": 0.90, "desat": 0.90}),
              (1, None, at(*RIC, 2.70, 640), at(*RIC, 2.50, 640),
               {"desat0": 0.90, "desat": 0.90, "marks": [ring(RIC, 0.032, t_on=0.05)]}),
              (2, "battesimo", (0.50, 0.50, 1.00), (0.49, 0.50, 1.03),
               {"desat0": 0.90, "desat": 0.90, "marks": [ring(BOY, 0.045, t_on=0.10)]})],
    "hook": [(0, "compleanno", (0.48, 0.50, 1.04), (0.47, 0.51, 1.07), {"marks": [ring(GATE, 0.05, t_on=0.25)]}),
             (1, None, (0.47, 0.51, 1.07), (0.48, 0.52, 1.09),                      # the line lands before «Guarda me»
              {"marks": [ring(GATE, 0.05, t_on=ON), line(GATE, KID6, t_on=1.55, dur=0.50)]}),
             (2, None, (0.47, 0.53, 1.12), (0.42, 0.63, 1.35),
              {"marks": [ring(GATE, 0.05, t_on=ON), line(GATE, KID6, t_on=ON), ring(KID6, 0.065, t_on=0.0)]})],
    "t1": [(0, "battesimo", (0.50, 0.50, 1.00), (0.49, 0.50, 1.02),
            {"marks": [ring(BOY, 0.045, t_on=0.12), line(BOY, BABY, t_on=0.30), ring(BABY, 0.06, t_on=0.75)]}),
           (1, "diploma", (0.53, 0.53, 1.05), (0.54, 0.537, 1.08),
            {"marks": [ring(LAMP, 0.045, t_on=0.12), line(LAMP, GRAD, t_on=0.30), ring(GRAD, 0.06, t_on=0.75)]}),
           (2, "laurea", (0.45, 0.55, 1.12), (0.435, 0.565, 1.15),
            {"marks": [ring(CAM, 0.04, t_on=0.12), line(CAM, LAUR, t_on=0.30), ring(LAUR, 0.06, t_on=0.75)]}),
           (3, None, (0.40, 0.55, 1.40), (0.36, 0.54, 1.60),
            {"marks": [ring(CAM, 0.04, t_on=ON), line(CAM, LAUR, t_on=ON), ring(LAUR, 0.06, t_on=ON)]})],
    "t2": [(0, "comunione", (0.50, 0.50, 1.04), (0.48, 0.52, 1.06), {"marks": [ring(TREE, 0.045, t_on=0.20)]}),
           (1, None, (0.47, 0.53, 1.07), (0.463, 0.537, 1.08),
            {"marks": [ring(TREE, 0.045, t_on=ON), line(TREE, KID8, t_on=0.10), ring(KID8, 0.06, t_on=0.55)]}),
           (2, None, (0.463, 0.537, 1.08), (0.46, 0.53, 1.10),
            {"marks": [ring(TREE, 0.045, t_on=ON), line(TREE, KID8, t_on=ON), ring(KID8, 0.06, t_on=ON),
                       ring(MUM, 0.05, LIGHT, t_on=0.35), line(MUM, TREE, LIGHT, t_on=0.55, dur=0.40)]}),
           (3, None, at(0.43, 0.431, 2.10, 600), at(0.44, 0.431, 2.40, 600),
            {"marks": [ring(MUM, 0.05, LIGHT, t_on=ON), line(MUM, TREE, LIGHT, t_on=ON)]})],
    "t3": [(0, "studio", (0.43, 0.77, 1.75), (0.45, 0.775, 1.90)),                       # the box: twenty-two years
           (1, "ritratto", (0.52, 0.45, 1.04), at(*PORTRAIT, 1.40, 600)),                 # her portrait
           (2, "comunione", at(0.447, 0.431, 2.60, 620), at(0.447, 0.431, 2.95, 620),
            {"desat": 0.35, "marks": [ring(MUM, 0.05, LIGHT, t_on=ON)]})],
    "t4": [(0, "cucina", (0.51, 0.505, 1.04), (0.52, 0.50, 1.20))],                       # Luca wakes his father
    "cta": [(0, "mani", (0.52, 0.46, 1.04), (0.55, 0.43, 1.30),                           # one photo at a time:
             {"marks": [ring(HELD, 0.035, t_on=0.35)]}),                                   # the same man, circled
            (1, "giorgio", at(*FACE, 1.06, 700), at(0.46, FACE[1], 1.22, 640),            # he goes white
             {"desat": 0.40}),
            (2, None, at(FACE[0], 0.42, 1.45, 640), at(FACE[0], 0.42, 1.75, 640),        # «Buttale.»
             {"desat0": 0.40, "desat": 0.60})],
    # 26/12: closing block (see puntata 1)
    "outro": [(0, None, at(FACE[0], 0.42, 1.75, 640), at(FACE[0], 0.42, 1.86, 640),
               {"desat0": 0.60, "desat": 0.65, "dim": 0.50, "cards": [(OUT_TOP, 540, 730, 0.05, False)]}),
              (1, None, at(FACE[0], 0.42, 1.86, 640), at(FACE[0], 0.42, 1.95, 640),
               {"desat0": 0.65, "desat": 0.65, "dim0": 0.50, "dim": 0.50,
                "cards": [(OUT_TOP, 540, 730, ON, False), (OUT_BTN, 540, 935, 0.06, True)]})],
}

SPEC = dict(
    work="/home/claude/v5/work/s1e02", stem="s1e02", lines=S1E02,
    voice="a3", voice_target=42.0, tempo_above=42.5,
    story=True, theme="moderno", xfade=0.20, glide=0.42, scene_pop=False,
    pause_comma=0.17, pause_stop=0.21,
    title=("", ""), accent="#ff4a3d",
    src="Lo sconosciuto nelle foto · 2", src_screen="Lo sconosciuto nelle foto · 2",
    series=("Lo sconosciuto nelle foto", 2),          # 27/12: big «PUNTATA 2» badge (hf5)
    set=PICS["compleanno"], pics=PICS, shots=SHOTS,
    heartbeat_at=("t3", 0, 0.0), music_stop=("cta", 2, -0.08), last_hold=2.0,
    caps=CAPS_S1E02, gap_after={"recap": 0.30, "cta": 1.0},            # 26/12: 1 s of silence after «Buttale.»
    force={"hook": "s1e02__hook_p_take3.wav", "t1": "s1e02__t1_v_take3.wav", "t2": "s1e02__t2_p_take1.wav",
           "t3": "s1e02__t3_p_take2.wav", "t4": "s1e02__t4_v_take3.wav", "cta": "s1e02__cta_p_take1.wav"},
    music_gain=0.22, duck=0.50, trans_sfx="whoosh_soft", trans_gain=0.20, punch_sfx=None,
    sfx=[("recap", 0, 0.0, "sting", 0.32), ("recap", 1, 0.0, "click", 0.18), ("recap", 2, 0.0, "shutter", 0.20),
         ("hook", 0, 0.15, "click", 0.22), ("hook", 2, 0.0, "whoosh_soft", 0.20),
         ("hook", 2, "punch", "heart", 0.38),
         ("t1", 0, 0.0, "shutter", 0.42), ("t1", 1, 0.0, "shutter", 0.42), ("t1", 2, 0.0, "shutter", 0.42),
         ("t1", 3, "punch", "heart", 0.34),
         ("t2", 0, 0.0, "shutter", 0.42), ("t2", 2, 0.45, "heart", 0.40), ("t2", 3, "punch", "swell_dark", 0.32),
         ("t3", 2, "punch", "heart", 0.38),
         ("cta", 0, 0.05, "page", 0.30), ("cta", 2, "punch", "boom", 0.60),
         ("outro", 0, 0.0, "sting", 0.24), ("outro", 1, -0.04, "click", 0.22)],
    out_dir="/home/claude/serie/render", file="s1e02_guarda",
)


def scene(key, u, ctx):
    pass
