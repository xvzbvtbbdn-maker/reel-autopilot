"""Lo sconosciuto nelle foto · Puntata 5 «Il ragazzo del battesimo» (28/12/2026 23:30).
Testo: lines_s1.S1E05 (gancio 9/10 per Gemini, con il suo «già»; senza l'elenco delle foto già viste). Solo immagini nuove
(R21): ep05_s1_ragazzo, ep05_s3_confronto, ep05_occhi (i due visi, montati da noi); ripresa solo l'ultima della puntata 4."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines_s1 import CAPS_S1E05, S1E05  # noqa: E402
from s1_common import BASE, LIGHT, ON, at, line, outro_shots, pic, ring  # noqa: E402

PICS = {"retro": pic("ep04_s2_retro"), "ragazzo": pic("ep05_s1_ragazzo"), "confronto": pic("ep05_s3_confronto"),
        "occhi": pic("ep05_occhi")}
BACK = (0.42, 0.400)
EYES = (0.53, 0.420)                                            # ragazzo: between his eyes
LENS, CHRIST = (0.41, 0.355), (0.265, 0.455)                    # confronto: the lens, the christening print
B1, B2, E1, E2 = (0.237, 0.280), (0.763, 0.330), (0.237, 0.725), (0.763, 0.775)   # occhi: his eyes above, hers below

SHOTS = {
    "recap": [(0, "retro", at(*BACK, 2.10, 800), at(*BACK, 2.00, 800), {"desat0": 0.90, "desat": 0.90}),
              (1, None, at(*BACK, 2.00, 800), at(*BACK, 1.92, 800), {"desat0": 0.90, "desat": 0.90})],
    "hook": [(0, "ragazzo", (0.50, 0.50, 1.00), (0.50, 0.49, 1.05)),
             (1, None, (0.50, 0.49, 1.05), (0.51, 0.47, 1.28))],
    "t1": [(0, "confronto", (0.45, 0.45, 1.05), (0.44, 0.43, 1.15)),
           (1, None, at(*LENS, 1.95, 740), at(*LENS, 2.20, 740)),
           (2, None, at(*CHRIST, 2.00, 740), at(*CHRIST, 2.30, 740))],
    "t3": [(0, "ragazzo", (0.50, 0.50, 1.10), (0.50, 0.49, 1.16)),
           (1, None, (0.50, 0.49, 1.16), (0.50, 0.48, 1.24), {"desat": 0.45})],
    "t4": [(0, None, at(*EYES, 1.45, 780), at(*EYES, 1.80, 780)),
           (1, None, at(0.32, 0.40, 2.40, 780), at(0.32, 0.40, 3.00, 780))],
    "cta": [(0, "occhi", (0.50, 0.50, 1.00), (0.50, 0.50, 1.03)),
            (1, None, (0.50, 0.50, 1.03), (0.50, 0.50, 1.07),
             {"marks": [ring(B1, 0.13, t_on=0.05), ring(B2, 0.13, t_on=0.05), ring(E1, 0.13, LIGHT, t_on=0.35),
                        ring(E2, 0.13, LIGHT, t_on=0.35)]})],
    "outro": outro_shots(None, at(0.50, 0.305, 1.42, 425), 6),                      # his eyes above the card
}

SPEC = dict(BASE,
            work="/home/claude/v5/work/s1e05", stem="s1e05", lines=S1E05, caps=CAPS_S1E05,
            src="Lo sconosciuto nelle foto · 5", src_screen="Lo sconosciuto nelle foto · 5",
            series=("Lo sconosciuto nelle foto", 5),
            set=PICS["ragazzo"], pics=PICS, shots=SHOTS,
            heartbeat_at=("t3", 0, 0.0), music_stop=("cta", 1, -0.08),
            gap_after={"recap": 0.30, "cta": 0.5},
            sfx=[("recap", 0, 0.0, "sting", 0.30), ("hook", 0, 0.0, "shutter", 0.40), ("hook", 1, "punch", "heart", 0.40),
                 ("t1", 0, 0.0, "page", 0.30), ("t1", 1, 0.0, "whoosh_soft", 0.20), ("t1", 2, "punch", "swell_dark", 0.30),
                 ("t3", 0, 0.0, "shutter", 0.36), ("t3", 1, "punch", "heart", 0.38),
                 ("t4", 0, 0.0, "whoosh_soft", 0.22), ("t4", 1, 0.0, "whoosh_low", 0.24),
                 ("cta", 0, 0.0, "shutter", 0.42), ("cta", 1, "punch", "boom", 0.55),
                 ("outro", 0, 0.0, "sting", 0.24), ("outro", 1, -0.04, "click", 0.22)],
            file="s1e05_ragazzo")


def scene(key, u, ctx):
    pass
