"""Lo sconosciuto nelle foto · Puntata 4 «La foto strappata» (28/12/2026 18:30).
Testo: lines_s1.S1E04 (gancio 10/10 per Gemini). Solo immagini nuove (R21): ep04_s1_ricomposta (+ «marzo 1982» sul bordo),
ep04_s2_retro (+ «R., tre giorni»); ripresa solo l'ultima della puntata 3, la lettera cancellata, in bianco e nero."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines_s1 import CAPS_S1E04, S1E04  # noqa: E402
from s1_common import BASE, LIGHT, at, outro_shots, pic, ring  # noqa: E402

PICS = {"cancellato": pic("ep03_s5_cancellato"), "ricomposta": pic("ep04_s1_ricomposta"), "retro": pic("ep04_s2_retro")}
BORN = (0.43, 0.662)                                            # the last picture of puntata 3
ELENA, BABY, SCARF = (0.530, 0.365), (0.665, 0.575), (0.50, 0.485)
TEAR, BORDER, BACK = (0.45, 0.500), (0.33, 0.853), (0.42, 0.400)

SHOTS = {
    "recap": [(0, "cancellato", at(*BORN, 2.10, 800), at(*BORN, 2.00, 800), {"desat0": 0.90, "desat": 0.90}),
              (1, None, at(*BORN, 2.00, 800), at(*BORN, 1.92, 800), {"desat0": 0.90, "desat": 0.90})],
    "hook": [(0, "ricomposta", at(0.55, 0.47, 1.35, 760), at(0.58, 0.49, 1.50, 760)),
             (1, None, at(*BABY, 2.10, 760), at(*BABY, 2.45, 760), {"marks": [ring(BABY, 0.105, t_on=0.05)]})],
    "t1": [(0, None, (0.50, 0.50, 1.00), (0.50, 0.50, 1.05), {"cut": True, "puzzle": {"mode": "join", "t_go": 3.10}}),
           # the seven pieces drop on the table and slide home on «ricomposta» (9.32 s)
           (2, None, at(*ELENA, 1.90, 700), at(*ELENA, 2.20, 700), {"marks": [ring(ELENA, 0.125, LIGHT, t_on=0.25)]})],
    "t2": [(0, None, at(*SCARF, 1.45, 780), at(*SCARF, 1.70, 780)),
           (1, None, at(*BORDER, 3.70, 820), at(*BORDER, 3.90, 820)),              # under Z 3.7 the date sits behind the
           (2, None, at(*BORDER, 3.90, 820), at(*BORDER, 4.10, 820), {"marks": [ring(BORDER, 0.105, t_on=0.10)]})],   # caption
    "t3": [(0, None, at(*ELENA, 2.55, 680), at(*ELENA, 2.75, 680)),
           (1, None, at(*BABY, 1.90, 800), at(*BABY, 2.05, 800)),
           (2, None, (0.50, 0.50, 1.00), (0.50, 0.44, 1.16), {"puzzle": {"mode": "break", "t_go": 0.88},
                                                              "desat": 0.62, "desat_on": 2.15})],     # «strappata» 21.32 s
    "t4": [(0, "retro", (0.50, 0.50, 1.00), (0.49, 0.50, 1.10),
            {"puzzle": {"mode": "flip", "front": "ricomposta", "t_go": 0.22, "dur": 0.48}})],   # «girata»: it turns over
    "cta": [(0, None, at(*BACK, 1.45, 780), at(*BACK, 1.65, 780)),
            (1, None, at(*BACK, 1.75, 780), at(*BACK, 1.98, 780))],
    "outro": outro_shots(None, at(*BACK, 1.90, 1420), 5),
}

SPEC = dict(BASE,
            work="/home/claude/v5/work/s1e04", stem="s1e04", lines=S1E04, caps=CAPS_S1E04,
            src="Lo sconosciuto nelle foto · 4", src_screen="Lo sconosciuto nelle foto · 4",
            series=("Lo sconosciuto nelle foto", 4),
            set=PICS["ricomposta"], pics=PICS, shots=SHOTS,
            heartbeat_at=("t3", 0, 0.0), music_stop=("cta", 1, -0.08),
            gap_after={"recap": 0.30, "cta": 0.5},
            sfx=[("recap", 0, 0.0, "sting", 0.30), ("hook", 1, "punch", "heart", 0.40),
                 ("t1", 0, 0.05, "paper", 0.34), ("t1", 1, 1.02, "page", 0.30),
                 *[("t1", 1, 1.40 + 0.085 * k, "tick", 0.13) for k in range(7)], ("t1", 2, "punch", "heart", 0.32),
                 ("t2", 1, 0.0, "shutter", 0.38), ("t2", 2, "punch", "swell_dark", 0.30),
                 ("t3", 2, 0.46, "paper_rip", 0.32), ("t3", 3, "punch", "heart", 0.38),
                 ("t4", 0, 0.12, "page", 0.42), ("cta", 1, "punch", "boom", 0.55),
                 ("outro", 0, 0.0, "sting", 0.24), ("outro", 1, -0.04, "click", 0.22)],
            file="s1e04_foto_strappata")


def scene(key, u, ctx):
    pass
