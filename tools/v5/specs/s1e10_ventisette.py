"""Lo sconosciuto nelle foto · Puntata 10 «Ventisette foto» (30/12/2026 18:30).
Testo: lines_s1.S1E10. Solo immagini nuove (R23): le foto sullo zerbino, asilo e bicicletta visti da lontano, la foto del lago che si gira (scritta nostra), lui che scatta, lei
che scrive, il suo appuntamento; ripresa solo l'ultima della puntata prima."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines_s1 import CAPS_S1E10, S1E10  # noqa: E402
from s1_common import BASE, LIGHT, at, outro_shots, pic, ring, under  # noqa: E402,F401

PICS = {"pezzo": pic("ep09_s6_pezzo"), "zerbino": pic("ep10_s1_zerbino"), "asilo": pic("ep10_s2_asilo"),
        "bici": pic("ep10_s3_bici"), "lago": pic("ep10_s4_lago"), "retro": pic("ep10_s5_retro"),
        "scattava": pic("ep10_s6_scattava"), "scriveva": pic("ep10_s7_scriveva"), "ultima": pic("ep10_s8_ultima")}
from pos_s1e09_11 import P9, P10 as P  # noqa: E402

FRONT, BACK = (PICS["lago"], P["quad_a"]), (PICS["retro"], P["quad_b"])
FL = {"mode": "flip2", "front": "lago", "a": FRONT, "b": BACK, "table": FRONT}

SHOTS = {
    "recap": [(0, "pezzo", (0.50, 0.47, 1.06), (0.50, 0.47, 1.04), {"desat0": 0.90, "desat": 0.90}),
              (1, None, at(*P9["riga"], 1.20, 700), at(*P9["riga"], 1.28, 700), {"desat0": 0.90, "desat": 0.90})],
    # first frame: the heap of photos of him, seen from afar, on his doormat
    "hook": [(0, "zerbino", at(*P["foto"], 1.12, 700), at(*P["foto"], 1.24, 700)),
             (1, None, at(*P["foto"], 1.60, 700), at(*P["foto"], 1.85, 700))],
    "t1": [(0, None, at(0.40, 0.36, 1.50, 720), at(0.60, 0.40, 1.50, 720)),
           (1, "asilo", (0.50, 0.50, 1.00), at(*P["bimbo"], 1.22, 720)),
           (2, "bici", (0.50, 0.50, 1.00), at(*P["bici"], 1.16, 720)),
           (3, None, at(*P["bici"], 1.40, 720), (0.50, 0.50, 1.04)),
           (4, None, (0.50, 0.50, 1.04), (0.50, 0.50, 1.10), {"desat": 0.20})],
    "t2": [(0, "lago", (0.50, 0.50, 1.00), at(*P["lago"], 1.06, 720)),
           (1, "retro", (0.50, 0.50, 1.00), at(0.50, 0.34, 1.10, 680), {"puzzle": dict(FL, t_go=0.10, dur=0.52)}),
           (2, None, at(*P["riga1"], 1.22, 640), at(*P["riga1"], 1.32, 640)),
           (3, None, at(0.520, P["riga2"][1], 1.24, 760), at(0.522, P["riga2"][1], 1.36, 760))],
    "t3": [(0, "scattava", at(*P["viso_r"], 1.12, 640), at(*P["viso_r"], 1.26, 640)),
           (1, "scriveva", at(*P["viso_e"], 1.00, 560), at(*P["mano_e"], 1.06, 1010))],
    "cta": [(0, "ultima", (0.50, 0.50, 1.02), (0.50, 0.48, 1.08)),
            (1, None, at(*P["nota1"], 1.20, 640), at(*P["nota1"], 1.30, 640)),
            (2, None, at(*P["nota2"], 1.45, 740), at(*P["nota2"], 1.68, 740))],
    "outro": outro_shots(None, at(*P["nota1"], 1.10, 420), 11),
}

SPEC = dict(BASE,
            work="/home/claude/v5/work/s1e10", stem="s1e10", lines=S1E10, caps=CAPS_S1E10,
            src="Lo sconosciuto nelle foto · 10", src_screen="Lo sconosciuto nelle foto · 10",
            series=("Lo sconosciuto nelle foto", 10),
            set=PICS["zerbino"], pics=PICS, shots=SHOTS,
            heartbeat_at=("cta", 0, 0.0), music_stop=("cta", 2, -0.08),
            gap_after={"recap": 0.30, "cta": 0.5},
            sfx=[("recap", 0, 0.0, "sting", 0.30), ("hook", 0, 0.0, "shutter", 0.44), ("hook", 1, "punch", "heart", 0.42),
                 ("t1", 1, 0.0, "shutter", 0.34), ("t1", 2, 0.0, "shutter", 0.34), ("t1", 4, "punch", "swell_dark", 0.30),
                 ("t2", 0, 0.0, "page", 0.26), ("t2", 1, 0.04, "page", 0.40), ("t2", 3, "punch", "heart", 0.38),
                 ("t3", 0, 0.0, "shutter", 0.40), ("t3", 1, 0.0, "penna", 0.30),
                 ("cta", 0, 0.0, "page", 0.28), ("cta", 2, "punch", "boom", 0.55),
                 ("outro", 0, 0.0, "sting", 0.24), ("outro", 1, -0.04, "click", 0.22)],
            file="s1e10_ventisette")


def scene(key, u, ctx):
    pass
