"""«Il prigioniero del Castello d'If» · Puntata 3 «Il rumore dietro il muro» (1/1/2027 23:30). Testo: lines_if.IF03."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from if_common import at, g, outro_shots, pic, ring, spec  # noqa: E402,F401
from lines_if import EPS, caps  # noqa: E402

PICS = {"ferma": pic("ep02_s9_esitazione"), "colpo": pic("ep03_s1_colpo_pietra"), "scavo": pic("ep03_s2_scavo"),
        "spia": pic("ep03_s3_guardia_spioncino"), "chiusa": pic("ep03_s3_spia_chiusa"), "cede": pic("ep03_s4_pietra_cede"), "abate": pic("ep03_s5_abate_faria"),
        "tunnel": pic("ep03_s6_tunnel"), "parla": pic("ep03_s7_faria_parla"), "penna": pic("ep03_s8_mani_faria"),
        "dito": pic("ep03_s9_sguardo_verita")}
P = dict(palmo=g(394, 450), pugno=g(448, 437), urto=g(310, 450), cucchiaio=g(425, 540), polvere=g(420, 650), spia=g(383, 442), buco=g(342, 328),
         masso=g(382, 500), viso=g(379, 423), lampada=g(251, 340), fondo=g(378, 520), viso7=g(338, 279), mano7=g(430, 570), penna=g(300, 560),
         osso=g(345, 420), tela=g(470, 570), viso9=g(381, 396), dito=g(313, 560))

SHOTS = {
    "recap": [(0, "ferma", at(*P["palmo"], 1.20, 660), at(*P["palmo"], 1.26, 660), {"desat0": 0.90, "desat": 0.90}),
              (1, None, at(*P["palmo"], 1.45, 660), at(*P["palmo"], 1.52, 660), {"desat0": 0.90, "desat": 0.90})],
    # first frame: the fist against the stone
    "hook": [(0, "colpo", at(*P["pugno"], 1.25, 680), at(*P["pugno"], 1.40, 680)),
             (1, None, at(*P["urto"], 2.05, 680), at(*P["urto"], 2.35, 680))],
    "t1": [(0, "scavo", (0.50, 0.46, 1.04), at(*P["cucchiaio"], 1.14, 700)),
           (1, None, at(*P["cucchiaio"], 1.90, 700), at(*P["cucchiaio"], 2.05, 700)),
           (3, None, at(*P["polvere"], 1.60, 740), at(*P["polvere"], 1.75, 760))],
    # the spy hole is shut, opens on «si apre», shuts again on «Si richiude» (second version drawn from the same picture)
    "t2": [(0, "chiusa", (0.50, 0.46, 1.04), (0.50, 0.44, 1.10)),
           (2, None, at(*P["spia"], 1.42, 680), at(*P["spia"], 1.58, 680)),
           (3, "spia", at(*P["spia"], 1.60, 680), at(*P["spia"], 1.95, 685)),
           (4, None, at(*P["spia"], 2.70, 700), at(*P["spia"], 2.95, 700)),
           (5, "chiusa", at(*P["spia"], 1.95, 690), at(*P["spia"], 1.75, 690))],
    "t3": [(0, "cede", (0.50, 0.46, 1.04), at(*P["masso"], 1.12, 700)),
           (1, None, at(*P["masso"], 1.40, 700), at(*P["masso"], 1.50, 700)),
           (3, None, at(*P["buco"], 1.60, 620), at(*P["buco"], 1.75, 620)),
           (4, None, at(*P["buco"], 2.20, 640), at(*P["buco"], 2.60, 640), {"dim": 0.25})],
    # a light, then a hand, then the man: each phrase uncovers a little more of the picture
    "t4": [(0, "abate", at(*g(228, 322), 3.30, 700), at(*g(228, 326), 3.05, 700), {"dim0": 0.45, "dim": 0.05}),
           (1, None, at(*g(196, 392), 2.75, 700), at(*g(200, 396), 2.50, 690)),
           (2, None, (0.50, 0.46, 1.05), at(*P["viso"], 1.18, 640)),
           (3, None, at(*P["viso"], 2.10, 660), at(*P["viso"], 2.40, 660))],
    "t5": [(0, "tunnel", (0.50, 0.46, 1.04), at(*P["fondo"], 1.20, 700)),
           (2, None, at(*P["fondo"], 1.70, 700), at(*P["fondo"], 1.85, 700)),
           (3, None, at(*P["fondo"], 1.35, 720), at(*P["fondo"], 1.10, 720))],
    "t6": [(0, "parla", at(*P["viso7"], 1.15, 520), at(*P["viso7"], 1.24, 540)),
           (1, "penna", at(*P["tela"], 1.35, 720), at(*P["tela"], 1.42, 720)),
           (2, None, at(*P["tela"], 1.75, 720), at(*P["tela"], 1.85, 720)),
           (3, None, at(*P["osso"], 1.75, 620), at(*P["penna"], 1.90, 700))],
    "t7": [(0, "parla", at(*P["mano7"], 1.40, 860), at(*P["mano7"], 1.46, 860)),
           (2, None, at(*P["viso7"], 1.60, 640), at(*P["viso7"], 1.70, 640)),
           (3, None, at(*P["viso7"], 2.05, 660), at(*P["viso7"], 2.25, 660), {"dim": 0.15})],
    "cta": [(0, "dito", at(*P["dito"], 1.35, 860), at(*P["dito"], 1.60, 860)),
            (1, None, at(*P["viso9"], 1.35, 640), at(*P["viso9"], 1.45, 640)),
            (2, None, at(*P["viso9"], 1.85, 660), at(*P["viso9"], 2.15, 660), {"desat": 0.20})],
    "outro": outro_shots(at(*P["viso9"], 1.20, 480), 4),
}

SPEC = spec(3, EPS[3], caps(3), "if03_muro", set=PICS["colpo"], pics=PICS, shots=SHOTS,
            heartbeat_at=("t3", 3, 0.0), music_stop=("cta", 1, -0.08), gaps={"t3": 0.55, "t7": 0.75},
            sfx=[("recap", 0, 0.0, "sting", 0.26), ("hook", 0, 0.10, "colpi3", 0.60), ("hook", 1, 0.55, "colpi3_lontani", 0.55),
                 ("t1", 0, 0.0, "graffio", 0.30), ("t1", 2, 0.0, "sabbia", 0.30),
                 ("t2", 0, 0.0, "stivali", 0.50), ("t2", 3, 0.0, "spia_apre", 0.46), ("t2", 5, 0.10, "spia_chiude", 0.46),
                 ("t3", 1, 0.0, "pietra", 0.44), ("t3", 4, "punch", "swell_dark", 0.32),
                 ("t4", 0, 0.0, "fire", 0.20), ("t4", 3, "punch", "boom", 0.34),
                 ("t5", 0, 0.0, "whoosh_low", 0.20), ("t5", 3, "punch", "boom", 0.26),
                 ("t6", 3, 0.0, "penna", 0.36), ("t7", 3, "punch", "heart", 0.36),
                 ("cta", 0, 0.0, "whoosh_low", 0.24), ("cta", 2, "punch", "boom", 0.55),
                 ("outro", 0, 0.0, "sting", 0.24), ("outro", 1, -0.04, "click", 0.22)])


def scene(key, u, ctx):
    pass
