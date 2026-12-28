"""Lo sconosciuto nelle foto · Puntata 9 «La lettera bruciata» (30/12/2026 13:00).
Testo: lines_s1.S1E09. Solo immagini nuove (R23): busta bruciata, il padre davanti al camino, la foto sulla mensola con lui fuori dalla finestra, il ricordo della lite, la
riga rimasta nella cenere (scritta nostra); ripresa solo l'ultima della puntata prima."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines_s1 import CAPS_S1E09, S1E09  # noqa: E402
from s1_common import BASE, LIGHT, at, outro_shots, pic, ring, under  # noqa: E402,F401

PICS = {"giorgio8": pic("ep08_s6_giorgio"), "fuoco": pic("ep09_s1_fuoco"), "giorgio": pic("ep09_s2_giorgio"),
        "cornice": pic("ep09_s3_cornice"), "undici": pic("ep09_s4_undici"), "cenere": pic("ep09_s5_cenere"),
        "pezzo": pic("ep09_s6_pezzo")}
from pos_s1e09_11 import P9 as P  # noqa: E402

SHOTS = {
    "recap": [(0, "giorgio8", (0.50, 0.505, 1.05), (0.50, 0.50, 1.10), {"desat0": 0.90, "desat": 0.90}),
              (1, None, (0.50, 0.50, 1.10), (0.50, 0.49, 1.16), {"desat0": 0.90, "desat": 0.90})],
    # first frame: the envelope with his name, already burning
    "hook": [(0, "fuoco", at(*P["busta"], 1.12, 700), at(*P["busta"], 1.30, 700)),
             (1, None, at(*P["scritta"], 1.75, 700), at(*P["scritta"], 1.98, 700))],
    "t1": [(0, "giorgio", (0.50, 0.50, 1.00), (0.50, 0.49, 1.06)),
           (1, None, at(*P["viso"], 1.40, 680), at(*P["viso"], 1.50, 680)),
           (2, None, at(*P["viso"], 1.90, 680), at(*P["viso"], 2.12, 680))],
    "t2": [(0, "cornice", at(*P["cornice"], 1.06, 700), at(*P["cornice"], 1.14, 700)),
           (1, None, at(*P["uomo"], 2.10, 720), at(*P["uomo"], 2.35, 720), {"marks": [ring(P["uomo"], 0.085, t_on=0.06)]}),
           (2, "undici", (0.50, 0.50, 1.00), (0.50, 0.49, 1.05)),
           (3, None, at(*P["luca"], 1.45, 720), at(*P["luca"], 1.55, 720)),
           (4, None, at(*P["ombre"], 1.60, 700), at(*P["ombre"], 1.85, 700))],
    "t3": [(0, "cenere", (0.50, 0.50, 1.00), (0.50, 0.49, 1.05)),
           (1, None, at(*P["pezzo"], 1.40, 720), at(*P["pezzo"], 1.55, 720)),
           (2, None, at(*P["pezzo"], 1.90, 720), at(*P["pezzo"], 2.05, 720))],
    "cta": [(0, "pezzo", (0.50, 0.47, 1.04), (0.50, 0.46, 1.10)),
            (1, None, at(*P["riga"], 1.18, 700), at(*P["riga"], 1.34, 700))],
    "outro": outro_shots(None, at(*P["riga"], 1.10, 430), 10),
}

SPEC = dict(BASE,
            work="/home/claude/v5/work/s1e09", stem="s1e09", lines=S1E09, caps=CAPS_S1E09,
            src="Lo sconosciuto nelle foto · 9", src_screen="Lo sconosciuto nelle foto · 9",
            series=("Lo sconosciuto nelle foto", 9),
            set=PICS["fuoco"], pics=PICS, shots=SHOTS,
            heartbeat_at=("t3", 1, 0.0), music_stop=("cta", 1, -0.08),
            gap_after={"recap": 0.30, "cta": 0.5},
            force={"recap": "s1e09__recap_p_take3.wav"},                 # the shortest: the hook comes at 2.6 s
            sfx=[("recap", 0, 0.0, "sting", 0.30), ("hook", 0, -0.05, "fire", 0.42), ("hook", 1, "punch", "heart", 0.42),
                 ("t1", 0, 0.0, "whoosh_low", 0.22), ("t1", 2, "punch", "swell_dark", 0.30),
                 ("t2", 0, 0.0, "whoosh_soft", 0.20), ("t2", 1, "punch", "boom", 0.30),
                 ("t2", 2, 0.0, "creak", 0.22), ("t2", 4, "punch", "heart", 0.38),
                 ("t3", 0, 0.0, "passi", 0.20), ("t3", 1, 0.0, "page", 0.24),
                 ("cta", 0, 0.0, "page", 0.24), ("cta", 1, "punch", "boom", 0.55),
                 ("outro", 0, 0.0, "sting", 0.24), ("outro", 1, -0.04, "click", 0.22)],
            file="s1e09_bruciata")


def scene(key, u, ctx):
    pass
