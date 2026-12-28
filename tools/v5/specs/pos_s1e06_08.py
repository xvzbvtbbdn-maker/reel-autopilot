"""Points on Gemini's pictures of puntate 6-8, as fractions (x, y) of the picture, measured on a grid (28/12/2026).
P6-P8 are used by the shots, POS by bake_s1e06_08.py (where our signs and handwriting go)."""


def _g(px, py, w=756, h=1344, ox=0, oy=0):
    return ((px - ox) / w, (py - oy) / h)


LAB = dict(w=693, h=1232, ox=31, oy=44)                # our crop of ep06_s4 (paper border cut away)
FUGA = dict(w=732, h=1301, ox=12, oy=20)               # our crop of ep07_s2
CAD = 400                                              # ep07_caduto starts here (px of our crop of ep07_s2)

P6 = dict(sign=(1 - 432 / 756, 0.2385), uomo=(1 - 188 / 756, 0.470),
          luca=_g(232, 640), vetro=_g(480, 560), lui=_g(568, 562), coppia=_g(520, 543),
          viso_sito=(0.497, 0.437), nome=(0.330, 0.578), erre=(0.098, 0.5775),
          insegna=_g(192, 378, **LAB), porta=_g(186, 610, **LAB),
          foglio=_g(379, 330), foto=_g(378, 588), elena=_g(378, 584))
P7 = dict(occhi=_g(328, 492), lui=_g(682, 760, **FUGA), porta=_g(190, 560, **FUGA), insegna=_g(192, 378, **FUGA),
          caduto=((391 - 12) / 732, (1112 - 20 - CAD) / 1301), foto=_g(400, 352),
          ric=_g(424, 484), visi=_g(376, 498), data=(0.50, 0.415), scritta=(0.50, 0.350),
          quad_a=tuple(_g(*p) for p in ((77, 231), (680, 229), (681, 1122), (75, 1123))),
          quad_b=tuple(_g(*p) for p in ((77, 231), (680, 229), (681, 1122), (75, 1123))))
R0, DR, RN = 323.4 / 1344, 25.77 / 1344, 18            # register: centre of the first row, step, rows written
_yk = R0 + (RN - 1) * DR
P8 = dict(riga=(0.470, _yk), nipote=(0.597, _yk), firma=(0.376, _yk), ora=(0.7685, 0.430), alto=0.290, basso=0.520,
          penna=_g(478, 738), elena=_g(362, 372), scritta=_g(355, 420), perluca=_g(345, 398), viso_g=_g(378, 372), viso_i=_g(376, 366))

_G = [26, 27, 28, 29, 30, 31] + list(range(1, 13))
_O = ["10:30", "11:00", "10:15", "10:40", "15:10", "11:20", "10:30", "10:05", "11:10", "10:30", "14:50", "10:20", "11:00", "10:30",
      "10:45", "15:00", "10:10", "10:30"]
ROWS = [(f"{d}/{10 if i < 6 else 11}", "Riccardo Fabbri", "nipote", o) for i, (d, o) in enumerate(zip(_G, _O))]

POS = {
    6: dict(pannello_g=((142, 213), (722, 213), (722, 428), (142, 428)),                         # the van's panel, above his cap
            pannello_l=((423, 501), (524, 500), (522, 535), (421, 535)),
            cartello=[dict(text="Chiuso", x=379 / 756, y=296 / 1344, size=0.042, weight="ric", color=(24, 24, 30), alpha=0.94, angle=1.2, seed=3),
                      dict(text="per lutto.", x=380 / 756, y=370 / 1344, size=0.042, weight="ric", color=(24, 24, 30), alpha=0.94, angle=1.0, seed=4)],
            torcia=dict(foglio=(379 / 756, 326 / 1344, 0.335, 0.098), foto=(378 / 756, 590 / 1344, 0.335, 0.108),
                        foto_box=(205 / 756, 470 / 1344, 552 / 756, 716 / 1344)),
            viso=(0.500, 0.262, 0.385)),
    7: dict(retro=[dict(text="L'ultima volta.", x=0.500, y=0.300, size=0.046, weight="ric", color=(38, 40, 52), alpha=0.88, angle=2.0, seed=2),
                   dict(text="12 novembre", x=0.520, y=0.415, size=0.040, weight="ric", color=(38, 40, 52), alpha=0.88, angle=1.2, seed=6)],
            caduto=CAD),
    8: dict(busta=[dict(text="Per Luca.", x=338 / 756, y=392 / 1344, size=0.040, weight="600", color=(28, 46, 110), alpha=0.92, angle=10.4, seed=2),
                   dict(text="Dopo.", x=364 / 756, y=462 / 1344, size=0.032, weight="600", color=(28, 46, 110), alpha=0.92, angle=10.4, seed=5)],
            giorgio=[dict(text="Per Luca.", x=402 / 756, y=682 / 1344, size=0.0215, weight="600", color=(28, 46, 110), alpha=0.92, angle=26.4, seed=2)],
            registro=dict(cols=(0.2017, 0.3757, 0.597, 0.7685), y0=R0, dy=DR, rows=ROWS, size=0.0127, head=297 / 1344)),
}
