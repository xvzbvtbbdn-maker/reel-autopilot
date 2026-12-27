"""Lo sconosciuto nelle foto · Puntata 3 «Per R.» (28/12/2026 13:00).
Testo: lines_s1.S1E03 (schema «La storia perfetta», gancio rivisto due volte con Gemini). Regole di Emmanuele del 27/12:
mini riassunto di 2 s senza «Nella puntata precedente», solo immagini nuove (l'unica ripresa è l'ultima della puntata 2,
il padre di «Buttale.», in bianco e nero). Immagini di Gemini (R21): ep03_s1_strappo, s2_cestino, s3_cassetto,
s4_lettera (+ «Per R.» e «Mi manchi ogni giorno.» scritti da noi), s5_cancellato (+ data e «Oggi è nato tuo»)."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines_s1 import CAPS_S1E03, S1E03  # noqa: E402
from s1_common import BASE, LIGHT, ON, at, line, outro_shots, pic, ring  # noqa: E402,F401

PICS = {"giorgio": pic("ep02_s3_giorgio"), "strappo": pic("ep03_s1_strappo"), "cestino": pic("ep03_s2_cestino"),
        "cassetto": pic("ep03_s3_cassetto"), "lettera": pic("ep03_s4_lettera"), "cancellato": pic("ep03_s5_cancellato")}
FACE_G = (0.454, 0.4375)                     # ep02_s3_giorgio: his face (end of puntata 2)
G_FACE, TORN = (0.50, 0.295), (0.515, 0.573)  # strappo: Giorgio's face, the photo he tears
HALVES = (0.52, 0.52)                         # cestino: the two halves
BUNDLE, KEY = (0.55, 0.40), (0.745, 0.595)    # cassetto: the bundle in Luca's hand, the key in the lock
ENVELOPE, LAST = (0.755, 0.625), (0.41, 0.876)  # lettera: «Per R.» on the envelope, «Mi manchi ogni giorno.»
DATE, BORN = (0.63, 0.468), (0.42, 0.652)     # cancellato: the date, «Oggi è nato tuo»
SCRIBBLE = (0.50, 0.690)

SHOTS = {
    "recap": [(0, "giorgio", at(FACE_G[0], 0.42, 1.75, 640), at(FACE_G[0], 0.42, 1.60, 640),
               {"desat0": 0.90, "desat": 0.90}),
              (1, None, at(FACE_G[0], 0.42, 1.60, 640), at(FACE_G[0], 0.42, 1.52, 640), {"desat0": 0.90, "desat": 0.90})],
    "hook": [(0, "strappo", at(*G_FACE, 1.68, 480), at(*G_FACE, 1.84, 480)),              # his face and the tear at once
             (1, None, at(*TORN, 2.15, 800), at(*TORN, 2.55, 800), {"marks": [ring(TORN, 0.110, t_on=0.25)]}),
             (2, None, at(*G_FACE, 2.30, 700), at(*G_FACE, 2.60, 700))],
    "t1": [(0, "cestino", (0.52, 0.52, 1.10), (0.52, 0.53, 1.32)),
           (1, None, (0.52, 0.53, 1.32), (0.52, 0.53, 1.55)),
           (2, "strappo", at(0.505, 0.298, 3.90, 700), at(0.505, 0.298, 4.30, 700), {"desat": 0.30})],       # his eyes
    "t2": [(0, "cassetto", (0.52, 0.50, 1.04), (0.54, 0.48, 1.14)),
           (1, None, at(*KEY, 2.10, 900), at(*KEY, 2.40, 900), {"marks": [ring(KEY, 0.05, LIGHT, t_on=0.20)]}),
           (2, None, at(*BUNDLE, 1.55, 860), at(*BUNDLE, 1.75, 860)),
           (3, "lettera", (0.55, 0.62, 1.12), (0.62, 0.61, 1.35)),
           (4, None, at(*ENVELOPE, 2.00, 800), at(*ENVELOPE, 2.25, 800), {"marks": [ring(ENVELOPE, 0.125, t_on=0.10)]})],
    "t3": [(0, "lettera", at(0.38, 0.70, 1.45, 900), at(0.38, 0.72, 1.60, 900)),
           (1, None, at(0.38, 0.76, 1.75, 960), at(0.38, 0.80, 1.95, 960)),
           (2, None, at(*LAST, 1.95, 860), at(*LAST, 2.10, 860))],
    "t4": [(0, "cancellato", (0.50, 0.62, 1.10), (0.54, 0.56, 1.30)),
           (1, None, at(*DATE, 2.10, 800), at(*DATE, 2.40, 800), {"marks": [ring(DATE, 0.150, t_on=0.10)]})],
    "cta": [(0, None, at(*BORN, 1.95, 760), at(*BORN, 2.05, 760)),
            (1, None, at(*SCRIBBLE, 1.75, 800), at(*SCRIBBLE, 1.95, 800), {"desat": 0.40})],
    "outro": outro_shots("lettera", at(*ENVELOPE, 2.05, 1500), 4),                        # the question is «chi è R.»
}

SPEC = dict(BASE,
            work="/home/claude/v5/work/s1e03", stem="s1e03", lines=S1E03, caps=CAPS_S1E03,
            src="Lo sconosciuto nelle foto · 3", src_screen="Lo sconosciuto nelle foto · 3",
            series=("Lo sconosciuto nelle foto", 3),
            set=PICS["strappo"], pics=PICS, shots=SHOTS,
            heartbeat_at=("t3", 0, 0.0), music_stop=("cta", 1, -0.08),
            gap_after={"recap": 0.30, "cta": 0.5},
            sfx=[("recap", 0, 0.0, "sting", 0.30), ("recap", 1, 0.0, "click", 0.18),
                 ("hook", 1, 0.20, "paper_rip", 0.55), ("hook", 2, "punch", "heart", 0.38),
                 ("t1", 0, 0.0, "trash", 0.35), ("t1", 1, 0.55, "impact", 0.40), ("t1", 2, "punch", "heart", 0.34),
                 ("t2", 0, 0.0, "creak", 0.32), ("t2", 1, 0.10, "lock", 0.35), ("t2", 3, 0.0, "page", 0.30),
                 ("t2", 4, "punch", "swell_dark", 0.30),
                 ("t3", 2, "punch", "heart", 0.38),
                 ("t4", 1, "punch", "heart", 0.36),
                 ("cta", 0, 0.05, "page", 0.28), ("cta", 1, "punch", "boom", 0.55),
                 ("outro", 0, 0.0, "sting", 0.24), ("outro", 1, -0.04, "click", 0.22)],
            file="s1e03_per_r")


def scene(key, u, ctx):
    pass
