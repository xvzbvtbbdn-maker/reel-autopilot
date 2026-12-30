"""«Il prigioniero del Castello d'If» · Puntata 4 «Il nome sulla busta» (2/1/2027 13:00). Testo: lines_if.IF04. Punti in P misurati sui disegni di
Gemini (756x1344, senza la cornice di carta). Scritte sulla busta e sulla lettera: contenuti/castello_if/ritocchi/scritte4.py."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from if_common import at, g, outro_shots, pic, ring, spec  # noqa: E402,F401
from lines_if import EPS, caps  # noqa: E402

PICS = {"dito": pic("ep03_s9_sguardo_verita"), "busta": pic("ep04_s1_busta"), "due": pic("ep04_s2_due_domande"),
        "contabile": pic("ep04_s3_contabile"), "pescatore": pic("ep04_s4_pescatore"), "mano": pic("ep04_s5_mano_sinistra"),
        "magistrato": pic("ep04_s6_magistrato"), "occhi": pic("ep04_s7_occhi_chiusi"), "cenere": pic("ep04_s8_cenere"),
        "pugni": pic("ep04_s9_pugni")}
P = dict(viso9=g(381, 396), nome=g(236, 345), viso=g(430, 430), dita=g(250, 520), sorriso=g(362, 320), lui=g(515, 330),
         lei=g(210, 430), presa=g(525, 720), penna=g(300, 540), foglio=g(325, 330), giudice=g(370, 350), busta=g(350, 640), chiusi=g(380, 440),
         carta=g(345, 470), sigillo=g(375, 705), pugni=g(380, 905), pugno=g(507, 905), vecchio=g(400, 390))

SHOTS = {
    "recap": [(0, "dito", at(*P["viso9"], 1.25, 640), at(*P["viso9"], 1.32, 640), {"desat0": 0.90, "desat": 0.90}),
              (1, None, at(*P["viso9"], 1.55, 650), at(*P["viso9"], 1.65, 650), {"desat0": 0.90, "desat": 0.90})],
    # first frame: the name on the envelope, the flame already at its corner
    "hook": [(0, "busta", at(*P["nome"], 1.28, 640), at(*P["nome"], 1.42, 680)),
             (1, None, at(*P["nome"], 1.80, 740), at(*P["nome"], 2.02, 740))],
    "t1": [(0, "due", (0.50, 0.46, 1.04), at(*P["viso"], 1.14, 620)),
           (2, None, at(*P["dita"], 1.55, 720), at(*P["dita"], 1.66, 720)),
           (4, None, at(*P["viso"], 1.90, 660), at(*P["viso"], 2.10, 660))],
    "t2": [(0, "contabile", (0.50, 0.46, 1.04), at(*P["sorriso"], 1.14, 600)),
           (1, None, at(*P["sorriso"], 1.95, 660), at(*P["sorriso"], 2.10, 660)),
           (3, None, at(*P["sorriso"], 1.35, 620), at(*P["sorriso"], 1.50, 620), {"desat": 0.25})],
    # «e non la lasciava»: his hand on her shoulder
    "t3": [(0, "due", at(*P["dita"], 1.72, 720), at(*P["dita"], 1.82, 720)),
           (2, "pescatore", at(*P["lui"], 1.70, 640), at(*P["lui"], 1.82, 640)),
           (3, None, (0.50, 0.46, 1.04), at(*P["lei"], 1.16, 640)),
           (4, None, at(*P["presa"], 1.75, 700), at(*P["presa"], 2.00, 700))],
    "t4": [(0, "mano", (0.50, 0.46, 1.06), at(*P["foglio"], 1.20, 640)),
           (1, None, at(*P["foglio"], 1.58, 680), at(*P["foglio"], 1.66, 680)),
           (2, None, at(*P["penna"], 1.90, 700), at(*P["penna"], 2.05, 700)),
           (3, None, at(*P["penna"], 1.40, 700), at(*P["penna"], 1.30, 700))],
    # the third man: first the envelope in his hand, no eyes, then the face
    "t5": [(0, "mano", at(*P["foglio"], 1.25, 700), at(*P["foglio"], 1.18, 700), {"dim": 0.20}),
           (2, "magistrato", at(*P["busta"], 1.70, 590), at(*P["busta"], 1.60, 590)),
           (3, None, at(*P["giudice"], 1.60, 640), at(*P["giudice"], 1.90, 640))],
    "t6": [(0, "due", at(*P["viso"], 1.60, 640), at(*P["viso"], 1.72, 640)),
           (2, "busta", at(*P["nome"], 1.72, 740), at(*P["nome"], 1.86, 740)),
           (3, "occhi", at(*P["chiusi"], 1.12, 640), at(*P["chiusi"], 1.22, 640)),
           (4, None, at(*P["chiusi"], 1.70, 660), at(*P["chiusi"], 1.95, 660))],
    "t7": [(0, "cenere", (0.50, 0.46, 1.04), at(*P["sigillo"], 1.16, 860)),
           (1, None, at(*P["carta"], 1.70, 680), at(*P["carta"], 1.85, 680)),
           (2, None, at(*P["sigillo"], 2.15, 700), at(*P["sigillo"], 2.45, 700), {"desat": 0.25})],
    "cta": [(0, "pugni", at(*P["pugni"], 1.62, 760), at(*P["pugni"], 1.74, 760)),
            (1, None, at(*P["vecchio"], 1.50, 620), at(*P["vecchio"], 1.65, 620)),
            (3, None, at(*P["vecchio"], 1.95, 640), at(*P["vecchio"], 2.10, 640)),
            (5, None, at(*P["pugno"], 2.05, 700), at(*P["pugno"], 2.40, 700), {"desat": 0.25})],
    "outro": outro_shots(at(*P["pugni"], 1.20, 1180), 5),
}

SPEC = spec(4, EPS[4], caps(4), "if04_busta", set=PICS["busta"], pics=PICS, shots=SHOTS,
            heartbeat_at=("t5", 2, 0.0), music_stop=("t6", 3, -0.08), gaps={"t6": 0.55},
            sfx=[("recap", 0, 0.0, "sting", 0.26), ("hook", 0, 0.0, "fire", 0.34), ("hook", 1, "punch", "heart", 0.42),
                 ("t1", 0, 0.0, "whoosh_low", 0.18), ("t2", 0, 0.0, "mare", 0.24), ("t2", 3, "punch", "boom", 0.26),
                 ("t3", 2, 0.0, "whoosh_low", 0.20), ("t3", 4, "punch", "boom", 0.32),
                 ("t4", 0, 0.0, "penna", 0.42), ("t4", 1, 0.3, "penna", 0.36), ("t5", 3, 0.0, "impact", 0.34),
                 ("t6", 2, 0.0, "page", 0.28), ("t6", 4, "punch", "boom", 0.52),
                 ("t7", 0, 0.0, "fire", 0.34), ("t7", 2, "punch", "swell_dark", 0.28),
                 ("cta", 0, 0.0, "heart", 0.36), ("cta", 5, "punch", "boom", 0.55),
                 ("outro", 0, 0.0, "sting", 0.24), ("outro", 1, -0.04, "click", 0.22)])


def scene(key, u, ctx):
    pass
