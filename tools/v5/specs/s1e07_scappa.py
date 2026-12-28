"""Lo sconosciuto nelle foto · Puntata 7 «Scappa» (29/12/2026 18:30).
Testo: lines_s1.S1E07. Solo immagini nuove (R22): il suo viso, la fuga con il portafoglio, il portafoglio, la foto
dell'abbraccio che si gira (retro con la scritta nostra) e torna sull'abbraccio quando il padre viene smentito."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines_s1 import CAPS_S1E07, S1E07  # noqa: E402
from s1_common import BASE, LIGHT, at, outro_shots, pic, ring, under  # noqa: E402

PICS = {"cartello": pic("ep06_s5_cartello"), "sguardo": pic("ep07_s1_sguardo"), "fuga": pic("ep07_s2_fuga"), "caduto": pic("ep07_caduto"),
        "portafoglio": pic("ep07_s3_portafoglio"), "abbraccio": pic("ep07_s4_abbraccio"), "retro": pic("ep07_s5_retro")}
from pos_s1e06_08 import P6, P7 as P  # noqa: E402

FRONT, BACK = (PICS["abbraccio"], P["quad_a"]), (PICS["retro"], P["quad_b"])
FL = {"mode": "flip2", "front": "abbraccio", "a": FRONT, "b": BACK, "table": FRONT}
FL_BACK = {"mode": "flip2", "front": "retro", "a": BACK, "b": FRONT, "table": FRONT}

SHOTS = {
    "recap": [(0, "cartello", at(0.50, 0.345, 1.50, 770), at(0.50, 0.345, 1.47, 770), {"desat0": 0.90, "desat": 0.90}),
              (1, None, at(*P6["elena"], 1.80, 800), at(*P6["elena"], 1.92, 800), {"desat0": 0.90, "desat": 0.90})],
    # first frame: his frightened face, close
    "hook": [(0, "sguardo", at(*P["occhi"], 1.28, 640), at(*P["occhi"], 1.42, 640)),
             (1, None, at(*P["occhi"], 1.75, 660), at(*P["occhi"], 1.95, 660)),
             (2, "fuga", at(*P["lui"], 1.80, 740), at(*P["lui"], 2.15, 740))],
    "t1": [(0, None, at(0.36, 0.36, 1.50, 740), at(0.34, 0.355, 1.56, 740)),
           (1, None, at(*P["porta"], 1.62, 760), at(*P["porta"], 1.80, 760)),
           (2, "caduto", at(*P["caduto"], 1.25, 860), at(*P["caduto"], 1.72, 740), {"marks": [ring(P["caduto"], 0.218, t_on=0.38)]})],
    "t2": [(0, "portafoglio", (0.50, 0.46, 1.04), (0.50, 0.44, 1.12)),
           (1, None, at(*P["foto"], 1.75, 700), at(*P["foto"], 2.00, 700), {"marks": [ring(P["foto"], 0.165, t_on=0.10)]})],
    "t3": [(0, "abbraccio", (0.50, 0.50, 1.00), (0.50, 0.49, 1.05), {"marks": [ring(P["ric"], 0.105, LIGHT, t_on=0.55)]}),
           (1, None, at(0.50, 0.47, 1.28, 830), at(0.50, 0.46, 1.36, 830)),
           (2, None, at(0.50, 0.46, 1.36, 830), at(0.50, 0.45, 1.40, 830)),
           (3, None, at(*P["visi"], 1.95, 740), at(*P["visi"], 2.25, 740))],
    "t4": [(0, "retro", (0.50, 0.50, 1.00), at(0.50, 0.30, 1.20, 640), {"puzzle": dict(FL, t_go=0.10, dur=0.52)}),
           (1, None, at(*P["data"], 1.40, 790), at(*P["data"], 1.48, 790)),
           (2, None, at(*P["data"], 1.56, 790), at(*P["data"], 1.66, 790),
            {"marks": [under((0.290, 0.4480), (0.750, 0.4400), t_on=0.10, dur=0.40)]})],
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
