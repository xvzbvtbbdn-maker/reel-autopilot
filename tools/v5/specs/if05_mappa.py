"""«Il prigioniero del Castello d'If» · Puntata 5 «La mappa» (2/1/2027 18:30). Testo: lines_if.IF05. I punti in P sono provvisori finché
non arrivano i disegni (R25): si misurano su 756x1344 e si controllano con anteprima.py."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from if_common import at, g, outro_shots, pic, ring, spec  # noqa: E402,F401
from lines_if import EPS, caps  # noqa: E402

PICS = {"pugni": pic("ep04_s9_pugni"), "mappa": pic("ep05_s1_mappa"), "lezione": pic("ep05_s2_lezione"), "ombra": pic("ep05_s3_ombra"),
        "caduta": pic("ep05_s4_caduta"), "pietra": pic("ep05_s5_nascondiglio"), "cardinale": pic("ep05_s6_cardinale"),
        "mani": pic("ep05_s7_mani"), "guardie": pic("ep05_s8_guardie"), "sacco": pic("ep05_s9_sacco")}
P = dict(vecchio=g(380, 300), isola=g(378, 480), croce=g(420, 500), disegni=g(378, 560), dito=g(330, 480), ombra=g(400, 420), libro=g(330, 700),
         viso=g(380, 420), petto=g(380, 600), buca=g(378, 560), rotolo=g(378, 600), rosso=g(380, 340), oro=g(400, 640), mani=g(378, 540),
         porta=g(378, 400), tela=g(378, 600), sacco=g(340, 560), buco=g(600, 480))

SHOTS = {
    "recap": [(0, "pugni", at(*P["vecchio"], 1.30, 620), at(*P["vecchio"], 1.38, 620), {"desat0": 0.90, "desat": 0.90}),
              (1, None, at(0.50, 0.50, 1.15, 900), at(0.50, 0.50, 1.22, 900), {"desat0": 0.90, "desat": 0.90})],
    # first frame: the map with the burnt edges in his hands; on the second half the bars behind it
    "hook": [(0, "mappa", at(*P["isola"], 1.40, 700), at(*P["isola"], 1.55, 700)),
             (1, None, at(*P["isola"], 1.10, 760), (0.50, 0.46, 1.02))],
    "t1": [(0, "lezione", (0.50, 0.46, 1.04), at(*P["disegni"], 1.14, 760)),
           (2, None, at(*P["dito"], 1.60, 700), at(*P["dito"], 1.72, 700)),
           (4, None, at(*P["disegni"], 1.35, 760), at(*P["disegni"], 1.25, 760))],
    "t2": [(0, "ombra", at(*P["libro"], 1.50, 800), at(*P["libro"], 1.40, 800)),
           (1, None, at(*P["ombra"], 1.10, 640), at(*P["ombra"], 1.18, 640)),
           (2, None, at(*P["ombra"], 1.55, 640), at(*P["ombra"], 1.75, 640))],
    "t3": [(0, "caduta", (0.50, 0.46, 1.04), at(*P["viso"], 1.14, 640)),
           (2, None, at(*P["petto"], 1.60, 740), at(*P["petto"], 1.70, 740)),
           (3, None, at(*P["viso"], 1.85, 660), at(*P["viso"], 2.05, 660))],
    "t4": [(0, "pietra", (0.50, 0.46, 1.06), at(*P["buca"], 1.16, 720)),
           (1, None, at(*P["rotolo"], 1.65, 740), at(*P["rotolo"], 1.80, 740)),
           (2, "mappa", at(*P["isola"], 1.60, 700), at(*P["isola"], 1.80, 700))],
    "t5": [(0, "cardinale", (0.50, 0.46, 1.04), at(*P["rosso"], 1.14, 620)),
           (1, None, at(*P["oro"], 1.70, 760), at(*P["oro"], 1.85, 760)),
           (2, None, at(*P["rosso"], 1.45, 640), at(*P["rosso"], 1.38, 640)),
           (3, "mappa", at(*P["isola"], 1.75, 700), at(*P["isola"], 1.90, 700)),
           (4, None, at(*P["croce"], 2.40, 700), at(*P["croce"], 2.80, 700))],
    "t6": [(0, "caduta", at(*P["viso"], 1.60, 640), at(*P["viso"], 1.70, 640)),
           (1, "mani", at(*P["mani"], 1.15, 720), at(*P["mani"], 1.22, 720)),
           (3, None, at(*P["mani"], 1.60, 720), at(*P["mani"], 1.45, 720), {"desat": 0.35, "dim": 0.20})],
    "t7": [(0, "guardie", (0.50, 0.46, 1.04), at(*P["porta"], 1.14, 640)),
           (1, None, at(*P["tela"], 1.60, 760), at(*P["tela"], 1.72, 760)),
           (3, None, at(*P["porta"], 1.35, 640), at(*P["porta"], 1.50, 640))],
    "cta": [(0, "sacco", (0.50, 0.46, 1.04), (0.50, 0.46, 1.08)),
            (2, None, at(*P["sacco"], 1.70, 720), at(*P["sacco"], 1.82, 720)),
            (3, None, at(*P["buco"], 1.80, 680), at(*P["buco"], 1.95, 680)),
            (4, None, at(*P["sacco"], 1.40, 720), at(*P["sacco"], 1.65, 720), {"desat": 0.25})],
    "outro": outro_shots(at(*P["sacco"], 1.20, 620), 6),
}

SPEC = spec(5, EPS[5], caps(5), "if05_mappa", set=PICS["mappa"], pics=PICS, shots=SHOTS,
            heartbeat_at=("cta", 2, 0.0), music_stop=("t6", 3, -0.08), gaps={"t6": 1.00},
            sfx=[("recap", 0, 0.0, "sting", 0.26), ("hook", 0, 0.0, "pergamena", 0.42), ("hook", 1, "punch", "heart", 0.40),
                 ("t1", 0, 0.0, "whoosh_low", 0.18), ("t1", 2, 0.0, "graffio", 0.22), ("t2", 1, 0.0, "swell_dark", 0.22),
                 ("t3", 0, 0.35, "paglia", 0.44), ("t4", 0, 0.0, "pietra", 0.40), ("t4", 1, 0.0, "pergamena", 0.36), ("t4", 2, "punch", "boom", 0.36),
                 ("t5", 0, 0.0, "whoosh_low", 0.20), ("t5", 1, 0.0, "coins", 0.24), ("t5", 4, "punch", "boom", 0.46),
                 ("t7", 0, 0.0, "stivali", 0.40), ("t7", 1, 0.0, "tela", 0.36),
                 ("cta", 0, 0.0, "heart", 0.34), ("cta", 4, "punch", "boom", 0.50),
                 ("outro", 0, 0.0, "sting", 0.24), ("outro", 1, -0.04, "click", 0.22)])


def scene(key, u, ctx):
    pass
