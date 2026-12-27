"""Lo sconosciuto nelle foto · Puntata 1 «La scatola» (serie 1, dal 27/12/2026). Pictures by Gemini (Drive:
Gemini_immagini/sconosciuto_foto, folder 1JX6ddzz1jR3AiINRM6NFE_MBMWCv1YC_), upscaled 3x in
/home/claude/assets/sconosciuto/hi; overlay_s1.py bakes the readable details into *_x.jpg (Elena's handwriting on the
box label, the lock screen with Marta's message, the film date imprints on the prints).
Script: lines_s1.S1E01 (Gemini's R18 rewrite + my hook). Shots follow the voice (render5 story shots); the subject of
every close-up sits above the captions (y_c = y + 0.104/Z puts it ~200 px above the frame centre).
Sound: suspense.py (dark piano and pad, a heartbeat from «Ventidue anni», everything stops before the last line),
a shutter on every photo and on «fotografica», the phone buzzing, a low boom on «camera»."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines_s1 import CAPS_S1E01, S1E01  # noqa: E402

HI = "/home/claude/assets/sconosciuto/hi/"


def hi(name):
    x = HI + name + "_x.jpg"
    return x if os.path.exists(x) else HI + name + ".jpg"


NAMES = ("compleanno", "studio", "battesimo", "comunione", "diploma", "laurea", "viso", "telefono", "veglia")
PICS = {n: hi(n) for n in NAMES}


def at(x, y, Z, fy=620):
    """framing that puts the picture point (x, y) at height fy on the 1920 px frame: below the series pill
    (286-336 px) and above the captions (from ~1050 px). Points measured on a 0.02 grid (/tmp/grid.jpg)."""
    return (x, y + (960 - fy) / (1920 * Z), Z)


# faces and objects, picture coordinates
GATE = (0.225, 0.32)          # the stranger at the gate (compleanno)
BOY = (0.31, 0.257)           # a boy at the church door (battesimo, 1999: he is 17)
TREE = (0.19, 0.415)          # under the tree (comunione)
LAMP = (0.83, 0.304)          # by the lamppost (diploma)
COL = (0.168, 0.43)           # behind the column (laurea); his camera at (0.17, 0.4925)
CAM = (0.17, 0.4925)
EYES = (0.48, 0.35)           # Luca (viso)
LABEL = (0.766, 0.764)        # the label on the lid (studio)
CARD = (0.545, 0.48)          # Marta's notification (telefono_x)
DOOR = (0.61, 0.31)           # Riccardo in the doorway (veglia)

# (piece, picture or None = same as before, framing at the start, framing at the end[, effects]); framing = (x, y, zoom)
OUT_TOP, OUT_BTN = "/home/claude/assets/sconosciuto/outro/top_2.png", "/home/claude/assets/sconosciuto/outro/button.png"
SHOTS = {
    "hook": [(0, "compleanno", (0.50, 0.50, 1.04), (0.44, 0.47, 1.18)),
             (1, None, at(*GATE, 2.30, 600), at(*GATE, 2.65, 600))],                # «Guarda lo sfondo»
    "t1": [(0, "studio", (0.50, 0.42, 1.04), (0.50, 0.43, 1.30)),                   # Luca at the desk
           (1, None, (0.43, 0.77, 1.75), (0.45, 0.775, 1.90)),                      # the box of photos
           (2, None, at(*LABEL, 2.50, 700), at(*LABEL, 2.70, 680)),                 # the lid, the label
           (3, None, at(*LABEL, 3.00, 640), at(*LABEL, 3.30, 640))],                # her handwriting
    "t2": [(0, "battesimo", (0.48, 0.48, 1.05), at(*BOY, 1.95, 600)),
           (1, "comunione", (0.50, 0.48, 1.05), at(*TREE, 1.95, 600)),
           (2, "diploma", (0.50, 0.48, 1.05), at(*LAMP, 1.95, 600)),
           (3, "laurea", (0.50, 0.48, 1.05), at(*COL, 1.95, 600)),
           (4, None, at(*CAM, 2.40, 820), at(*CAM, 2.65, 820))],                   # the camera in his hands
    "t3": [(0, "viso", (0.50, 0.46, 1.04), at(*EYES, 1.30, 640)),
           (1, None, at(*EYES, 1.70, 640), at(*EYES, 1.85, 640)),
           (2, None, at(*EYES, 2.20, 640), at(*EYES, 2.45, 640), {"desat": 0.25})],
    "t4": [(0, "telefono", (0.52, 0.50, 1.04), at(*CARD, 1.60, 820))],             # Marta's message lands
    "cta": [(0, "veglia", (0.50, 0.48, 1.04), at(0.59, 0.31, 1.40, 600)),
            (1, None, at(*DOOR, 2.10, 620), at(*DOOR, 2.35, 620)),
            (2, None, at(*DOOR, 3.10, 640), at(*DOOR, 3.60, 640), {"desat": 0.35})],
    # 26/12: closing block. The picture keeps creeping in, darkens; «CONTINUA / PUNTATA 2» rises in, the follow
    # button pops on «segui il profilo» (outro_card.py)
    "outro": [(0, None, at(*DOOR, 3.60, 640), at(*DOOR, 3.75, 640),
               {"desat0": 0.35, "desat": 0.50, "dim": 0.50, "cards": [(OUT_TOP, 540, 730, 0.05, False)]}),
              (1, None, at(*DOOR, 3.75, 640), at(*DOOR, 3.86, 640),
               {"desat0": 0.50, "desat": 0.50, "dim0": 0.50, "dim": 0.50,
                "cards": [(OUT_TOP, 540, 730, -1.0, False), (OUT_BTN, 540, 935, 0.06, True)]})],
}

SHUTTER = [("t2", i, 0.0, "shutter", 0.42) for i in range(4)]

SPEC = dict(
    work="/home/claude/v5/work/s1e01", stem="s1e01", lines=S1E01,
    voice="a3", voice_target=42.0, tempo_above=42.5,
    story=True, theme="moderno", xfade=0.20, glide=0.42, scene_pop=False,
    pause_comma=0.17, pause_stop=0.21,                  # the tighter pace asked on 24/12 20:39
    title=("", ""), accent="#ff4a3d",
    src="Lo sconosciuto nelle foto · 1", src_screen="Lo sconosciuto nelle foto · 1",
    series=("Lo sconosciuto nelle foto", 1),          # 27/12: big «PUNTATA 1» badge (hf5)
    set=PICS["compleanno"], pics=PICS, shots=SHOTS,
    heartbeat_at=("t3", 0, 0.0), music_stop=("cta", 2, -0.08), last_hold=2.0,   # the end card stays ~1 s
    caps=CAPS_S1E01, gap_after={"cta": 1.0},            # 26/12: 1 s of silence after the cliffhanger
    force={"hook": "s1e01__hook_p_take3.wav", "t1": "s1e01__t1_p_take3.wav", "t2": "s1e01__t2_p_take3.wav",
           "t3": "s1e01__t3_v_take2.wav", "t4": "s1e01__t4_p_take3.wav", "cta": "s1e01__cta_v_take1.wav"},
    music_gain=0.22, duck=0.50, trans_sfx="whoosh_soft", trans_gain=0.20, punch_sfx=None,
    sfx=[("hook", 0, 0.0, "sting", 0.32), ("hook", 1, 0.0, "heart", 0.38), ("t1", 1, 0.0, "page", 0.35),
         ("t1", 3, 0.0, "swell_dark", 0.30)] + SHUTTER +
        [("t2", 4, "punch", "shutter", 0.45), ("t3", 2, "punch", "heart", 0.40), ("t4", 0, 0.05, "phone_buzz", 0.13),
         ("cta", 2, "punch", "boom", 0.60),
         ("outro", 0, 0.0, "sting", 0.24), ("outro", 1, -0.04, "click", 0.22)],
    out_dir="/home/claude/serie/render", file="s1e01_sconosciuto",
)


def scene(key, u, ctx):
    pass
