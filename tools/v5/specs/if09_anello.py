"""«Il prigioniero del Castello d'If» · Puntata 9 «L'anello» (3/1/2027 23:30). Testo: lines_if.IF09. Punti in P misurati sui disegni di
Gemini (756x1344, senza la cornice di carta). Titolo del giornale: contenuti/castello_if/ritocchi/ritocchi9.py."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from if_common import at, g, outro_shots, pic, ring, spec  # noqa: E402,F401
from lines_if import EPS, caps  # noqa: E402

PICS = {"riconosce": pic("ep08_s9_riconosce"), "buste": pic("ep09_s1_tre_buste"), "lettere": pic("ep09_s2_lettere"),
        "cassaforte": pic("ep09_s3_cassaforte"), "tribunale": pic("ep09_s4_tribunale"), "medaglie": pic("ep09_s5_medaglie"),
        "ombre": pic("ep09_s6_ombre"), "porto": pic("ep09_s7_porto"), "anello": pic("ep09_s8_anello"), "nave": pic("ep09_s9_nave")}
P = dict(occhi=g(383, 430), buste=g(385, 560), sigillo1=g(158, 560), sigillo2=g(400, 560), sigillo3=g(640, 555), terza=g(620, 590), nastro=g(365, 460), banca=g(380, 285),
         cassa=g(420, 480), maniglia=g(640, 570), giudice=g(378, 310), foglio=g(355, 810), folla=g(110, 440), titolo=g(355, 965), generale=g(378, 270),
         terra=g(262, 740), finestra=g(378, 400), oro=g(60, 440), mani=g(378, 690), polso=g(560, 700), muretto=g(500, 780), porto=g(330, 430), castello=g(565, 385),
         viso=g(385, 262), croce=g(420, 505), mano=g(380, 690), anello=g(377, 690), timone=g(378, 900), vele=g(400, 300), sole=g(600, 540))

SHOTS = {
    "recap": [(0, "riconosce", at(*P["occhi"], 1.15, 660), at(*P["occhi"], 1.22, 660), {"desat0": 0.90, "desat": 0.90}),
              (1, None, at(*P["occhi"], 1.60, 660), at(*P["occhi"], 1.72, 660), {"desat0": 0.90, "desat": 0.90})],
    # first frame: three envelopes with a black seal, the gloved hand on the third
    "hook": [(0, "buste", at(*P["buste"], 1.00, 760), at(*P["buste"], 1.10, 760)),
             (1, None, at(*P["terza"], 1.90, 700), at(*P["terza"], 2.20, 700))],
    "t1": [(0, "lettere", (0.50, 0.44, 1.04), at(*P["nastro"], 1.16, 660)),
           (1, "buste", at(*P["sigillo1"], 2.10, 680), at(*P["sigillo2"], 2.10, 680)),
           (2, None, at(*P["sigillo2"], 2.10, 680), at(*P["sigillo3"], 2.10, 680))],
    "t2": [(0, "cassaforte", at(*P["banca"], 1.35, 620), at(*P["banca"], 1.45, 620)),
           (1, None, at(*P["banca"], 2.00, 640), at(*P["banca"], 2.15, 640)),
           (2, None, (0.50, 0.42, 1.20), (0.50, 0.42, 1.03))],
    "t3": [(0, "tribunale", at(*P["giudice"], 1.60, 640), at(*P["giudice"], 1.72, 640)),
           (1, None, (0.50, 0.44, 1.12), (0.50, 0.44, 1.03)),
           (2, None, at(*P["foglio"], 1.80, 720), at(*P["foglio"], 1.95, 720)),
           (3, None, at(*P["giudice"], 2.05, 640), at(*P["giudice"], 2.40, 640))],
    "t4": [(0, "medaglie", at(*P["titolo"], 1.62, 680), at(*P["titolo"], 1.75, 680)),
           (1, None, (0.50, 0.40, 1.06), at(*P["generale"], 1.25, 560)),
           (2, None, at(*P["terra"], 2.60, 800), at(*P["terra"], 2.80, 800)),
           (3, None, at(*P["generale"], 2.30, 640), at(*P["generale"], 2.60, 640), {"desat": 0.25})],
    "t5": [(0, "ombre", at(*P["finestra"], 1.50, 640), at(*P["finestra"], 1.42, 640)),
           (1, None, (0.50, 0.44, 1.10), (0.50, 0.44, 1.05)),
           (2, None, at(*P["oro"], 2.25, 680), at(*P["oro"], 2.40, 680)),
           (3, None, at(*P["mani"], 1.35, 700), at(*P["polso"], 2.10, 700), {"desat": 0.30})],
    "t6": [(0, "porto", at(*P["muretto"], 1.75, 760), at(*P["muretto"], 1.62, 760)),
           (1, None, (0.50, 0.40, 1.12), (0.50, 0.40, 1.04)),
           (2, None, at(*P["castello"], 2.10, 620), at(*P["castello"], 2.45, 620))],
    # her face first; the open hand only when he says it
    "t7": [(0, "anello", at(*P["viso"], 2.30, 600), at(*P["viso"], 2.42, 600)),
           (1, None, at(*P["viso"], 2.60, 640), at(*P["viso"], 2.75, 640)),
           (2, None, (0.50, 0.44, 1.04), at(*P["mano"], 1.22, 800)),
           (3, None, at(*P["anello"], 2.20, 700), at(*P["anello"], 2.80, 700))],
    "cta": [(0, "nave", at(*P["timone"], 1.45, 760), at(*P["timone"], 1.36, 760)),
            (1, None, at(*P["vele"], 1.50, 640), at(*P["vele"], 1.40, 640)),
            (2, None, at(*P["sole"], 1.75, 640), at(*P["sole"], 1.90, 640)),
            (3, None, (0.50, 0.46, 1.14), (0.50, 0.46, 1.02))],
    "outro": outro_shots((0.50, 0.46, 1.06), 0, fine=True),
}

SPEC = spec(9, EPS[9], caps(9), "if09_anello", set=PICS["buste"], pics=PICS, shots=SHOTS,
            heartbeat_at=None, music_stop=("t7", 3, -0.08),
            force={"cta": "if09__cta_p_take3.wav"},               # «ridà» with the stress clearly on the last syllable
            sfx=[("recap", 0, 0.0, "sting", 0.26), ("hook", 0, 0.0, "sigillo", 0.60), ("hook", 1, "punch", "heart", 0.42),
                 ("t1", 0, 0.0, "pergamena", 0.32), ("t1", 2, "punch", "sigillo", 0.50), ("t2", 0, 0.0, "cassaforte", 0.44), ("t2", 3, "punch", "boom", 0.34),
                 ("t3", 0, 0.0, "tribunale", 0.44), ("t3", 3, "punch", "boom", 0.36), ("t4", 0, 0.0, "page", 0.34), ("t4", 1, 0.0, "coins", 0.24),
                 ("t4", 3, "punch", "boom", 0.36), ("t5", 3, "punch", "lock", 0.34), ("t6", 0, 0.0, "mare", 0.32),
                 ("t7", 3, 0.0, "bell", 0.40), ("cta", 0, 0.0, "vela", 0.44), ("cta", 1, 0.0, "mare", 0.26), ("cta", 3, "punch", "swell_dark", 0.24),
                 ("outro", 0, 0.0, "sting", 0.20), ("outro", 1, -0.04, "click", 0.22)])


def scene(key, u, ctx):
    pass
