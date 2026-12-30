"""«Il prigioniero del Castello d'If» · Puntata 7 «Montecristo» (3/1/2027 13:00). Testo: lines_if.IF07. I punti in P sono provvisori finché
non arrivano i disegni (R25): si misurano su 756x1344 e si controllano con anteprima.py."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from if_common import at, g, outro_shots, pic, ring, spec  # noqa: E402,F401
from lines_if import EPS, caps  # noqa: E402

PICS = {"acqua": pic("ep06_s9_sottacqua"), "corda": pic("ep07_s1_corda"), "lampo": pic("ep07_s2_lampo"), "barca": pic("ep07_s3_barca"),
        "sole": pic("ep07_s4_sole"), "isola": pic("ep07_s5_isola"), "rocce": pic("ep07_s6_rocce"), "masso": pic("ep07_s7_masso"),
        "forziere": pic("ep07_s8_forziere"), "tesoro": pic("ep07_s9_tesoro")}
P = dict(lama=g(378, 520), palla=g(378, 720), nodo=g(378, 500), lampo=g(400, 260), castello=g(420, 420), prua=g(378, 380), fune=g(378, 620),
         sole=g(378, 380), isola=g(378, 420), mappa=g(378, 620), cime=g(378, 330), masso=g(420, 420), buio=g(330, 480), legno=g(378, 560),
         serratura=g(378, 600), oro=g(378, 600))

SHOTS = {
    "recap": [(0, "acqua", at(*P["lama"], 1.15, 680), at(*P["lama"], 1.22, 680), {"desat0": 0.90, "desat": 0.90}),
              (1, None, at(*P["lama"], 1.45, 680), at(*P["lama"], 1.55, 680), {"desat0": 0.90, "desat": 0.90})],
    # first frame: under water, the iron ball pulling down
    "hook": [(0, "corda", (0.50, 0.46, 1.10), (0.50, 0.46, 1.16)),
             (1, None, at(*P["palla"], 1.60, 800), at(*P["palla"], 1.75, 800)),
             (2, None, at(*P["nodo"], 1.90, 700), at(*P["nodo"], 2.20, 700), {"desat": 0.25})],
    "t1": [(0, "corda", at(*P["nodo"], 1.60, 700), at(*P["nodo"], 1.75, 700)),
           (2, "lampo", (0.50, 0.46, 1.16), (0.50, 0.46, 1.04)),
           (3, None, at(*P["lampo"], 1.40, 560), at(*P["lampo"], 1.55, 560))],
    "t2": [(0, "lampo", at(*P["castello"], 1.80, 640), at(*P["castello"], 1.60, 640)),
           (1, "barca", (0.50, 0.46, 1.04), at(*P["prua"], 1.14, 640)),
           (2, None, at(*P["prua"], 1.60, 640), at(*P["prua"], 1.72, 640)),
           (3, None, at(*P["fune"], 1.60, 760), at(*P["fune"], 1.80, 760))],
    "t3": [(0, "sole", (0.50, 0.46, 1.04), at(*P["sole"], 1.14, 620)),
           (1, None, at(*P["sole"], 1.45, 620), at(*P["sole"], 1.55, 620)),
           (2, None, at(*P["sole"], 1.90, 640), at(*P["sole"], 2.15, 640))],
    "t4": [(0, "isola", (0.50, 0.46, 1.04), at(*P["isola"], 1.14, 640)),
           (1, None, at(*P["isola"], 1.40, 640), at(*P["isola"], 1.50, 640)),
           (3, None, at(*P["isola"], 1.80, 640), at(*P["isola"], 2.10, 640))],
    "t5": [(0, "rocce", at(*P["mappa"], 1.60, 760), at(*P["mappa"], 1.48, 760)),
           (1, None, (0.50, 0.46, 1.10), (0.50, 0.46, 1.04)),
           (2, "masso", at(*P["masso"], 1.25, 640), at(*P["masso"], 1.35, 640)),
           (3, None, at(*P["masso"], 1.60, 640), at(*P["masso"], 1.80, 640))],
    "t6": [(0, "masso", (0.50, 0.46, 1.04), (0.50, 0.46, 1.10)),
           (1, None, at(*P["buio"], 1.90, 640), at(*P["buio"], 2.10, 640)),
           (2, "forziere", (0.50, 0.46, 1.04), at(*P["legno"], 1.16, 720)),
           (3, None, at(*P["legno"], 1.70, 720), at(*P["legno"], 1.95, 720))],
    "cta": [(0, "forziere", at(*P["serratura"], 1.45, 740), at(*P["serratura"], 1.55, 740)),
            (1, None, at(*P["serratura"], 2.00, 740), at(*P["serratura"], 2.15, 740)),
            (2, "tesoro", at(*P["oro"], 1.60, 740), at(*P["oro"], 1.40, 740), {"dim0": 0.30, "dim": 0.0}),
            (3, None, (0.50, 0.46, 1.12), (0.50, 0.46, 1.04)),
            (5, None, at(*P["oro"], 1.50, 740), at(*P["oro"], 1.75, 740), {"desat": 0.20})],
    "outro": outro_shots(at(*P["oro"], 1.20, 700), 8),
}

SPEC = spec(7, EPS[7], caps(7), "if07_montecristo", set=PICS["corda"], pics=PICS, shots=SHOTS,
            heartbeat_at=None, music_stop=("t1", 0, -0.08),
            gaps={"hook": 0.60, "t1": 0.70, "t2": 0.60, "t4": 0.50, "t5": 0.50, "t6": 0.70, "cta": 0.80},
            sfx=[("recap", 0, 0.0, "tuffo", 0.34), ("hook", 0, 0.0, "sottacqua", 0.46), ("hook", 2, "punch", "heart", 0.50),
                 ("t1", 0, 0.0, "strappo", 0.50), ("t1", 2, 0.0, "swell_dark", 0.30), ("t1", 3, 0.0, "riemerge", 0.55), ("t1", 3, 0.25, "thunder", 0.36),
                 ("t2", 1, 0.0, "barca", 0.34), ("t3", 0, 0.0, "mare", 0.26), ("t4", 0, 0.0, "barca", 0.30), ("t4", 3, "punch", "boom", 0.40),
                 ("t5", 0, 0.0, "pergamena", 0.38), ("t5", 3, "punch", "swell_dark", 0.26),
                 ("t6", 0, 0.0, "masso", 0.46), ("t6", 3, "punch", "legno", 0.55),
                 ("cta", 1, 0.0, "forziere", 0.46), ("cta", 3, 0.0, "oro", 0.44), ("cta", 5, "punch", "boom", 0.46),
                 ("outro", 0, 0.0, "sting", 0.24), ("outro", 1, -0.04, "click", 0.22)])


def scene(key, u, ctx):
    pass
