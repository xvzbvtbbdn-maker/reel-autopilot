"""«Il prigioniero del Castello d'If» · Puntata 8 «Il ritorno» (3/1/2027 18:30). Testo: lines_if.IF08. Punti in P misurati sui disegni di
Gemini (756x1344, senza la cornice di carta). Sagome dei tre uomini e buio in basso: contenuti/castello_if/ritocchi/ritocchi8.py."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from if_common import at, g, outro_shots, pic, ring, spec  # noqa: E402,F401
from lines_if import EPS, caps  # noqa: E402

PICS = {"tesoro": pic("ep07_s9_tesoro"), "stretta": pic("ep08_s1_stretta"), "specchio": pic("ep08_s2_specchio"),
        "banchiere": pic("ep08_s3_banchiere"), "procuratore": pic("ep08_s4_procuratore"), "generale": pic("ep08_s5_generale"), "moglie": pic("ep08_s5_moglie"), "sagome": pic("ep08_s7_sagome"),
        "volta": pic("ep08_s6_si_volta"), "ridono": pic("ep08_s7_ridono"), "ventaglio": pic("ep08_s8_ventaglio"),
        "riconosce": pic("ep08_s9_riconosce")}
P = dict(oro=g(380, 730), mani=g(400, 590), generale=g(258, 305), medaglie=g(335, 575), cravatta=g(380, 670), viso=g(380, 390), bocca=g(380, 440),
         lampadario=g(505, 150), tre=g(375, 350), banca=g(395, 290), giudice=g(385, 290), guanti=g(385, 880), coppia=g(400, 400), lei=g(405, 395),
         occhi6=g(405, 385), croce=g(410, 640), uno=g(178, 372), due=g(575, 340), ventaglio=g(446, 590), occhi=g(383, 430), labbra=g(383, 580))

SHOTS = {
    "recap": [(0, "tesoro", at(*P["oro"], 1.15, 820), at(*P["oro"], 1.22, 820), {"desat0": 0.90, "desat": 0.90}),
              (1, None, at(*P["oro"], 1.60, 740), at(*P["oro"], 1.72, 740), {"desat0": 0.90, "desat": 0.90})],
    # first frame: the two hands, white glove and gold braid; then the man they belong to
    "hook": [(0, "stretta", at(*P["mani"], 1.25, 720), at(*P["mani"], 1.42, 720)),
             (1, "generale", at(*P["generale"], 2.00, 620), at(*P["generale"], 2.35, 620))],
    "t1": [(0, "specchio", at(*P["cravatta"], 1.90, 700), at(*P["cravatta"], 1.78, 700)),
           (1, None, (0.50, 0.46, 1.04), (0.50, 0.42, 1.12)),
           (2, None, at(*P["bocca"], 2.00, 680), at(*P["bocca"], 2.15, 680)),
           (3, None, at(*P["viso"], 1.30, 620), at(*P["viso"], 1.36, 620)),
           (4, None, at(*P["viso"], 1.60, 640), at(*P["viso"], 1.85, 640))],
    # the three men are only dark shapes in the lit room, until he names them one by one
    "t2": [(0, "sagome", at(*P["lampadario"], 1.90, 560), at(*P["lampadario"], 1.70, 560)),
           (1, None, at(*P["tre"], 1.30, 700), at(*P["tre"], 1.45, 700)),
           (3, "banchiere", (0.50, 0.42, 1.10), at(*P["banca"], 1.20, 620)),
           (4, None, at(*P["banca"], 1.85, 640), at(*P["banca"], 2.05, 640))],
    "t3": [(0, "procuratore", (0.50, 0.42, 1.10), at(*P["giudice"], 1.20, 620)),
           (1, None, at(*P["guanti"], 1.90, 720), at(*P["guanti"], 2.05, 720)),
           (3, None, at(*P["giudice"], 1.90, 640), at(*P["giudice"], 2.20, 640))],
    "t4": [(0, "generale", at(*P["generale"], 1.75, 560), at(*P["generale"], 1.85, 560)),
           (1, None, at(*P["medaglie"], 2.40, 700), at(*P["medaglie"], 2.55, 700)),
           (2, "moglie", (0.50, 0.36, 1.06), at(*P["coppia"], 1.20, 660))],
    "t5": [(0, "volta", (0.50, 0.46, 1.04), at(*P["lei"], 1.16, 620)),
           (1, None, at(*P["croce"], 2.45, 660), at(*P["croce"], 2.70, 660)),
           (2, None, at(*P["lei"], 1.90, 640), at(*P["lei"], 2.20, 640))],
    "t6": [(0, "ridono", (0.50, 0.40, 1.08), at(*P["tre"], 1.18, 640)),
           (1, None, at(*P["uno"], 2.10, 640), at(*P["uno"], 2.22, 640)),
           (2, None, at(*P["due"], 2.10, 640), at(*P["due"], 2.22, 640)),
           (3, None, at(*P["tre"], 1.40, 640), at(*P["tre"], 1.28, 640), {"desat": 0.40})],
    "t7": [(0, "volta", at(*P["occhi6"], 2.35, 640), at(*P["occhi6"], 2.60, 640)),
           (1, "ventaglio", (0.50, 0.46, 1.04), at(*P["ventaglio"], 1.18, 760)),
           (2, "riconosce", at(*P["occhi"], 1.12, 660), at(*P["occhi"], 1.24, 660)),
           (3, None, at(*P["labbra"], 2.10, 700), at(*P["labbra"], 2.45, 700))],
    "cta": [(0, "riconosce", at(*P["occhi"], 1.60, 660), at(*P["occhi"], 1.78, 660)),
            (1, "specchio", at(*P["viso"], 1.95, 640), at(*P["viso"], 2.12, 640)),
            (2, "generale", at(*P["generale"], 2.00, 620), at(*P["generale"], 2.45, 620), {"desat": 0.30})],
    "outro": outro_shots(at(*P["generale"], 1.25, 560), 9),
}

SPEC = spec(8, EPS[8], caps(8), "if08_ritorno", set=PICS["stretta"], pics=PICS, shots=SHOTS,
            heartbeat_at=("t7", 0, 0.0), music_stop=("t5", 0, -0.08), gaps={"hook": 0.50, "t1": 0.45, "t3": 0.50, "t4": 0.65, "t5": 0.90, "t6": 0.60, "t7": 0.80, "cta": 0.80},
            sfx=[("recap", 0, 0.0, "oro", 0.26), ("hook", 0, 0.0, "salone", 0.30), ("hook", 1, "punch", "heart", 0.42),
                 ("t1", 0, 0.0, "whoosh_low", 0.18), ("t1", 4, "punch", "boom", 0.32), ("t2", 0, 0.0, "salone", 0.30),
                 ("t3", 3, "punch", "boom", 0.30), ("t4", 0, 0.0, "salone", 0.24), ("t5", 2, "punch", "boom", 0.52),
                 ("t6", 0, 0.0, "salone", 0.32), ("t7", 1, 0.10, "ventaglio", 0.60), ("cta", 2, "punch", "boom", 0.52),
                 ("outro", 0, 0.0, "sting", 0.24), ("outro", 1, -0.04, "click", 0.22)])


def scene(key, u, ctx):
    pass
