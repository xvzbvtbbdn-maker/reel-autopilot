"""«Il prigioniero del Castello d'If» · Puntata 5 «La mappa» (2/1/2027 18:30). Testo: lines_if.IF05. Punti in P misurati sui disegni di
Gemini (756x1344, senza la cornice di carta)."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from if_common import at, g, outro_shots, pic, ring, spec  # noqa: E402,F401
from lines_if import EPS, caps  # noqa: E402

PICS = {"pugni": pic("ep04_s9_pugni"), "mappa": pic("ep05_s1_mappa"), "lezione": pic("ep05_s2_lezione"), "ombra": pic("ep05_s3_ombra"),
        "caduta": pic("ep05_s4_caduta"), "pietra": pic("ep05_s5_nascondiglio"), "cardinale": pic("ep05_s6_cardinale"),
        "mani": pic("ep05_s7_mani"), "guardie": pic("ep05_s8_guardie"), "sacco": pic("ep05_s9_sacco")}
P = dict(vecchio=g(400, 390), isola=g(370, 620), monte=g(360, 565), croce=g(460, 682), sbarre=g(500, 215), disegni=g(400, 560), dito=g(420, 480),
         carbone=g(440, 640), ombra=g(380, 330), testa=g(380, 230), libro=g(420, 640), viso=g(290, 440), petto=g(440, 720), buca=g(400, 540),
         rotolo=g(435, 670), rosso=g(380, 400), grotta=g(450, 320), oro=g(430, 690), mani=g(385, 540), porta=g(420, 480), facce=g(430, 400),
         tela=g(385, 700), sacco=g(275, 430), buco=g(620, 330))

SHOTS = {
    "recap": [(0, "pugni", at(*P["vecchio"], 1.30, 620), at(*P["vecchio"], 1.38, 620), {"desat0": 0.90, "desat": 0.90}),
              (1, None, at(0.50, 0.50, 1.15, 900), at(0.50, 0.50, 1.22, 900), {"desat0": 0.90, "desat": 0.90})],
    # first frame: the map with the burnt edges in his hands; on the second half the bars of the window behind it
    "hook": [(0, "mappa", at(*P["isola"], 1.25, 690), at(*P["isola"], 1.42, 690)),
             (1, None, at(*P["sbarre"], 1.62, 640), at(*P["sbarre"], 1.85, 640))],
    "t1": [(0, "lezione", (0.50, 0.46, 1.04), at(*P["disegni"], 1.14, 760)),
           (2, None, at(*P["dito"], 1.60, 690), at(*P["dito"], 1.72, 690)),
           (4, None, at(*P["carbone"], 1.42, 740), at(*P["carbone"], 1.30, 740))],
    "t2": [(0, "ombra", at(*P["libro"], 1.62, 700), at(*P["libro"], 1.50, 700)),
           (1, None, at(*P["ombra"], 1.10, 640), at(*P["ombra"], 1.18, 640)),
           (2, None, at(*P["testa"], 1.70, 640), at(*P["testa"], 1.95, 640))],
    "t3": [(0, "caduta", (0.50, 0.46, 1.04), at(*P["viso"], 1.14, 640)),
           (2, None, at(*P["petto"], 1.60, 720), at(*P["petto"], 1.70, 720)),
           (3, None, at(*P["viso"], 1.85, 660), at(*P["viso"], 2.05, 660))],
    "t4": [(0, "pietra", (0.50, 0.46, 1.06), at(*P["buca"], 1.16, 680)),
           (1, None, at(*P["rotolo"], 1.70, 700), at(*P["rotolo"], 1.85, 700)),
           (2, "mappa", at(*P["isola"], 1.55, 700), at(*P["isola"], 1.75, 700))],
    "t5": [(0, "cardinale", (0.50, 0.46, 1.04), at(*P["rosso"], 1.14, 640)),
           (1, None, at(*P["oro"], 1.70, 740), at(*P["oro"], 1.85, 740)),
           (2, None, at(*P["grotta"], 1.45, 640), at(*P["grotta"], 1.38, 640)),
           (3, "mappa", at(*P["monte"], 1.75, 680), at(*P["monte"], 1.90, 680)),
           (4, None, at(*P["croce"], 2.30, 680), at(*P["croce"], 2.70, 680))],
    "t6": [(0, "caduta", at(*P["viso"], 1.60, 640), at(*P["viso"], 1.70, 640)),
           (1, "mani", at(*P["mani"], 1.12, 720), at(*P["mani"], 1.20, 720)),
           (3, None, at(*P["mani"], 1.62, 720), at(*P["mani"], 1.46, 720), {"desat": 0.35, "dim": 0.20})],
    "t7": [(0, "guardie", (0.50, 0.46, 1.04), at(*P["porta"], 1.14, 640)),
           (1, None, at(*P["tela"], 1.62, 700), at(*P["tela"], 1.74, 700)),
           (3, None, at(*P["facce"], 1.50, 640), at(*P["facce"], 1.68, 640))],
    "cta": [(0, "sacco", (0.50, 0.46, 1.04), (0.50, 0.46, 1.08)),
            (2, None, at(*P["sacco"], 1.70, 640), at(*P["sacco"], 1.82, 640)),
            (3, None, at(*P["buco"], 1.80, 640), at(*P["buco"], 1.95, 640)),
            (4, None, at(*P["sacco"], 1.55, 640), at(*P["sacco"], 1.95, 640), {"desat": 0.25})],
    "outro": outro_shots(at(*P["sacco"], 1.20, 620), 6),
}

SPEC = spec(5, EPS[5], caps(5), "if05_mappa", set=PICS["mappa"], pics=PICS, shots=SHOTS,
            heartbeat_at=("cta", 2, 0.0), music_stop=("t6", 3, -0.08), gaps={"t6": 1.00},
            sfx=[("recap", 0, 0.0, "sting", 0.26), ("hook", 0, 0.0, "pergamena", 0.42), ("hook", 1, "punch", "heart", 0.40),
                 ("t1", 0, 0.0, "whoosh_low", 0.18), ("t1", 2, 0.0, "graffio", 0.22), ("t2", 1, 0.0, "swell_dark", 0.22),
                 ("t3", 0, 0.35, "paglia", 0.44), ("t4", 0, 0.0, "pietra", 0.40), ("t4", 1, 0.0, "pergamena", 0.36), ("t4", 2, "punch", "boom", 0.36),
                 ("t5", 0, 0.0, "whoosh_low", 0.20), ("t5", 1, 0.0, "coins", 0.24), ("t5", 4, "punch", "boom", 0.46),
                 ("t7", 0, -0.92, "stivali_brevi", 0.46), ("t7", 1, 0.0, "tela", 0.36),
                 ("cta", 0, 0.0, "heart", 0.34), ("cta", 4, "punch", "boom", 0.50),
                 ("outro", 0, 0.0, "sting", 0.24), ("outro", 1, -0.04, "click", 0.22)])


def scene(key, u, ctx):
    pass
