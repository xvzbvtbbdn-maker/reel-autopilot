"""Lo sconosciuto nelle foto · Puntata 7 «Scappa» (29/12/2026 18:30).
Testo: lines_s1.S1E07. Solo immagini nuove (R22): il suo viso, la fuga con il portafoglio, il portafoglio, la foto
dell'abbraccio che si gira (retro con la scritta nostra) e torna sull'abbraccio quando il padre viene smentito."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines_s1 import CAPS_S1E07, S1E07  # noqa: E402
from s1_common import BASE, LIGHT, at, outro_shots, pic, ring  # noqa: E402

PICS = {"cartello": pic("ep06_s5_cartello"), "sguardo": pic("ep07_s1_sguardo"), "fuga": pic("ep07_s2_fuga"),
        "portafoglio": pic("ep07_s3_portafoglio"), "abbraccio": pic("ep07_s4_abbraccio"), "retro": pic("ep07_s5_retro")}
from pos_s1e06_08 import P6, P7 as P  # noqa: E402

FRONT, BACK = (PICS["abbraccio"], P["quad_a"]), (PICS["retro"], P["quad_b"])
FL = {"mode": "flip2", "front": "abbraccio", "a": FRONT, "b": BACK, "table": FRONT}
FL_BACK = {"mode": "flip2", "front": "retro", "a": BACK, "b": FRONT, "table": FRONT}

SHOTS = {
    "recap": [(0, "cartello", at(*P6["foglio"], 1.30, 720), at(*P6["foglio"], 1.26, 720), {"desat0": 0.90, "desat": 0.90}),
              (1, None, at(*P6["elena"], 1.70, 760), at(*P6["elena"], 1.80, 760), {"desat0": 0.90, "desat": 0.90})],
    "hook": [(0, "sguardo", at(*P["occhi"], 1.05, 620), at(*P["occhi"], 1.18, 620)),
             (1, None, at(*P["occhi"], 1.45, 660), at(*P["occhi"], 1.65, 660)),
             (2, "fuga", (0.50, 0.50, 1.06), (0.50, 0.47, 1.16))],
    "t1": [(0, None, at(*P["lui"], 1.30, 700), at(*P["lui"], 1.55, 700)),
           (1, None, at(*P["lui"], 1.55, 700), at(*P["lui"], 1.70, 700)),
           (2, None, at(*P["caduto"], 1.55, 820), at(*P["caduto"], 1.80, 820), {"marks": [ring(P["caduto"], 0.17, t_on=0.30)]})],
    "t2": [(0, "portafoglio", (0.50, 0.50, 1.02), (0.50, 0.49, 1.08)),
           (1, None, at(*P["foto"], 1.70, 740), at(*P["foto"], 1.95, 740), {"marks": [ring(P["foto"], 0.17, t_on=0.10)]})],
    "t3": [(0, "abbraccio", (0.50, 0.50, 1.00), (0.50, 0.49, 1.05), {"marks": [ring(P["ric"], 0.105, LIGHT, t_on=0.55)]}),
           (1, None, at(*P["visi"], 1.35, 720), at(*P["visi"], 1.45, 720)),
           (2, None, at(*P["visi"], 1.45, 720), at(*P["visi"], 1.52, 720)),
           (3, None, at(*P["visi"], 1.95, 740), at(*P["visi"], 2.25, 740))],
    "t4": [(0, "retro", (0.50, 0.50, 1.00), (0.50, 0.49, 1.06), {"puzzle": dict(FL, t_go=0.10, dur=0.52)}),
           (1, None, at(*P["data"], 1.70, 780), at(*P["data"], 1.85, 780)),
           (2, None, at(*P["data"], 1.95, 780), at(*P["data"], 2.10, 780), {"marks": [ring(P["data"], 0.17, t_on=0.10)]})],
    "cta": [(0, "abbraccio", (0.50, 0.50, 1.00), (0.50, 0.50, 1.02), {"puzzle": dict(FL_BACK, t_go=0.35, dur=0.55)}),
            (1, None, at(*P["visi"], 1.60, 740), at(*P["visi"], 2.05, 740), {"desat": 0.30})],
    "outro": outro_shots(None, at(*P["visi"], 1.55, 450), 8),
}

SPEC = dict(BASE,
            work="/home/claude/v5/work/s1e07", stem="s1e07", lines=S1E07, caps=CAPS_S1E07,
            src="Lo sconosciuto nelle foto · 7", src_screen="Lo sconosciuto nelle foto · 7",
            series=("Lo sconosciuto nelle foto", 7),
            set=PICS["sguardo"], pics=PICS, shots=SHOTS,
            heartbeat_at=("t4", 1, 0.0), music_stop=("cta", 1, -0.08),
            gap_after={"recap": 0.30, "cta": 0.5},
            sfx=[("recap", 0, 0.0, "sting", 0.30), ("hook", 0, 0.0, "shutter", 0.42), ("hook", 1, "punch", "heart", 0.42),
                 ("hook", 2, 0.0, "corsa", 0.42), ("t1", 2, "punch", "cuoio", 0.50),
                 ("t2", 0, 0.0, "cuoio", 0.34), ("t2", 1, "punch", "swell_dark", 0.32),
                 ("t3", 0, 0.0, "shutter", 0.36), ("t3", 1, 0.0, "whoosh_soft", 0.20), ("t3", 3, "punch", "heart", 0.38),
                 ("t4", 0, 0.02, "page", 0.44), ("t4", 2, "punch", "heart", 0.40),
                 ("cta", 0, 0.28, "page", 0.40), ("cta", 1, "punch", "boom", 0.55),
                 ("outro", 0, 0.0, "sting", 0.24), ("outro", 1, -0.04, "click", 0.22)],
            file="s1e07_scappa")


def scene(key, u, ctx):
    pass
