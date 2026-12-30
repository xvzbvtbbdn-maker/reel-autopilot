"""Points on Gemini's pictures of puntate 9-11, as fractions (x, y) of the picture (28/12/2026). First values are guesses
from the request R23; they are measured on a grid when the pictures arrive.
P9-P11 are used by the shots, POS by bake_s1e09_11.py (where our handwriting goes)."""


def _g(px, py, w=756, h=1344):
    return (px / w, py / h)


# measured on the pictures of R24 (30/12/2026)
P9 = dict(busta=_g(375, 500), scritta=_g(362, 440), viso=_g(405, 400), cornice=_g(378, 530), uomo=_g(570, 405),
          luca=_g(328, 392), ombre=_g(640, 300), pezzo=_g(368, 600), riga=_g(305, 455))
P10 = dict(foto=_g(378, 490), bimbo=_g(462, 520), bici=_g(275, 590), lago=_g(378, 480), riga1=_g(378, 400), riga2=_g(378, 590),
           viso_r=_g(370, 400), viso_e=_g(430, 400), mano_e=_g(405, 790), nota1=_g(376, 370), nota2=_g(380, 520),
           quad_a=(_g(52, 237), _g(704, 237), _g(704, 727), _g(52, 727)),
           quad_b=(_g(52, 236), _g(704, 236), _g(704, 727), _g(52, 727)))
P11 = dict(viso=_g(400, 480), occhi=_g(340, 500), madre=_g(420, 400), bimba=_g(450, 520), porta=_g(600, 420), foglio=_g(378, 580), parola=_g(356, 606),
           patto=_g(330, 448), palco=_g(660, 425), spalle=_g(172, 400), fratelli=_g(385, 330),
           viso_g=_g(380, 290), lettera=_g(380, 665))
B, R = (28, 46, 110), (34, 36, 46)
POS = {
    9: dict(fuoco=[dict(text="Per Luca.", x=352 / 756, y=424 / 1344, size=0.0375, weight="600", color=B, alpha=0.92, angle=10.0, seed=2),
                   dict(text="Dopo.", x=379 / 756, y=484 / 1344, size=0.0285, weight="600", color=B, alpha=0.92, angle=10.0, seed=5)],
            pezzo=[dict(text="Quell'uomo,", x=262 / 756, y=390 / 1344, size=0.0300, weight="600", color=B, alpha=0.93, angle=2.2, seed=3),
                   dict(text="nelle tue foto,", x=306 / 756, y=458 / 1344, size=0.0300, weight="600", color=B, alpha=0.93, angle=1.8, seed=4),
                   dict(text="ce l'ho messo io.", x=292 / 756, y=530 / 1344, size=0.0300, weight="600", color=B, alpha=0.95, angle=2.0, seed=6)],
            pezzo_righe=[(330 / 756, 500 / 756, 338 / 1344, -0.02), (118 / 756, 330 / 756, 604 / 1344, -0.02)]),
    10: dict(retro=[dict(text="Sei anni.", x=250 / 756, y=335 / 1344, size=0.0330, weight="600", color=B, alpha=0.93, angle=1.6, seed=2),
                    dict(text="Oggi ha nuotato da solo.", x=372 / 756, y=418 / 1344, size=0.0330, weight="600", color=B, alpha=0.93, angle=1.4, seed=5),
                    dict(text="E tu c'eri.", x=430 / 756, y=590 / 1344, size=0.0420, weight="600", color=B, alpha=0.95, angle=2.2, seed=8)],
             ultima=[dict(text="Domani all'alba,", x=378 / 756, y=338 / 1344, size=0.0295, weight="ric", color=R, alpha=0.90, angle=1.6, seed=3),
                     dict(text="al pontile.", x=372 / 756, y=404 / 1344, size=0.0295, weight="ric", color=R, alpha=0.90, angle=1.2, seed=5),
                     dict(text="Ti dico chi sono.", x=380 / 756, y=520 / 1344, size=0.0285, weight="ric", color=R, alpha=0.92, angle=1.8, seed=8)]),
    12: dict(scatola=[dict(text="per quando", x=374 / 756, y=425 / 1344, size=0.0330, weight="600", color=(30, 34, 58), alpha=0.92, angle=2.0, seed=3),
                      dict(text="non ci sarò più", x=378 / 756, y=500 / 1344, size=0.0330, weight="600", color=(30, 34, 58), alpha=0.92, angle=2.0, seed=6)],
             lettera=[dict(text="Nella scatola ho messo", x=378 / 756, y=362 / 1344, size=0.0235, weight="600", color=B, alpha=0.93, angle=1.4, seed=2),
                      dict(text="solo le foto dove c'è lui.", x=380 / 756, y=416 / 1344, size=0.0235, weight="600", color=B, alpha=0.93, angle=1.2, seed=5),
                      dict(text="Sapevo che lo", x=378 / 756, y=520 / 1344, size=0.0265, weight="600", color=B, alpha=0.95, angle=1.6, seed=4),
                      dict(text="avresti trovato.", x=382 / 756, y=580 / 1344, size=0.0265, weight="600", color=B, alpha=0.95, angle=1.4, seed=7)]),
    11: dict(giorgio_righe=[(258 / 756, 505 / 756, y / 1344, -0.012) for y in (585, 620, 655, 690, 725)] + [(258 / 756, 400 / 756, 760 / 1344, -0.012)],
             lettera=[dict(text="14 marzo 1999", x=452 / 756, y=466 / 1344, size=0.0165, weight="600", color=B, alpha=0.90, angle=1.6, seed=2),
                      dict(text="Oggi è nato tuo", x=364 / 756, y=538 / 1344, size=0.0270, weight="600", color=B, alpha=0.93, angle=1.8, seed=4)],
             parola=dict(text="fratello.", x=352 / 756, y=618 / 1344, size=0.0330, weight="600", color=B, angle=2.0, seed=4),
             righe=[(300 / 756, 520 / 756, 702 / 1344, -0.02), (300 / 756, 480 / 756, 742 / 1344, -0.02), (296 / 756, 520 / 756, 784 / 1344, -0.02),
                    (400 / 756, 520 / 756, 846 / 1344, -0.05)]),
}


P12 = dict(etichetta=_g(378, 462), lettera=_g(378, 460), riga1=_g(378, 392), riga2=_g(380, 550), mano=_g(410, 620), visi=_g(385, 470),
           spalla=_g(620, 760), macchina=_g(210, 860), tre=_g(415, 500), ric_lato=_g(600, 500), presa=_g(385, 510), centro=_g(385, 600))
