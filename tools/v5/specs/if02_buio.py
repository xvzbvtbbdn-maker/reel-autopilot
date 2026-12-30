"""«Il prigioniero del Castello d'If» · Puntata 2 «Quattordici anni nel buio» (1/1/2027 18:30). Testo: lines_if.IF02."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from if_common import at, g, outro_shots, pic, ring, spec  # noqa: E402,F401
from lines_if import EPS, caps  # noqa: E402

PICS = {"barca": pic("ep01_s9_barca_if"), "portone": pic("ep02_s1_portone"), "tacche": pic("ep02_s2_tacche"),
        "riflesso": pic("ep02_s3_riflesso_pozzanghera"), "finestra": pic("ep02_s4_finestra_tempesta"),
        "cella": pic("ep02_s5_cella_buio"), "mano": pic("ep02_s6_mano_muro"), "polvere": pic("ep02_s7_polvere_pietra"),
        "pietra": pic("ep02_s8_vibrazione_muro"), "ferma": pic("ep02_s9_esitazione")}
P = dict(forte=g(421, 353), catene=g(367, 951), luce=g(378, 531), segni=g(262, 340), punta=g(312, 436), fila=g(330, 300), viso=g(374, 422),
         occhi=g(374, 455), finestra=g(368, 449), luna=g(442, 332), candela=g(464, 640), sbarre=g(224, 259), letto=g(482, 816),
         mano=g(297, 395), dita=g(380, 330), crepa=g(397, 354), filo=g(370, 531), pietra=g(362, 504), bordo=g(560, 470), palmo=g(394, 450))

SHOTS = {
    "recap": [(0, "barca", at(*P["forte"], 1.15, 600), at(*P["forte"], 1.20, 600), {"desat0": 0.90, "desat": 0.90}),
              (1, None, at(*P["forte"], 1.45, 620), at(*P["forte"], 1.55, 620), {"desat0": 0.90, "desat": 0.90})],
    # first frame: the marks scratched on the wall, and the hand that adds one more
    "hook": [(0, "tacche", at(*P["segni"], 1.35, 640), at(*P["segni"], 1.45, 640)),
             (1, None, at(*P["punta"], 1.95, 700), at(*P["punta"], 2.20, 700))],
    "t1": [(0, "portone", (0.50, 0.46, 1.04), at(*P["luce"], 1.18, 720)),
           (1, None, at(*P["luce"], 1.55, 720), at(*P["luce"], 1.75, 720)),
           (2, None, at(*P["luce"], 1.05, 720), at(*P["luce"], 1.00, 720), {"dim": 0.30})],
    "t2": [(0, "cella", at(*P["sbarre"], 1.55, 640), at(*P["sbarre"], 1.45, 640)),
           (1, "tacche", at(*P["fila"], 1.60, 640), at(*P["segni"], 1.60, 640)),
           (2, None, at(*P["punta"], 1.60, 700), at(*P["punta"], 1.68, 700)),
           (3, "cella", (0.50, 0.46, 1.10), (0.50, 0.46, 1.06)),
           (4, None, (0.50, 0.46, 1.04), (0.50, 0.46, 1.00), {"dim": 0.25})],
    "t3": [(0, "riflesso", (0.50, 0.46, 1.04), at(*P["viso"], 1.14, 640)),
           (2, None, at(*P["viso"], 1.50, 640), at(*P["viso"], 1.60, 640)),
           (3, None, at(*P["occhi"], 1.95, 660), at(*P["occhi"], 2.05, 660)),
           (4, None, at(*P["occhi"], 2.25, 670), at(*P["occhi"], 2.55, 670))],
    "t4": [(0, "finestra", (0.50, 0.46, 1.04), at(*P["finestra"], 1.16, 640)),
           (1, None, at(*P["luna"], 1.70, 560), at(*P["finestra"], 1.70, 640)),
           (2, None, at(*P["candela"], 1.75, 760), at(*P["candela"], 1.90, 760))],
    "t5": [(0, "cella", at(*P["letto"], 1.30, 860), at(*P["letto"], 1.40, 860), {"dim0": 0.10, "dim": 0.30}),
           (1, "mano", at(*P["mano"], 1.12, 640), at(*P["mano"], 1.24, 660)),
           (2, None, at(*P["dita"], 1.90, 660), at(*P["dita"], 2.15, 660))],
    "t6": [(0, "polvere", at(*P["crepa"], 1.20, 640), at(*P["crepa"], 1.26, 640)),
           (1, None, at(*P["crepa"], 1.55, 640), at(*P["crepa"], 1.62, 640)),
           (2, None, at(*P["crepa"], 1.95, 640), at(*P["crepa"], 2.05, 640)),
           (3, None, at(*P["crepa"], 1.75, 520), at(*P["filo"], 1.75, 760))],
    "t7": [(0, "pietra", (0.50, 0.46, 1.04), at(*P["pietra"], 1.14, 700)),
           (2, None, at(*P["bordo"], 1.90, 700), at(*P["bordo"], 2.05, 700)),
           (3, None, at(*P["pietra"], 1.35, 700), at(*P["pietra"], 1.55, 700))],
    "cta": [(0, "ferma", (0.50, 0.46, 1.04), at(*P["palmo"], 1.14, 680)),
            (1, None, at(*P["palmo"], 1.35, 680), at(*P["palmo"], 1.42, 680)),
            (3, None, at(*P["palmo"], 1.65, 680), at(*P["palmo"], 1.80, 680)),
            (4, None, at(*P["palmo"], 1.95, 680), at(*P["palmo"], 2.05, 680), {"desat": 0.25})],
    "outro": outro_shots(at(*P["palmo"], 1.30, 480), 3),
}

SPEC = spec(2, EPS[2], caps(2), "if02_buio", set=PICS["tacche"], pics=PICS, shots=SHOTS,
            heartbeat_at=("t7", 2, 0.0), music_stop=("t5", 0, -0.08),
            sfx=[("recap", 0, 0.0, "sting", 0.28), ("hook", 0, 0.05, "graffio", 0.36), ("hook", 1, "punch", "heart", 0.42),
                 ("t1", 0, 0.0, "lock", 0.36), ("t1", 0, 0.9, "pugni", 0.34), ("t1", 2, "punch", "boom", 0.28),
                 ("t2", 1, 0.0, "graffio", 0.32), ("t2", 4, "punch", "swell_dark", 0.24),
                 ("t3", 0, 0.0, "rain", 0.26), ("t3", 4, "punch", "boom", 0.40),
                 ("t4", 0, 0.0, "mare", 0.32), ("t4", 0, 0.2, "wind", 0.20),
                 ("t5", 2, "punch", "heart", 0.36),
                 ("t6", 0, 0.0, "colpo_lontano", 0.62), ("t6", 1, 0.0, "colpo_lontano", 0.62), ("t6", 2, 0.55, "colpo_lontano", 0.55),
                 ("t6", 3, 0.10, "sabbia", 0.34),
                 ("t7", 2, 0.0, "pietra", 0.46), ("t7", 3, "punch", "boom", 0.36),
                 ("cta", 0, 0.0, "colpi3_lontani", 0.42), ("cta", 4, "punch", "boom", 0.50),
                 ("outro", 0, 0.0, "sting", 0.24), ("outro", 1, -0.04, "click", 0.22)])


def scene(key, u, ctx):
    pass
