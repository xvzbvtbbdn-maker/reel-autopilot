"""Lo sconosciuto nelle foto · Puntata 8 «Il nipote» (29/12/2026 23:30).
Testo: lines_s1.S1E08. Solo immagini nuove (R22): il registro con le firme (scritte nostre, la stessa mano del cartello),
l'infermiera che smette di sorridere, la madre che scrive, la busta «Per Luca. Dopo.», il padre con la busta."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines_s1 import CAPS_S1E08, S1E08  # noqa: E402
from s1_common import BASE, at, outro_shots, pic, ring  # noqa: E402

PICS = {"abbraccio": pic("ep07_s4_abbraccio"), "registro": pic("ep08_s1_registro"), "infermiera": pic("ep08_s2_infermiera"),
        "seria": pic("ep08_s3_infermiera_seria"), "scrive": pic("ep08_s4_lettera"), "busta": pic("ep08_s5_busta"),
        "giorgio": pic("ep08_s6_giorgio")}
from pos_s1e06_08 import P7, P8 as P  # noqa: E402

SHOTS = {
    "recap": [(0, "abbraccio", at(*P7["visi"], 1.40, 720), at(*P7["visi"], 1.36, 720), {"desat0": 0.90, "desat": 0.90}),
              (1, None, at(*P7["visi"], 1.36, 720), at(*P7["visi"], 1.30, 720), {"desat0": 0.90, "desat": 0.90})],
    "hook": [(0, "registro", at(*P["riga"], 1.55, 760), at(*P["riga"], 1.75, 760), {"marks": [ring(P["nipote"], 0.105, t_on=0.75)]}),
             (1, None, at(*P["nipote"], 2.30, 780), at(*P["nipote"], 2.60, 780), {"marks": [ring(P["nipote"], 0.105, t_on=-1.0)]})],
    "t1": [(0, None, at(*P["firma"], 2.10, 780), at(*P["firma"], 2.30, 780), {"marks": [ring(P["firma"], 0.170, t_on=0.60)]}),
           (1, None, at(0.50, P["alto"], 1.25, 700), at(0.50, P["basso"], 1.25, 900)),
           (2, None, at(*P["ora"], 1.90, 780), at(*P["ora"], 2.10, 780))],
    "t2": [(0, "infermiera", (0.50, 0.50, 1.02), (0.50, 0.48, 1.10)),
           (1, "scrive", (0.50, 0.50, 1.02), (0.50, 0.49, 1.08)),
           (2, None, at(*P["penna"], 1.55, 820), at(*P["penna"], 1.80, 820))],
    "t3": [(0, None, at(*P["elena"], 1.50, 700), at(*P["elena"], 1.70, 700)),
           (1, "busta", (0.50, 0.50, 1.02), (0.50, 0.49, 1.08)),
           (2, None, at(*P["scritta"], 1.45, 760), at(*P["scritta"], 1.70, 760))],
    "t4": [(0, None, at(*P["perluca"], 2.00, 780), at(*P["perluca"], 2.20, 780)),
           (1, None, at(*P["scritta"], 1.50, 760), at(*P["scritta"], 1.20, 760), {"desat": 0.30})],
    "cta": [(0, "seria", (0.50, 0.49, 1.06), (0.50, 0.46, 1.22),
             {"puzzle": {"mode": "dissolve", "front": "infermiera", "t_go": 0.62, "dur": 0.50}}),
            (1, "giorgio", (0.50, 0.48, 1.05), (0.50, 0.44, 1.30))],
    "outro": outro_shots(None, at(*P["viso_g"], 1.30, 430), 9),
}

SPEC = dict(BASE,
            work="/home/claude/v5/work/s1e08", stem="s1e08", lines=S1E08, caps=CAPS_S1E08,
            src="Lo sconosciuto nelle foto · 8", src_screen="Lo sconosciuto nelle foto · 8",
            series=("Lo sconosciuto nelle foto", 8),
            set=PICS["registro"], pics=PICS, shots=SHOTS,
            heartbeat_at=("t4", 0, 0.0), music_stop=("cta", 1, -0.08),
            gap_after={"recap": 0.30, "cta": 0.5},
            sfx=[("recap", 0, 0.0, "sting", 0.30), ("hook", 0, 0.0, "page", 0.42), ("hook", 1, "punch", "heart", 0.42),
                 ("t1", 0, 0.0, "whoosh_soft", 0.20), ("t1", 1, 0.0, "page", 0.28), ("t1", 2, "punch", "tick", 0.24),
                 ("t2", 0, 0.0, "shutter", 0.32), ("t2", 1, 0.0, "whoosh_soft", 0.20), ("t2", 2, "punch", "penna", 0.40),
                 ("t3", 0, 0.0, "penna", 0.30), ("t3", 1, 0.0, "page", 0.34), ("t3", 2, "punch", "swell_dark", 0.30),
                 ("t4", 1, "punch", "heart", 0.38),
                 ("cta", 0, 0.0, "whoosh_low", 0.24), ("cta", 1, -0.10, "passi", 0.26), ("cta", 1, "punch", "boom", 0.55),
                 ("outro", 0, 0.0, "sting", 0.24), ("outro", 1, -0.04, "click", 0.22)],
            file="s1e08_nipote")


def scene(key, u, ctx):
    pass
