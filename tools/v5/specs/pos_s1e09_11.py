"""Points on Gemini's pictures of puntate 9-11, as fractions (x, y) of the picture (28/12/2026). First values are guesses
from the request R23; they are measured on a grid when the pictures arrive.
P9-P11 are used by the shots, POS by bake_s1e09_11.py (where our handwriting goes)."""


def _g(px, py, w=756, h=1344):
    return (px / w, py / h)


P9 = dict(busta=(0.50, 0.36), scritta=(0.50, 0.33), viso=(0.45, 0.30), cornice=(0.50, 0.36), uomo=(0.62, 0.30),
          luca=_g(328, 392), ombre=_g(640, 300), pezzo=_g(368, 600), riga=(0.50, 0.38))
P10 = dict(foto=(0.50, 0.34), bimbo=(0.50, 0.36), bici=(0.50, 0.38), lago=(0.50, 0.38), riga1=(0.50, 0.30), riga2=(0.50, 0.42),
           viso_r=(0.50, 0.32), viso_e=_g(430, 400), mano_e=_g(405, 790), nota1=_g(376, 370), nota2=_g(380, 520),
           quad_a=((0.102, 0.172), (0.899, 0.170), (0.901, 0.835), (0.099, 0.835)),
           quad_b=((0.102, 0.172), (0.899, 0.170), (0.901, 0.835), (0.099, 0.835)))
P11 = dict(viso=(0.50, 0.33), madre=(0.50, 0.33), bimba=(0.50, 0.42), porta=_g(600, 420), foglio=_g(378, 580), parola=_g(356, 606),
           patto=_g(330, 448), palco=_g(660, 425), spalle=_g(172, 400), fratelli=(0.50, 0.33),
           viso_g=(0.50, 0.25), lettera=(0.50, 0.48))
B, R = (28, 46, 110), (34, 36, 46)
POS = {
    9: {},
    10: dict(ultima=[dict(text="Domani all'alba,", x=378 / 756, y=338 / 1344, size=0.0295, weight="ric", color=R, alpha=0.90, angle=1.6, seed=3),
                     dict(text="al pontile.", x=372 / 756, y=404 / 1344, size=0.0295, weight="ric", color=R, alpha=0.90, angle=1.2, seed=5),
                     dict(text="Ti dico chi sono.", x=380 / 756, y=520 / 1344, size=0.0285, weight="ric", color=R, alpha=0.92, angle=1.8, seed=8)]),
    11: dict(lettera=[dict(text="14 marzo 1999", x=452 / 756, y=466 / 1344, size=0.0165, weight="600", color=B, alpha=0.90, angle=1.6, seed=2),
                      dict(text="Oggi è nato tuo", x=364 / 756, y=538 / 1344, size=0.0270, weight="600", color=B, alpha=0.93, angle=1.8, seed=4)],
             parola=dict(text="fratello.", x=352 / 756, y=618 / 1344, size=0.0330, weight="600", color=B, angle=2.0, seed=4),
             righe=[(300 / 756, 520 / 756, 702 / 1344, -0.02), (300 / 756, 480 / 756, 742 / 1344, -0.02), (296 / 756, 520 / 756, 784 / 1344, -0.02),
                    (400 / 756, 520 / 756, 846 / 1344, -0.05)]),
}


# puntata 12 (R24, parte B): guesses, measured when the pictures arrive
P12 = dict(etichetta=(0.50, 0.36), lettera=(0.50, 0.38), riga1=(0.50, 0.32), riga2=(0.50, 0.44), mano=(0.50, 0.42), visi=(0.50, 0.33),
           spalla=(0.50, 0.42), macchina=(0.50, 0.55), tre=(0.50, 0.33), ric_lato=(0.80, 0.33), presa=(0.50, 0.34), centro=(0.50, 0.33))
