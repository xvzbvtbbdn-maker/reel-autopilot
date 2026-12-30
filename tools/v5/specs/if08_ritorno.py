"""«Il prigioniero del Castello d'If» · Puntata 8 «Il ritorno» (3/1/2027 18:30). Testo: lines_if.IF08. I punti in P sono provvisori finché
non arrivano i disegni (R25): si misurano su 756x1344 e si controllano con anteprima.py."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from if_common import at, g, outro_shots, pic, ring, spec  # noqa: E402,F401
from lines_if import EPS, caps  # noqa: E402

PICS = {"tesoro": pic("ep07_s9_tesoro"), "stretta": pic("ep08_s1_stretta"), "specchio": pic("ep08_s2_specchio"),
        "banchiere": pic("ep08_s3_banchiere"), "procuratore": pic("ep08_s4_procuratore"), "generale": pic("ep08_s5_generale"),
        "volta": pic("ep08_s6_si_volta"), "ridono": pic("ep08_s7_ridono"), "ventaglio": pic("ep08_s8_ventaglio"),
        "riconosce": pic("ep08_s9_riconosce")}
P = dict(oro=g(378, 600), mani=g(378, 520), viso=g(378, 380), sorriso=g(378, 450), banca=g(378, 330), giudice=g(378, 330), generale=g(330, 320),
         medaglie=g(330, 560), lei=g(378, 360), croce=g(378, 560), tre=g(378, 380), ventaglio=g(378, 620), occhi=g(378, 420), labbra=g(378, 560))

SHOTS = {
    "recap": [(0, "tesoro", at(*P["oro"], 1.15, 700), at(*P["oro"], 1.22, 700), {"desat0": 0.90, "desat": 0.90}),
              (1, None, at(*P["oro"], 1.40, 700), at(*P["oro"], 1.50, 700), {"desat0": 0.90, "desat": 0.90})],
    # first frame: the two hands, white glove and gold braid
    "hook": [(0, "stretta", at(*P["mani"], 1.45, 700), at(*P["mani"], 1.58, 700)),
             (1, None, at(*P["mani"], 1.10, 700), (0.50, 0.46, 1.02))],
    "t1": [(0, "specchio", (0.50, 0.46, 1.04), at(*P["viso"], 1.12, 620)),
           (2, None, at(*P["sorriso"], 1.90, 680), at(*P["sorriso"], 2.05, 680)),
           (4, None, at(*P["viso"], 1.45, 640), at(*P["viso"], 1.70, 640))],
    "t2": [(0, "stretta", (0.50, 0.40, 1.20), (0.50, 0.40, 1.30), {"dim": 0.15}),
           (3, "banchiere", at(*P["banca"], 1.12, 620), at(*P["banca"], 1.20, 620)),
           (4, None, at(*P["banca"], 1.70, 640), at(*P["banca"], 1.90, 640))],
    "t3": [(0, "procuratore", (0.50, 0.46, 1.04), at(*P["giudice"], 1.14, 620)),
           (2, None, at(*P["giudice"], 1.45, 640), at(*P["giudice"], 1.55, 640)),
           (3, None, at(*P["giudice"], 1.90, 650), at(*P["giudice"], 2.15, 650))],
    "t4": [(0, "generale", at(*P["generale"], 1.25, 620), at(*P["generale"], 1.32, 620)),
           (1, None, at(*P["medaglie"], 1.75, 700), at(*P["medaglie"], 1.88, 700)),
           (2, None, (0.55, 0.46, 1.16), (0.58, 0.46, 1.24))],
    "t5": [(0, "volta", (0.50, 0.46, 1.04), at(*P["lei"], 1.12, 620)),
           (1, None, at(*P["croce"], 2.10, 700), at(*P["croce"], 2.25, 700)),
           (2, None, at(*P["lei"], 1.70, 640), at(*P["lei"], 2.00, 640))],
    "t6": [(0, "ridono", (0.50, 0.46, 1.04), at(*P["tre"], 1.14, 640)),
           (1, None, at(*P["tre"], 1.45, 640), at(*P["tre"], 1.55, 640)),
           (3, None, at(*P["tre"], 1.80, 640), at(*P["tre"], 1.70, 640), {"desat": 0.35})],
    "t7": [(0, "volta", at(*P["lei"], 1.90, 640), at(*P["lei"], 2.05, 640)),
           (1, "ventaglio", (0.50, 0.46, 1.04), at(*P["ventaglio"], 1.16, 760)),
           (2, "riconosce", at(*P["occhi"], 1.15, 660), at(*P["occhi"], 1.25, 660)),
           (3, None, at(*P["labbra"], 1.90, 700), at(*P["labbra"], 2.15, 700))],
    "cta": [(0, "riconosce", at(*P["occhi"], 1.45, 660), at(*P["occhi"], 1.60, 660)),
            (1, None, at(*P["occhi"], 1.90, 660), at(*P["occhi"], 2.05, 660)),
            (2, "generale", at(*P["generale"], 1.60, 640), at(*P["generale"], 1.95, 640), {"desat": 0.30})],
    "outro": outro_shots(at(*P["generale"], 1.20, 520), 9),
}

SPEC = spec(8, EPS[8], caps(8), "if08_ritorno", set=PICS["stretta"], pics=PICS, shots=SHOTS,
            heartbeat_at=("t7", 0, 0.0), music_stop=("t5", 0, -0.08), gaps={"hook": 0.50, "t1": 0.45, "t3": 0.50, "t4": 0.65, "t5": 0.90, "t6": 0.60, "t7": 0.80, "cta": 0.80},
            sfx=[("recap", 0, 0.0, "oro", 0.26), ("hook", 0, 0.0, "salone", 0.30), ("hook", 1, "punch", "heart", 0.42),
                 ("t1", 0, 0.0, "whoosh_low", 0.18), ("t1", 4, "punch", "boom", 0.32), ("t2", 0, 0.0, "salone", 0.30),
                 ("t3", 3, "punch", "boom", 0.30), ("t4", 0, 0.0, "salone", 0.24), ("t5", 2, "punch", "boom", 0.52),
                 ("t6", 0, 0.0, "salone", 0.32), ("t7", 1, 0.10, "ventaglio", 0.60), ("cta", 2, "punch", "boom", 0.52),
                 ("outro", 0, 0.0, "sting", 0.24), ("outro", 1, -0.04, "click", 0.22)])


def scene(key, u, ctx):
    pass
