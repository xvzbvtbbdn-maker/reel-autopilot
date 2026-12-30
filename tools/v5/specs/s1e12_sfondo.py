"""Lo sconosciuto nelle foto · Puntata 12 «Senza sfondo», l'ultima (31/12/2026 13:00).
Testo: lines_s1.S1E12. Solo immagini nuove (R24, parte B): la scatola con la scritta (nostra), la lettera bruciata (scritta
nostra), la mano fasciata, i due uomini, l'autoscatto, Riccardo tirato in mezzo, la foto finale; ripresa solo l'ultima della
11. Dalla battuta 2 suona solo la ninna nanna, che risolve sul fa alla parola «sfondo»."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines_s1 import CAPS_S1E12, S1E12  # noqa: E402
from s1_common import BASE, LIGHT, at, outro_fine, pic, ring, under  # noqa: E402,F401

PICS = {"giorgio": pic("ep11_s8_giorgio"), "scatola": pic("ep12_s1_scatola"), "lettera_r": pic("ep12_s2_lettera_r"), "lettera_a": pic("ep12_s2_lettera_a"), "lettera": pic("ep12_s2_lettera"), "mano": pic("ep12_s3_mano"),
        "entrare": pic("ep12_s4_entrare"), "scatto": pic("ep12_s5_autoscatto"), "inmezzo": pic("ep12_s6_inmezzo"), "foto": pic("ep12_s7_foto")}
from pos_s1e09_11 import P11, P12 as P  # noqa: E402

SHOTS = {
    "recap": [(0, "giorgio", at(*P11["viso_g"], 1.10, 560), at(*P11["viso_g"], 1.14, 560), {"desat0": 0.90, "desat": 0.90}),
              (1, None, at(*P11["lettera"], 1.40, 740), at(*P11["lettera"], 1.50, 740), {"desat0": 0.90, "desat": 0.90})],
    # first frame: the lid of the box of puntata 1 with her handwriting, «per quando non ci sarò più»
    "hook": [(0, "scatola", at(*P["etichetta"], 1.45, 700), at(*P["etichetta"], 1.60, 700)),
             (1, None, (0.50, 0.46, 1.08), (0.50, 0.47, 1.02))],
    "t1": [(0, "lettera_r", (0.50, 0.50, 1.00), at(*P["lettera"], 1.12, 700)),
           (1, "lettera_a", at(*P["riga1"], 1.36, 700), at(*P["riga1"], 1.44, 700),
            {"puzzle": {"mode": "dissolve", "front": "lettera_r", "t_go": 0.0, "dur": 0.45}}),
           (2, None, at(*P["riga1"], 1.60, 720), at(*P["riga1"], 1.72, 720)),
           (3, "lettera", at(*P["riga2"], 1.60, 740), at(*P["riga2"], 1.80, 740),
            {"puzzle": {"mode": "dissolve", "front": "lettera_a", "t_go": 0.0, "dur": 0.45}})],
    "t2": [(0, "mano", (0.50, 0.50, 1.02), at(*P["mano"], 1.14, 720)),
           (1, None, at(*P["mano"], 1.50, 720), at(*P["mano"], 1.60, 720)),
           (2, None, at(*P["mano"], 1.60, 720), at(*P["mano"], 1.72, 720))],
    "t3": [(0, "entrare", (0.50, 0.50, 1.02), (0.50, 0.48, 1.08)),
           (1, None, at(*P["visi"], 1.35, 660), at(*P["visi"], 1.45, 660)),
           (2, None, at(*P["visi"], 1.75, 660), at(*P["visi"], 1.98, 660))],
    "t4": [(0, "scatto", at(0.46, P["macchina"][1], 1.12, 985), at(0.44, P["macchina"][1], 1.20, 1000)),
           (1, None, at(*P["tre"], 1.60, 700), at(*P["ric_lato"], 1.80, 700)),
           (2, "inmezzo", (0.50, 0.50, 1.02), at(*P["presa"], 1.15, 660)),
           (3, None, at(*P["presa"], 1.45, 660), at(*P["presa"], 1.62, 660))],
    # the last picture opens on Riccardo's face and widens until the three of them are there
    "cta": [(0, "foto", at(*P["centro"], 1.90, 700), at(*P["centro"], 1.70, 700)),
            (1, None, at(*P["centro"], 1.55, 700), at(*P["centro"], 1.35, 700)),
            (2, None, at(*P["centro"], 1.25, 690), (0.50, 0.50, 1.00))],
    "outro": outro_fine((0.50, 0.50, 1.00)),
}
SPEC = dict(BASE,
            work="/home/claude/v5/work/s1e12", stem="s1e12", lines=S1E12, caps=CAPS_S1E12,
            src="Lo sconosciuto nelle foto · 12", src_screen="Lo sconosciuto nelle foto · 12",
            series=("Lo sconosciuto nelle foto", 12),
            set=PICS["scatola"], pics=PICS, shots=SHOTS,
            music_stop=("t2", 0, -0.10),                          # from here only the lullaby
            gap_after={"recap": 0.30, "cta": 1.1},
            trans_off=("cta", "outro"),
            sfx=[("recap", 0, 0.0, "sting", 0.26), ("hook", 0, 0.0, "page", 0.36), ("hook", 1, "punch", "heart", 0.42),
                 ("t1", 0, 0.0, "page", 0.28), ("t1", 3, "punch", "boom", 0.34),
                 ("t2", 0, -0.05, "ninna_s1e12", 0.40),               # its last note, the F, falls on «sfondo»
                 ("t4", 0, 0.75, "click", 0.34), ("cta", 0, -0.10, "shutter", 0.50),
                 ("outro", 0, 0.05, "ninna_s1e12b", 0.24), ("outro", 1, -0.04, "click", 0.20)],
            file="s1e12_sfondo")


def scene(key, u, ctx):
    pass
