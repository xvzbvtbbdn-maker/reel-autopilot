"""«Il prigioniero del Castello d'If» · Puntata 7 «Montecristo» (3/1/2027 13:00). Testo: lines_if.IF07. Punti in P misurati sui disegni di
Gemini (756x1344, senza la cornice di carta). Ritocchi (coltello, palla al centro, linea sulla mappa): contenuti/castello_if/ritocchi/ritocchi7.py."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from if_common import at, g, outro_shots, pic, ring, spec  # noqa: E402,F401
from lines_if import EPS, caps  # noqa: E402

PICS = {"acqua": pic("ep06_s9_sottacqua"), "corda": pic("ep07_s1_corda"), "palla": pic("ep07_s1_palla"), "lampo": pic("ep07_s2_lampo"), "barca": pic("ep07_s3_barca"),
        "sole": pic("ep07_s4_sole"), "isola": pic("ep07_s5_isola"), "rocce": pic("ep07_s6_rocce"), "masso": pic("ep07_s7_masso"),
        "forziere": pic("ep07_s8_forziere"), "tesoro": pic("ep07_s9_tesoro")}
P = dict(lama6=g(475, 400), sfera=g(378, 590), sfera2=g(378, 585), lama=g(290, 480), taglio=g(330, 500), nodo=g(378, 565), lampo=g(275, 180), castello=g(430, 330),
         volti=g(420, 300), terzo=g(500, 372), barca=g(400, 330), mano=g(450, 360), sole=g(440, 310), isola=g(370, 380), cime=g(340, 330), parapetto=g(380, 940),
         mappa=g(372, 850), tutto=g(372, 620), croce=g(385, 895), masso=g(530, 370), grotta=g(265, 380), manico=g(410, 800), lucchetto=g(445, 545),
         forziere=g(330, 430), coperchio=g(300, 350), oro=g(380, 730))

SHOTS = {
    "recap": [(0, "acqua", at(*P["lama6"], 1.15, 680), at(*P["lama6"], 1.22, 680), {"desat0": 0.90, "desat": 0.90}),
              (1, None, at(*P["lama6"], 1.45, 680), at(*P["lama6"], 1.55, 680), {"desat0": 0.90, "desat": 0.90})],
    # first frame: his feet and the iron ball under them, in the dark water
    "hook": [(0, "palla", at(*P["sfera"], 1.42, 900), at(*P["sfera"], 1.52, 900)),
             (1, None, at(*P["sfera2"], 1.95, 760), at(*P["sfera2"], 2.15, 760)),
             (2, "corda", at(*P["taglio"], 1.30, 700), at(*P["taglio"], 1.55, 700), {"desat": 0.25})],
    "t1": [(0, "corda", at(*P["lama"], 2.00, 660), at(*P["lama"], 1.88, 660)),
           (1, None, at(*P["nodo"], 1.80, 700), at(*P["nodo"], 2.00, 700)),
           (2, "lampo", at(*P["lampo"], 2.60, 640), at(*P["lampo"], 2.10, 640), {"dim0": 0.40, "dim": 0.10}),
           (3, None, (0.50, 0.46, 1.18), (0.50, 0.46, 1.04))],
    "t2": [(0, "lampo", at(*P["castello"], 1.75, 640), at(*P["castello"], 1.50, 640)),
           (1, "barca", (0.50, 0.46, 1.04), at(*P["barca"], 1.14, 640)),
           (2, None, at(*P["volti"], 1.70, 640), at(*P["volti"], 1.82, 640)),
           (3, None, at(*P["terzo"], 2.45, 640), at(*P["terzo"], 2.75, 640))],
    "t3": [(0, "sole", (0.50, 0.46, 1.04), at(*P["mano"], 1.14, 640)),
           (1, None, at(*P["mano"], 1.45, 640), at(*P["mano"], 1.55, 640)),
           (2, None, at(*P["sole"], 2.05, 640), at(*P["sole"], 2.50, 640))],
    "t4": [(0, "isola", (0.50, 0.46, 1.04), at(*P["isola"], 1.14, 640)),
           (1, None, at(*P["parapetto"], 1.55, 780), at(*P["parapetto"], 1.45, 780)),
           (3, None, at(*P["cime"], 1.75, 640), at(*P["cime"], 2.10, 640))],
    "t5": [(0, "rocce", at(*P["mappa"], 1.36, 800), at(*P["mappa"], 1.30, 800)),
           (1, None, at(*P["tutto"], 1.12, 800), at(*P["tutto"], 1.06, 800)),
           (2, None, at(*P["croce"], 2.10, 700), at(*P["croce"], 2.35, 700)),
           (3, "masso", at(*P["masso"], 1.50, 700), at(*P["masso"], 1.72, 700))],
    "t6": [(0, "masso", (0.50, 0.46, 1.04), (0.50, 0.46, 1.10)),
           (1, None, at(*P["grotta"], 1.80, 640), at(*P["grotta"], 2.05, 640)),
           (2, "forziere", at(*P["manico"], 2.20, 760), at(*P["manico"], 2.10, 760), {"dim0": 0.10, "dim": 0.10}),
           (3, None, at(*P["lucchetto"], 2.10, 700), at(*P["lucchetto"], 2.35, 700))],
    "cta": [(0, "forziere", at(*P["forziere"], 1.30, 660), at(*P["forziere"], 1.22, 660)),
            (1, None, at(*P["lucchetto"], 1.80, 700), at(*P["lucchetto"], 1.95, 700)),
            (2, "tesoro", at(*P["coperchio"], 1.65, 660), at(*P["coperchio"], 1.50, 660), {"dim0": 0.30, "dim": 0.0}),
            (3, None, (0.50, 0.46, 1.12), (0.50, 0.46, 1.04)),
            (4, None, at(*P["oro"], 1.60, 740), at(*P["oro"], 1.72, 740)),
            (5, None, at(*P["oro"], 1.95, 740), at(*P["oro"], 2.30, 740), {"desat": 0.20})],
    "outro": outro_shots(at(*P["oro"], 1.18, 1180), 8),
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
