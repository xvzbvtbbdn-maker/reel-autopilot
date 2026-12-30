"""«Il prigioniero del Castello d'If» · Puntata 6 «Il sacco» (2/1/2027 23:30). Testo: lines_if.IF06. I punti in P sono provvisori finché
non arrivano i disegni (R25): si misurano su 756x1344 e si controllano con anteprima.py."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from if_common import at, g, outro_shots, pic, ring, spec  # noqa: E402,F401
from lines_if import EPS, caps  # noqa: E402

PICS = {"letto": pic("ep05_s9_sacco"), "dentro": pic("ep06_s1_dentro"), "ago": pic("ep06_s2_ago"), "ombre": pic("ep06_s3_ombre"),
        "scale": pic("ep06_s4_scale"), "vento": pic("ep06_s5_vento"), "palla": pic("ep06_s6_palla"), "scoglio": pic("ep06_s7_scogliera"),
        "volo": pic("ep06_s8_volo"), "acqua": pic("ep06_s9_sottacqua")}
P = dict(sacco=g(340, 560), coltello=g(378, 600), luce=g(378, 380), ago=g(378, 560), fessura=g(400, 340), ombra=g(378, 380), torcia=g(300, 330),
         stivali=g(420, 560), cielo=g(378, 320), schiuma=g(378, 620), ferro=g(378, 600), nodo=g(378, 480), mare=g(378, 560), mura=g(378, 320),
         guardie=g(378, 260), lama=g(378, 520))

SHOTS = {
    "recap": [(0, "letto", at(*P["sacco"], 1.15, 640), at(*P["sacco"], 1.22, 640), {"desat0": 0.90, "desat": 0.90}),
              (1, None, at(*P["sacco"], 1.45, 660), at(*P["sacco"], 1.55, 660), {"desat0": 0.90, "desat": 0.90})],
    # first frame: from inside the sack, the hand with the small knife
    "hook": [(0, "dentro", at(*P["coltello"], 1.30, 740), at(*P["coltello"], 1.42, 740)),
             (1, None, at(*P["coltello"], 1.95, 740), at(*P["coltello"], 2.20, 740))],
    "t1": [(0, "ago", at(*P["fessura"], 1.60, 620), at(*P["fessura"], 1.50, 620)),
           (2, None, (0.50, 0.46, 1.06), (0.50, 0.46, 1.12)),
           (3, None, at(*P["ago"], 1.60, 740), at(*P["ago"], 1.75, 740)),
           (4, "dentro", at(*P["coltello"], 1.70, 740), at(*P["coltello"], 1.85, 740))],
    "t2": [(0, "ombre", at(*P["ombra"], 1.60, 640), at(*P["ombra"], 1.45, 640), {"dim0": 0.35, "dim": 0.05}),
           (1, None, (0.50, 0.46, 1.10), (0.50, 0.46, 1.02)),
           (3, None, at(*P["ombra"], 1.80, 660), at(*P["ombra"], 2.05, 660), {"desat": 0.25})],
    "t3": [(0, "scale", (0.50, 0.46, 1.04), at(*P["stivali"], 1.16, 760)),
           (2, None, at(*P["stivali"], 1.55, 760), at(*P["stivali"], 1.70, 760)),
           (4, None, at(*P["torcia"], 1.80, 640), at(*P["torcia"], 1.95, 640))],
    "t4": [(0, "vento", at(*P["cielo"], 1.40, 620), at(*P["cielo"], 1.30, 620)),
           (2, None, (0.50, 0.46, 1.06), (0.50, 0.50, 1.12)),
           (4, None, at(*P["schiuma"], 1.70, 740), at(*P["schiuma"], 2.00, 740))],
    "t5": [(0, "palla", (0.50, 0.46, 1.04), at(*P["nodo"], 1.14, 700)),
           (2, None, at(*P["nodo"], 1.70, 700), at(*P["nodo"], 1.82, 700)),
           (3, None, at(*P["ferro"], 1.95, 740), at(*P["ferro"], 2.25, 740))],
    "t6": [(0, "scoglio", (0.50, 0.46, 1.04), (0.50, 0.46, 1.10)),
           (1, None, at(*P["mare"], 1.35, 700), at(*P["mare"], 1.45, 700)),
           (2, None, at(*P["mare"], 1.90, 700), at(*P["mare"], 2.30, 700), {"desat": 0.25})],
    "t7": [(0, "volo", at(*P["guardie"], 2.40, 640), at(*P["guardie"], 2.30, 640)),
           (1, None, at(*P["guardie"], 1.80, 620), at(*P["guardie"], 1.70, 620)),
           (2, None, at(*P["mura"], 1.40, 620), (0.50, 0.46, 1.02))],
    "cta": [(0, "volo", (0.50, 0.46, 1.10), (0.50, 0.46, 1.00), {"desat": 0.20}),
            (1, "acqua", (0.50, 0.46, 1.06), (0.50, 0.46, 1.12)),
            (3, None, at(*P["lama"], 1.60, 720), at(*P["lama"], 1.75, 720)),
            (4, None, at(*P["lama"], 2.00, 720), at(*P["lama"], 2.30, 720), {"desat": 0.25})],
    "outro": outro_shots(at(*P["lama"], 1.20, 700), 7),
}

SPEC = spec(6, EPS[6], caps(6), "if06_sacco", set=PICS["dentro"], pics=PICS, shots=SHOTS,
            heartbeat_at=("t5", 0, 0.0), music_stop=("t7", 0, -0.08), gaps={"hook": 0.45, "t4": 0.60, "t6": 0.70, "t7": 1.20},
            sfx=[("recap", 0, 0.0, "sting", 0.26), ("hook", 0, 0.0, "tela", 0.44), ("hook", 1, "punch", "heart", 0.42),
                 ("t1", 0, 0.0, "paglia", 0.34), ("t1", 3, 0.0, "tela", 0.34), ("t2", 0, 0.0, "stivali", 0.44), ("t2", 1, 0.0, "tela", 0.40),
                 ("t3", 0, 0.0, "scale", 0.44), ("t4", 0, 0.0, "bufera", 0.40), ("t4", 4, "punch", "boom", 0.42),
                 ("t5", 0, 0.0, "tela", 0.26), ("t5", 3, 0.0, "palla", 0.50), ("t6", 2, "punch", "boom", 0.50),
                 ("t7", 0, 0.0, "tela", 0.34), ("t7", 1, 0.0, "tela", 0.38), ("t7", 2, 0.45, "caduta", 0.55),
                 ("cta", 1, 0.0, "tuffo", 0.55), ("cta", 4, "punch", "heart", 0.44),
                 ("outro", 0, 0.0, "sting", 0.24), ("outro", 1, -0.04, "click", 0.22)])


def scene(key, u, ctx):
    pass
