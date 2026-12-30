"""«Il prigioniero del Castello d'If» · Puntata 4 «Il nome sulla busta» (2/1/2027 13:00). Testo: lines_if.IF04. I punti in P sono provvisori finché
non arrivano i disegni (R25): si misurano su 756x1344 e si controllano con anteprima.py."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from if_common import at, g, outro_shots, pic, ring, spec  # noqa: E402,F401
from lines_if import EPS, caps  # noqa: E402

PICS = {"dito": pic("ep03_s9_sguardo_verita"), "busta": pic("ep04_s1_busta"), "due": pic("ep04_s2_due_domande"),
        "contabile": pic("ep04_s3_contabile"), "pescatore": pic("ep04_s4_pescatore"), "mano": pic("ep04_s5_mano_sinistra"),
        "magistrato": pic("ep04_s6_magistrato"), "occhi": pic("ep04_s7_occhi_chiusi"), "cenere": pic("ep04_s8_cenere"),
        "pugni": pic("ep04_s9_pugni")}
P = dict(viso9=g(381, 396), nome=g(378, 470), fiamma=g(420, 640), viso=g(380, 400), dita=g(300, 420), sorriso=g(380, 330), lui=g(420, 300),
         lei=g(330, 400), penna=g(380, 520), foglio=g(380, 600), giudice=g(380, 340), busta=g(330, 560), chiusi=g(380, 420), cenere=g(380, 520),
         pugni=g(378, 640), vecchio=g(380, 300))

SHOTS = {
    "recap": [(0, "dito", at(*P["viso9"], 1.25, 640), at(*P["viso9"], 1.32, 640), {"desat0": 0.90, "desat": 0.90}),
              (1, None, at(*P["viso9"], 1.55, 650), at(*P["viso9"], 1.65, 650), {"desat0": 0.90, "desat": 0.90})],
    # first frame: the name on the envelope, the flame already at its corner
    "hook": [(0, "busta", at(*P["nome"], 1.30, 680), at(*P["nome"], 1.45, 680)),
             (1, None, at(*P["nome"], 1.90, 680), at(*P["nome"], 2.15, 680))],
    "t1": [(0, "due", (0.50, 0.46, 1.04), at(*P["viso"], 1.14, 620)),
           (2, None, at(*P["dita"], 1.60, 680), at(*P["dita"], 1.70, 680)),
           (4, None, at(*P["viso"], 1.90, 660), at(*P["viso"], 2.10, 660))],
    "t2": [(0, "contabile", (0.50, 0.46, 1.04), at(*P["sorriso"], 1.14, 600)),
           (1, None, at(*P["sorriso"], 1.90, 650), at(*P["sorriso"], 2.05, 650)),
           (3, None, at(*P["sorriso"], 1.35, 620), at(*P["sorriso"], 1.50, 620), {"desat": 0.25})],
    "t3": [(0, "due", at(*P["dita"], 1.80, 680), at(*P["dita"], 1.92, 680)),
           (2, "pescatore", at(*P["lui"], 1.70, 640), at(*P["lui"], 1.82, 640)),
           (3, None, (0.50, 0.46, 1.04), at(*P["lei"], 1.16, 640)),
           (4, None, at(*P["lui"], 1.95, 650), at(*P["lui"], 2.20, 650))],
    "t4": [(0, "mano", (0.50, 0.46, 1.06), at(*P["foglio"], 1.16, 760)),
           (1, None, at(*P["foglio"], 1.60, 760), at(*P["foglio"], 1.70, 760)),
           (2, None, at(*P["penna"], 1.90, 700), at(*P["penna"], 2.05, 700)),
           (3, None, at(*P["penna"], 1.40, 700), at(*P["penna"], 1.30, 700))],
    "t5": [(0, "mano", at(*P["foglio"], 1.25, 760), at(*P["foglio"], 1.18, 760), {"dim": 0.20}),
           (2, "magistrato", at(*P["busta"], 1.60, 740), at(*P["busta"], 1.50, 740)),
           (3, None, at(*P["giudice"], 1.60, 640), at(*P["giudice"], 1.90, 640))],
    "t6": [(0, "due", at(*P["viso"], 1.60, 640), at(*P["viso"], 1.72, 640)),
           (2, "busta", at(*P["nome"], 1.75, 680), at(*P["nome"], 1.90, 680)),
           (3, "occhi", at(*P["chiusi"], 1.15, 640), at(*P["chiusi"], 1.25, 640)),
           (4, None, at(*P["chiusi"], 1.75, 660), at(*P["chiusi"], 2.00, 660))],
    "t7": [(0, "cenere", (0.50, 0.46, 1.04), at(*P["cenere"], 1.16, 680)),
           (1, None, at(*P["cenere"], 1.70, 700), at(*P["cenere"], 1.85, 700)),
           (2, None, at(*P["cenere"], 2.20, 700), at(*P["cenere"], 2.45, 700), {"desat": 0.25})],
    "cta": [(0, "pugni", at(*P["pugni"], 1.70, 780), at(*P["pugni"], 1.82, 780)),
            (1, None, at(*P["vecchio"], 1.50, 600), at(*P["vecchio"], 1.65, 600)),
            (3, None, at(*P["vecchio"], 1.95, 640), at(*P["vecchio"], 2.10, 640)),
            (5, None, at(*P["pugni"], 1.30, 860), at(*P["pugni"], 1.55, 860), {"desat": 0.25})],
    "outro": outro_shots(at(*P["pugni"], 1.20, 760), 5),
}

SPEC = spec(4, EPS[4], caps(4), "if04_busta", set=PICS["busta"], pics=PICS, shots=SHOTS,
            heartbeat_at=("t5", 2, 0.0), music_stop=("t6", 3, -0.08), gaps={"t6": 0.55},
            sfx=[("recap", 0, 0.0, "sting", 0.26), ("hook", 0, 0.0, "fire", 0.34), ("hook", 1, "punch", "heart", 0.42),
                 ("t1", 0, 0.0, "whoosh_low", 0.18), ("t2", 0, 0.0, "mare", 0.24), ("t2", 3, "punch", "boom", 0.26),
                 ("t3", 2, 0.0, "whoosh_low", 0.20), ("t3", 4, "punch", "boom", 0.32),
                 ("t4", 0, 0.0, "penna", 0.42), ("t4", 1, 0.3, "penna", 0.36), ("t5", 3, 0.0, "impact", 0.34),
                 ("t6", 2, 0.0, "page", 0.28), ("t6", 4, "punch", "boom", 0.52),
                 ("t7", 0, 0.0, "fire", 0.34), ("t7", 2, "punch", "swell_dark", 0.28),
                 ("cta", 0, 0.0, "heart", 0.36), ("cta", 5, "punch", "boom", 0.55),
                 ("outro", 0, 0.0, "sting", 0.24), ("outro", 1, -0.04, "click", 0.22)])


def scene(key, u, ctx):
    pass
