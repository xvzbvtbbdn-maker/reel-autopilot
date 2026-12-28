"""Lo sconosciuto nelle foto · Puntata 11 «Il pontile» (30/12/2026 23:30).
Testo: lines_s1.S1E11. Solo immagini nuove (R23): lui che canta all'alba, la ninna nanna del 1982, la lettera in controluce (scritta nostra), il patto, la recita, i due
fratelli, il padre con la lettera bruciata; ripresa solo l'ultima della puntata prima."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines_s1 import CAPS_S1E11, S1E11  # noqa: E402
from s1_common import BASE, LIGHT, at, outro_shots, pic, ring, under  # noqa: E402,F401

PICS = {"ultima": pic("ep10_s8_ultima"), "canta": pic("ep11_s1_canta"), "ninna": pic("ep11_s2_ninna"), "via": pic("ep11_s3_via"),
        "luce0": pic("ep11_s4_controluce0"), "luce1": pic("ep11_s4_controluce1"), "patto": pic("ep11_s5_patto"),
        "recita": pic("ep11_s6_recita"), "fratelli": pic("ep11_s7_fratelli"), "giorgio": pic("ep11_s8_giorgio")}
from pos_s1e09_11 import P10, P11 as P  # noqa: E402

SHOTS = {
    "recap": [(0, "ultima", at(*P10["nota1"], 1.10, 640), at(*P10["nota1"], 1.14, 640), {"desat0": 0.90, "desat": 0.90}),
              (1, None, at(*P10["nota2"], 1.36, 740), at(*P10["nota2"], 1.44, 740), {"desat0": 0.90, "desat": 0.90})],
    # first frame: his face at dawn, eyes closed, singing (the music box plays our lullaby)
    "hook": [(0, "canta", at(*P["viso"], 1.15, 640), at(*P["viso"], 1.26, 640)),
             (1, None, at(*P["viso"], 1.60, 660), at(*P["viso"], 1.85, 660))],
    "t1": [(0, "ninna", (0.50, 0.50, 1.02), at(*P["madre"], 1.20, 680)),
           (1, None, at(*P["bimba"], 1.60, 740), at(*P["bimba"], 1.72, 740)),
           (2, "via", (0.50, 0.50, 1.02), at(*P["porta"], 1.36, 700))],
    "t2": [(0, "luce0", (0.50, 0.50, 1.00), at(*P["foglio"], 1.30, 740)),
           (1, None, at(*P["parola"], 1.85, 800), at(*P["parola"], 2.00, 800)),
           (2, "luce1", at(*P["parola"], 1.85, 760), at(*P["parola"], 1.95, 760),
            {"puzzle": {"mode": "dissolve", "front": "luce0", "t_go": 0.12, "dur": 0.90}}),
           (3, None, at(*P["parola"], 2.00, 770), at(*P["parola"], 2.35, 770))],
    "t3": [(0, "patto", (0.50, 0.46, 1.12), at(*P["patto"], 1.30, 740)),
           (1, None, at(*P["patto"], 1.95, 740), at(*P["patto"], 2.15, 740)),
           (2, "recita", (0.50, 0.42, 1.08), (0.50, 0.40, 1.16)),
           (3, None, at(0.42, 0.34, 1.55, 760), at(*P["palco"], 1.95, 760))],
    "cta": [(0, "fratelli", at(*P["fratelli"], 1.10, 640), at(*P["fratelli"], 1.20, 640)),
            (1, "giorgio", at(*P["viso_g"], 1.30, 560), at(*P["viso_g"], 1.42, 560)),
            (2, None, at(*P["lettera"], 1.45, 760), at(*P["lettera"], 1.75, 760), {"desat": 0.25})],
    "outro": outro_shots(None, at(*P["viso_g"], 1.20, 430), 12),
}

SPEC = dict(BASE,
            work="/home/claude/v5/work/s1e11", stem="s1e11", lines=S1E11, caps=CAPS_S1E11,
            src="Lo sconosciuto nelle foto · 11", src_screen="Lo sconosciuto nelle foto · 11",
            series=("Lo sconosciuto nelle foto", 11),
            set=PICS["canta"], pics=PICS, shots=SHOTS,
            heartbeat_at=("t3", 2, 0.0), music_stop=("cta", 2, -0.08),
            gap_after={"recap": 0.30, "cta": 0.5},
            sfx=[("recap", 0, 0.01, "ninna_s1e11", 0.36),
                 ("t1", 2, "punch", "swell_dark", 0.34),
                 ("t2", 0, 0.0, "page", 0.30), ("t2", 1, 0.0, "whoosh_soft", 0.18), ("t2", 3, "punch", "boom", 0.42),
                 ("t3", 1, 0.0, "whoosh_soft", 0.16), ("t3", 3, "punch", "heart", 0.38),
                 ("cta", 0, 0.0, "passi", 0.30), ("cta", 1, 0.0, "swell_dark", 0.16), ("cta", 2, "punch", "boom", 0.55),
                 ("outro", 0, 0.0, "sting", 0.24), ("outro", 1, -0.04, "click", 0.22)],
            file="s1e11_pontile")


def scene(key, u, ctx):
    pass
