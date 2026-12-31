"""«Il prigioniero del Castello d'If» · Puntata 6 «Il sacco» (2/1/2027 23:30). Testo: lines_if.IF06. Punti in P misurati sui disegni di
Gemini (756x1344, senza la cornice di carta)."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from if_common import at, g, outro_shots, pic, ring, spec  # noqa: E402,F401
from lines_if import EPS, caps  # noqa: E402

PICS = {"letto": pic("ep05_s9_sacco"), "dentro": pic("ep06_s1_dentro"), "ago": pic("ep06_s2_ago"), "ombre": pic("ep06_s3_ombre"),
        "scale": pic("ep06_s4_scale"), "vento": pic("ep06_s5_vento"), "palla": pic("ep06_s6_palla"), "scoglio": pic("ep06_s7_scogliera"),
        "volo": pic("ep06_s8_volo"), "acqua": pic("ep06_s9_sottacqua")}
P = dict(sacco=g(275, 430), coltello=g(440, 440), pugno=g(400, 600), tela=g(205, 330), fessura=g(390, 500), ago=g(480, 520), ombra=g(390, 330),
         profilo=g(285, 285), torcia=g(335, 280), scarpe=g(560, 610), cielo=g(380, 280), muro=g(270, 500), largo=g(480, 480), schiuma=g(500, 690),
         manica=g(245, 350), nodo=g(330, 410), ferro=g(490, 670), mare=g(400, 740), guardie=g(375, 250), lama=g(475, 400))

SHOTS = {
    "recap": [(0, "letto", at(*P["sacco"], 1.25, 640), at(*P["sacco"], 1.32, 640), {"desat0": 0.90, "desat": 0.90}),
              (1, None, at(*P["sacco"], 1.60, 650), at(*P["sacco"], 1.70, 650), {"desat0": 0.90, "desat": 0.90})],
    # first frame: from inside the sewn sack, the hand with the small knife; then the shadows of the guards on the cloth
    "hook": [(0, "dentro", at(*P["coltello"], 1.30, 770), at(*P["coltello"], 1.42, 780)),
             (1, "ombre", at(*P["ombra"], 1.50, 640), at(*P["ombra"], 1.72, 640))],
    "t1": [(0, "ago", at(*P["fessura"], 1.75, 680), at(*P["fessura"], 1.55, 680)),
           (2, None, (0.50, 0.46, 1.12), (0.50, 0.46, 1.05)),
           (3, None, at(*P["ago"], 1.60, 700), at(*P["ago"], 1.75, 700)),
           (4, "dentro", at(*P["coltello"], 1.55, 800), at(*P["coltello"], 1.72, 810))],
    # the same cloth, still empty; then the two shadows are on it
    "t2": [(0, "dentro", at(*P["tela"], 1.90, 640), at(*P["tela"], 1.84, 640), {"dim0": 0.25, "dim": 0.10}),
           (1, "ombre", (0.50, 0.46, 1.10), (0.50, 0.46, 1.03)),
           (3, None, at(*P["profilo"], 1.85, 640), at(*P["profilo"], 2.05, 640), {"desat": 0.25})],
    "t3": [(0, "scale", (0.50, 0.46, 1.04), at(*P["scarpe"], 1.14, 820)),
           (2, None, at(*P["scarpe"], 1.55, 760), at(*P["scarpe"], 1.68, 760)),
           (3, None, at(*P["torcia"], 1.80, 640), at(*P["torcia"], 1.92, 640)),
           (4, "dentro", at(*P["pugno"], 1.95, 760), at(*P["pugno"], 2.15, 760))],
    "t4": [(0, "vento", at(*P["cielo"], 1.40, 560), at(*P["cielo"], 1.30, 560)),
           (2, None, (0.50, 0.46, 1.05), (0.50, 0.48, 1.12)),
           (4, None, at(*P["schiuma"], 1.80, 700), at(*P["schiuma"], 2.10, 700))],
    # the hands at the knot first; the ball only when he names it
    "t5": [(0, "palla", at(*P["manica"], 2.15, 600), at(*P["manica"], 2.02, 600)),
           (1, None, at(*P["nodo"], 2.30, 640), at(*P["nodo"], 2.45, 640)),
           (3, None, at(*P["ferro"], 1.50, 720), at(*P["ferro"], 1.95, 720))],
    "t6": [(0, "scoglio", (0.50, 0.46, 1.04), (0.50, 0.46, 1.10)),
           (1, None, at(*P["mare"], 1.35, 700), at(*P["mare"], 1.48, 700)),
           (2, None, at(*P["mare"], 1.90, 700), at(*P["mare"], 2.30, 700), {"desat": 0.25})],
    # the swing: wall, sea, wall, sea; on «tre» he is already in the air
    "t7": [(0, "vento", at(*P["muro"], 1.50, 660), at(*P["largo"], 1.50, 660)),
           (1, None, at(*P["largo"], 1.55, 660), at(*P["muro"], 1.55, 660)),
           (2, None, at(*P["muro"], 1.60, 660), at(*P["largo"], 1.65, 660)),
           (3, "volo", at(*P["guardie"], 2.40, 640), (0.50, 0.46, 1.10))],
    "cta": [(0, None, (0.50, 0.46, 1.10), (0.50, 0.46, 1.02), {"desat": 0.20}),
            (1, "acqua", (0.50, 0.46, 1.06), (0.50, 0.46, 1.12)),
            (3, None, at(*P["lama"], 1.55, 720), at(*P["lama"], 1.68, 720)),
            (4, None, at(*P["lama"], 1.95, 700), at(*P["lama"], 2.25, 700), {"desat": 0.25})],
    "outro": outro_shots(at(*P["lama"], 1.20, 560), 7),
}

SPEC = spec(6, EPS[6], caps(6), "if06_sacco", set=PICS["dentro"], pics=PICS, shots=SHOTS,
            heartbeat_at=("t5", 0, 0.0), music_stop=("t7", 0, -0.08), gaps={"hook": 0.45, "t4": 0.60, "t6": 0.70, "t7": 1.20},
            sfx=[("recap", 0, 0.0, "sting", 0.26), ("hook", 0, 0.0, "tela", 0.44), ("hook", 1, "punch", "heart", 0.42),
                 ("t1", 0, 0.0, "paglia", 0.34), ("t1", 3, 0.0, "tela", 0.34), ("t2", 0, -0.20, "stivali_brevi", 0.46), ("t2", 1, 0.0, "tela", 0.40),
                 ("t3", 0, 0.0, "scale", 0.44), ("t4", 0, 0.0, "bufera", 0.40), ("t4", 4, "punch", "boom", 0.42),
                 ("t5", 0, 0.0, "tela", 0.26), ("t5", 3, 0.0, "palla", 0.50), ("t6", 2, "punch", "boom", 0.50),
                 ("t7", 0, 0.0, "tela", 0.34), ("t7", 1, 0.0, "tela", 0.38), ("t7", 2, 0.0, "tela", 0.40), ("t7", 3, 0.30, "caduta", 0.55),
                 ("cta", 1, 0.0, "tuffo", 0.55), ("cta", 4, "punch", "heart", 0.44),
                 ("outro", 0, 0.0, "sting", 0.24), ("outro", 1, -0.04, "click", 0.22)])


def scene(key, u, ctx):
    pass
