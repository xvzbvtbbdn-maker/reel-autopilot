"""Lo sconosciuto nelle foto · Puntata 6 «Il riflesso» (29/12/2026 13:00).
Testo: lines_s1.S1E06. Solo immagini nuove (R22): il liceo con la vetrina, il riflesso con l'insegna al contrario (scritta
nostra) che si gira e si legge, il sito della bottega (montato da noi), la bottega, il cartello; ripresa solo l'ultima della 5."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines_s1 import CAPS_S1E06, S1E06  # noqa: E402
from s1_common import BASE, LIGHT, at, outro_shots, pic, ring  # noqa: E402

PICS = {"occhi": pic("ep05_occhi"), "liceo": pic("ep06_s1_liceo"), "riflesso": pic("ep06_s2_riflesso"),
        "dritto": pic("ep06_s2_riflesso_dritto"), "sito": pic("ep06_sito"), "bottega": pic("ep06_s4_laboratorio"),
        "cartello": pic("ep06_s5_cartello")}
from pos_s1e06_08 import P6 as P  # noqa: E402

SIGN = P["sign"]                                       # riflesso: centre of the mirrored sign
SIGN_D = (1 - SIGN[0], SIGN[1])                        # dritto: the same point after the turn

SHOTS = {
    "recap": [(0, "occhi", (0.50, 0.50, 1.00), (0.50, 0.50, 1.03), {"desat0": 0.90, "desat": 0.90}),
              (1, None, (0.50, 0.50, 1.03), (0.50, 0.52, 1.07), {"desat0": 0.90, "desat": 0.90})],
    "hook": [(0, "riflesso", at(*SIGN, 1.12, 720), at(*SIGN, 1.26, 720)),
             (1, None, at(*SIGN, 1.42, 760), at(*SIGN, 1.52, 760))],
    "t1": [(0, "liceo", (0.50, 0.50, 1.00), (0.50, 0.49, 1.05)),
           (1, None, at(*P["luca"], 1.30, 1020), at(*P["luca"], 1.42, 1020)),
           (2, None, at(*P["vetro"], 1.55, 720), at(*P["vetro"], 1.75, 720)),
           (3, None, at(*P["lui"], 2.50, 760), at(*P["lui"], 2.75, 760), {"marks": [ring(P["lui"], 0.085, t_on=0.12)]})],
    "t2": [(0, "dritto", at(*SIGN_D, 1.30, 740), at(*SIGN_D, 1.34, 740),
            {"puzzle": {"mode": "turn", "front": "riflesso", "t_go": 0.18, "dur": 0.62}}),
           (1, None, at(*SIGN_D, 1.46, 760), at(*SIGN_D, 1.62, 760))],
    "t3": [(0, "sito", (0.50, 0.50, 1.00), (0.50, 0.46, 1.08)),
           (1, None, at(*P["viso_sito"], 1.70, 740), at(*P["viso_sito"], 1.95, 740),
            {"marks": [ring(P["viso_sito"], 0.150, t_on=0.10)]}),
           (2, None, at(*P["viso_sito"], 1.55, 720), at(*P["viso_sito"], 1.45, 720)),
           (3, None, at(*P["nome"], 1.55, 800), at(*P["nome"], 1.80, 800))],
    "t4": [(0, "bottega", (0.50, 0.50, 1.00), (0.50, 0.49, 1.05)),
           (1, None, at(*P["insegna"], 1.35, 640), at(*P["insegna"], 1.60, 640))],
    "cta": [(0, None, at(*P["porta"], 1.60, 780), at(*P["porta"], 1.90, 780)),
            (1, "cartello", (0.50, 0.45, 1.00), (0.50, 0.45, 1.05)),
            (2, None, at(*P["foglio"], 1.45, 720), at(*P["foglio"], 1.55, 720)),
            (3, None, at(*P["elena"], 1.70, 780), at(*P["elena"], 1.85, 780)),
            (4, None, at(*P["elena"], 2.60, 740), at(*P["elena"], 3.00, 740), {"desat": 0.35})],
    "outro": outro_shots(None, at(*P["elena"], 1.90, 420), 7),
}

SPEC = dict(BASE,
            work="/home/claude/v5/work/s1e06", stem="s1e06", lines=S1E06, caps=CAPS_S1E06,
            src="Lo sconosciuto nelle foto · 6", src_screen="Lo sconosciuto nelle foto · 6",
            series=("Lo sconosciuto nelle foto", 6),
            set=PICS["riflesso"], pics=PICS, shots=SHOTS,
            heartbeat_at=("t4", 0, 0.0), music_stop=("cta", 4, -0.08),
            gap_after={"recap": 0.30, "cta": 0.5},
            force={"t2": "s1e06__t2_v_take3.wav"},                # «Restauri Fabbri» without a linking vowel
            sfx=[("recap", 0, 0.0, "sting", 0.30), ("hook", 0, 0.0, "shutter", 0.42), ("hook", 1, "punch", "heart", 0.40),
                 ("t1", 0, 0.0, "page", 0.30), ("t1", 2, 0.0, "whoosh_soft", 0.22), ("t1", 3, "punch", "swell_dark", 0.32),
                 ("t2", 0, 0.12, "whoosh_low", 0.34), ("t2", 1, "punch", "boom", 0.34),
                 ("t3", 0, 0.0, "click", 0.30), ("t3", 1, 0.0, "shutter", 0.36), ("t3", 3, "punch", "heart", 0.40),
                 ("t4", 1, 0.0, "whoosh_soft", 0.20),
                 ("cta", 0, 0.0, "passi", 0.20), ("cta", 1, 0.0, "page", 0.26), ("cta", 3, 0.0, "whoosh_low", 0.24),
                 ("cta", 4, "punch", "boom", 0.55),
                 ("outro", 0, 0.0, "sting", 0.24), ("outro", 1, -0.04, "click", 0.22)],
            file="s1e06_riflesso")


def scene(key, u, ctx):
    pass
