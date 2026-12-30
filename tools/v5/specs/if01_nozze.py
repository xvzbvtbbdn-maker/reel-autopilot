"""«Il prigioniero del Castello d'If» · Puntata 1 «Il giorno delle nozze» (1/1/2027 13:00). Testo: lines_if.IF01.
Nove immagini in soggettiva di Gemini, una per battuta: l'anello, il porto, Mercedes, i due in disparte, i gendarmi, le
manette, lei che grida, il magistrato, la fortezza."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from if_common import at, g, outro_shots, pic, ring, spec  # noqa: E402,F401
from lines_if import EPS, caps  # noqa: E402

PICS = {"anello": pic("ep01_s1_anello"), "mercedes": pic("ep01_s2_mercedes"), "porto": pic("ep01_s3_porto"),
        "due": pic("ep01_s4_traditori"), "porta": pic("ep01_s5_porta"), "manette": pic("ep01_s6_manette"),
        "grida": pic("ep01_s7_mercedes_lacrime"), "magistrato": pic("ep01_s8_villefort"), "chiusa": pic("ep01_s8_intatta"), "barca": pic("ep01_s9_barca_if")}
P = dict(anello=g(443, 571), viso_m=g(543, 212), viso=g(399, 400), nave=g(315, 448), mano=g(486, 788), due=g(396, 344),
         contabile=g(505, 348), pescatore=g(287, 340), capo=g(374, 402), dito=g(298, 402), polsi=g(392, 545), destro=g(597, 612),
         lei=g(362, 348), lui=g(520, 272), giudice=g(370, 326), busta=g(299, 611), fiamma=g(340, 680), forte=g(421, 353),
         catene=g(367, 951))

SHOTS = {
    # first frame: the ring going on her finger, close up; on «mi arrestano» the same hands are in irons (seen again in t5)
    "hook": [(0, "anello", at(*P["anello"], 1.75, 700), at(*P["anello"], 1.45, 720)),
             (1, "manette", at(*P["polsi"], 1.42, 760), at(*P["polsi"], 1.62, 760))],
    "t1": [(0, "porto", at(*P["nave"], 1.10, 620), at(*P["nave"], 1.16, 620)),
           (1, None, at(*P["mano"], 1.50, 800), at(*P["mano"], 1.56, 780)),
           (2, None, at(*P["nave"], 1.45, 640), at(*P["nave"], 1.62, 640))],
    "t2": [(0, "mercedes", at(*P["viso"], 1.12, 640), at(*P["viso"], 1.22, 640)),
           (1, None, at(*P["viso"], 1.70, 650), at(*P["viso"], 1.95, 650))],
    "t3": [(0, "due", (0.50, 0.46, 1.06), at(*P["due"], 1.18, 620)),
           (2, None, at(*P["contabile"], 1.95, 640), at(*P["contabile"], 2.05, 640)),
           (3, None, at(*P["pescatore"], 1.95, 640), at(*P["pescatore"], 2.05, 640)),
           (4, None, at(*P["due"], 1.45, 640), at(*P["due"], 1.62, 640))],
    "t4": [(0, "porta", (0.50, 0.46, 1.06), at(*P["capo"], 1.18, 640)),
           (2, None, at(*P["capo"], 1.60, 640), at(*P["capo"], 1.72, 640)),
           (3, None, at(*P["dito"], 2.30, 680), at(*P["dito"], 2.60, 680))],
    "t5": [(0, "manette", at(*P["polsi"], 1.10, 760), at(*P["polsi"], 1.18, 760)),
           (1, None, at(*P["destro"], 1.75, 760), at(*P["destro"], 1.85, 760)),
           (3, None, at(*P["polsi"], 1.05, 740), at(*P["polsi"], 1.00, 740), {"desat": 0.25})],
    "t6": [(0, "grida", at(*P["lei"], 1.10, 600), at(*P["lei"], 1.22, 600)),
           (1, None, at(*P["lei"], 1.85, 680), at(*P["lei"], 2.00, 680)),
           (2, None, at(*P["lui"], 2.15, 660), at(*P["lui"], 2.45, 660))],
    # the envelope is whole until «e la brucia» (second version painted from the same picture)
    "t7": [(0, "chiusa", (0.50, 0.46, 1.06), at(*P["giudice"], 1.18, 600)),
           (1, None, at(*P["busta"], 1.60, 720), at(*P["busta"], 1.70, 720)),
           (3, None, at(*P["giudice"], 1.85, 660), at(*P["giudice"], 2.10, 660)),
           (5, "magistrato", at(*P["fiamma"], 1.90, 760), at(*P["fiamma"], 2.20, 760))],
    "cta": [(0, "barca", at(*P["catene"], 1.70, 860), at(*P["catene"], 1.60, 860)),
            (2, None, at(*P["catene"], 1.40, 980), at(0.50, P["catene"][1], 1.20, 1060)),
            (3, None, (0.50, 0.46, 1.06), at(*P["forte"], 1.20, 620)),
            (5, None, at(*P["forte"], 1.55, 640), at(*P["forte"], 1.85, 640), {"desat": 0.25})],
    "outro": outro_shots(at(*P["forte"], 1.25, 470), 2),
}

SPEC = spec(1, EPS[1], caps(1), "if01_nozze", set=PICS["anello"], pics=PICS, shots=SHOTS,
            heartbeat_at=("t4", 1, 0.0), music_stop=("cta", 5, -0.08),
            sfx=[("hook", 0, 0.0, "bell", 0.30), ("hook", 1, 0.0, "chain", 0.42), ("hook", 1, "punch", "boom", 0.36),
                 ("t1", 0, 0.0, "mare", 0.26), ("t2", 0, 0.0, "whoosh_soft", 0.18), ("t3", 0, 0.0, "whoosh_low", 0.20),
                 ("t3", 5, "punch", "swell_dark", 0.26),
                 ("t4", 0, 0.0, "impact", 0.42), ("t4", 0, 0.05, "creak", 0.24), ("t4", 3, "punch", "boom", 0.30),
                 ("t5", 0, 0.0, "chain", 0.36), ("t5", 0, 0.45, "lock", 0.34), ("t5", 3, "punch", "heart", 0.38),
                 ("t6", 0, 0.0, "whoosh_low", 0.20), ("t6", 2, "punch", "boom", 0.42),
                 ("t7", 1, 0.0, "page", 0.28), ("t7", 5, 0.0, "fire", 0.42),
                 ("cta", 0, 0.0, "mare", 0.34), ("cta", 3, 0.0, "thunder", 0.34), ("cta", 5, "punch", "boom", 0.52),
                 ("outro", 0, 0.0, "sting", 0.24), ("outro", 1, -0.04, "click", 0.22)])


def scene(key, u, ctx):
    pass
