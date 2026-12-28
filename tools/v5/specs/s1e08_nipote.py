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
    # first frame: his name and «nipote», with the nurse's finger under it
    "hook": [(0, "registro", at(*P["riga"], 1.86, 700), at(*P["riga"], 2.04, 700), {"marks": [ring(P["nipote"], 0.076, t_on=1.05)]}),
             (1, None, at(*P["nipote"], 2.75, 700), at(*P["nipote"], 3.05, 700), {"marks": [ring(P["nipote"], 0.076, t_on=-1.0)]})],
    "t1": [(0, None, at(*P["firma"], 2.10, 740), at(*P["firma"], 2.30, 740), {"marks": [ring(P["firma"], 0.112, t_on=0.45)]}),
           (1, None, at(0.44, P["alto"], 1.50, 640), at(0.44, P["basso"], 1.50, 800)),
           (2, None, at(*P["ora"], 1.90, 760), at(*P["ora"], 2.08, 760))],
    "t2": [(0, "infermiera", (0.50, 0.44, 1.12), (0.50, 0.41, 1.22)),
           (1, "scrive", (0.50, 0.46, 1.04), (0.50, 0.45, 1.12)),
           (2, None, at(*P["penna"], 2.05, 780), at(*P["penna"], 2.32, 780))],
    "t3": [(0, None, at(*P["elena"], 1.70, 700), at(*P["elena"], 1.86, 700)),
           (1, "busta", (0.50, 0.43, 1.05), (0.50, 0.41, 1.12)),
           (2, None, at(*P["scritta"], 1.52, 700), at(*P["scritta"], 1.72, 700))],
    "t4": [(0, None, at(*P["perluca"], 1.95, 720), at(*P["perluca"], 2.12, 720)),
           (1, None, at(*P["scritta"], 1.50, 760), at(*P["scritta"], 1.20, 760), {"desat": 0.30})],
    "cta": [(0, "seria", at(*P["viso_i"], 1.45, 640), at(*P["viso_i"], 1.72, 640),
             {"puzzle": {"mode": "dissolve", "front": "infermiera", "t_go": 0.62, "dur": 0.50}}),
            (1, "giorgio", (0.50, 0.505, 1.05), (0.50, 0.475, 1.30))],
    "outro": outro_shots(None, at(*P["viso_g"], 1.30, 430), 9),
}

SPEC = dict(BASE,
            work="/home/claude/v5/work/s1e08", stem="s1e08", lines=S1E08, caps=CAPS_S1E08,
            src="Lo sconosciuto nelle foto · 8", src_screen="Lo sconosciuto nelle foto · 8",
            series=("Lo sconosciuto nelle foto", 8),
            set=PICS["registro"], pics=PICS, shots=SHOTS,
            heartbeat_at=("t4", 0, 0.0), music_stop=("cta", 1, -0.08),
            gap_after={"recap": 0.30, "cta": 0.5}, trans_off=("t3",),             # the whoosh covered «penna»: the pen itself leads into t3
            sfx=[("recap", 0, 0.0, "sting", 0.30), ("hook", 0, 0.0, "page", 0.42), ("hook", 1, "punch", "heart", 0.42),
                 ("t1", 0, 0.0, "whoosh_soft", 0.20), ("t1", 1, 0.0, "page", 0.28), ("t1", 2, "punch", "tick", 0.24),
                 ("t2", 0, 0.0, "shutter", 0.32), ("t2", 1, 0.0, "whoosh_soft", 0.20), ("t2", 2, 0.0, "page", 0.22),
                 ("t3", 0, 0.0, "penna", 0.34), ("t3", 1, 0.0, "page", 0.34), ("t3", 2, "punch", "swell_dark", 0.30),
                 ("t4", 1, "punch", "heart", 0.38),
                 ("cta", 0, 0.0, "whoosh_low", 0.24), ("cta", 1, -0.10, "passi", 0.26), ("cta", 1, "punch", "boom", 0.55),
                 ("outro", 0, 0.0, "sting", 0.24), ("outro", 1, -0.04, "click", 0.22)],
            file="s1e08_nipote")


def scene(key, u, ctx):
    pass
