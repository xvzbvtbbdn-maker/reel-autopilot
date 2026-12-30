"""«Il prigioniero del Castello d'If» · Puntata 9 «L'anello» (3/1/2027 23:30). Testo: lines_if.IF09. I punti in P sono provvisori finché
non arrivano i disegni (R25): si misurano su 756x1344 e si controllano con anteprima.py."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from if_common import at, g, outro_shots, pic, ring, spec  # noqa: E402,F401
from lines_if import EPS, caps  # noqa: E402

PICS = {"riconosce": pic("ep08_s9_riconosce"), "buste": pic("ep09_s1_tre_buste"), "lettere": pic("ep09_s2_lettere"),
        "cassaforte": pic("ep09_s3_cassaforte"), "tribunale": pic("ep09_s4_tribunale"), "medaglie": pic("ep09_s5_medaglie"),
        "ombre": pic("ep09_s6_ombre"), "porto": pic("ep09_s7_porto"), "anello": pic("ep09_s8_anello"), "nave": pic("ep09_s9_nave")}
P = dict(occhi=g(378, 420), buste=g(378, 560), terza=g(500, 560), nastro=g(378, 560), banca=g(378, 380), vuota=g(500, 480), giudice=g(378, 400),
         foglio=g(378, 640), generale=g(378, 340), terra=g(378, 720), finestra=g(378, 380), mani=g(378, 560), porto=g(378, 360), castello=g(560, 330),
         anello=g(378, 560), viso=g(378, 300), prua=g(378, 360), timone=g(378, 640))

SHOTS = {
    "recap": [(0, "riconosce", at(*P["occhi"], 1.15, 660), at(*P["occhi"], 1.22, 660), {"desat0": 0.90, "desat": 0.90}),
              (1, None, at(*P["occhi"], 1.55, 660), at(*P["occhi"], 1.65, 660), {"desat0": 0.90, "desat": 0.90})],
    # first frame: the gloved hand lays the third of three black-sealed envelopes
    "hook": [(0, "buste", at(*P["buste"], 1.25, 700), at(*P["buste"], 1.36, 700)),
             (1, None, at(*P["terza"], 1.80, 700), at(*P["terza"], 2.05, 700))],
    "t1": [(0, "lettere", (0.50, 0.46, 1.04), at(*P["nastro"], 1.16, 720)),
           (1, None, at(*P["nastro"], 1.60, 720), at(*P["nastro"], 1.72, 720)),
           (2, "buste", at(*P["buste"], 1.50, 700), at(*P["buste"], 1.62, 700))],
    "t2": [(0, "cassaforte", (0.50, 0.46, 1.04), at(*P["banca"], 1.12, 640)),
           (1, None, at(*P["banca"], 1.55, 640), at(*P["banca"], 1.66, 640)),
           (3, None, at(*P["vuota"], 1.80, 680), at(*P["vuota"], 2.05, 680))],
    "t3": [(0, "tribunale", (0.50, 0.46, 1.04), at(*P["giudice"], 1.12, 640)),
           (2, None, at(*P["foglio"], 1.60, 760), at(*P["foglio"], 1.72, 760)),
           (3, None, at(*P["giudice"], 1.65, 640), at(*P["giudice"], 1.95, 640))],
    "t4": [(0, "medaglie", (0.50, 0.46, 1.04), at(*P["generale"], 1.12, 620)),
           (1, None, at(*P["terra"], 1.60, 820), at(*P["terra"], 1.72, 820)),
           (3, None, at(*P["generale"], 1.75, 640), at(*P["generale"], 2.00, 640), {"desat": 0.25})],
    "t5": [(0, "ombre", (0.50, 0.46, 1.04), (0.50, 0.46, 1.10)),
           (2, None, at(*P["finestra"], 1.35, 640), at(*P["finestra"], 1.45, 640)),
           (3, None, at(*P["mani"], 1.75, 720), at(*P["mani"], 2.00, 720), {"desat": 0.30})],
    "t6": [(0, "porto", (0.50, 0.46, 1.04), at(*P["porto"], 1.12, 620)),
           (1, None, at(*P["porto"], 1.45, 640), at(*P["porto"], 1.55, 640)),
           (2, None, at(*P["castello"], 1.90, 620), at(*P["castello"], 2.10, 620))],
    "t7": [(0, "anello", at(*P["viso"], 1.50, 560), at(*P["viso"], 1.42, 560)),
           (2, None, at(*P["anello"], 1.20, 760), at(*P["anello"], 1.28, 760)),
           (3, None, at(*P["anello"], 2.10, 720), at(*P["anello"], 2.50, 720))],
    "cta": [(0, "nave", at(*P["timone"], 1.50, 800), at(*P["timone"], 1.40, 800)),
            (1, None, (0.50, 0.46, 1.08), (0.50, 0.46, 1.02)),
            (3, None, at(*P["prua"], 1.35, 620), at(*P["prua"], 1.60, 620))],
    "outro": outro_shots((0.50, 0.46, 1.06), 0, fine=True),
}

SPEC = spec(9, EPS[9], caps(9), "if09_anello", set=PICS["buste"], pics=PICS, shots=SHOTS,
            heartbeat_at=None, music_stop=("t7", 3, -0.08),
            sfx=[("recap", 0, 0.0, "sting", 0.26), ("hook", 0, 0.0, "sigillo", 0.60), ("hook", 1, "punch", "heart", 0.42),
                 ("t1", 0, 0.0, "pergamena", 0.32), ("t1", 2, "punch", "sigillo", 0.50), ("t2", 0, 0.0, "cassaforte", 0.44), ("t2", 3, "punch", "boom", 0.34),
                 ("t3", 0, 0.0, "tribunale", 0.44), ("t3", 3, "punch", "boom", 0.36), ("t4", 0, 0.0, "page", 0.34), ("t4", 1, 0.0, "coins", 0.24),
                 ("t4", 3, "punch", "boom", 0.36), ("t5", 3, "punch", "lock", 0.34), ("t6", 0, 0.0, "mare", 0.32),
                 ("t7", 3, 0.0, "bell", 0.40), ("cta", 0, 0.0, "vela", 0.44), ("cta", 1, 0.0, "mare", 0.26), ("cta", 3, "punch", "swell_dark", 0.24),
                 ("outro", 0, 0.0, "sting", 0.20), ("outro", 1, -0.04, "click", 0.22)])


def scene(key, u, ctx):
    pass
