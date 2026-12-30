"""«Il prigioniero del Castello d'If» · Puntata 8. Testo: lines_if.IF08. Le inquadrature si scrivono sulle immagini definitive."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from if_common import spec  # noqa: E402
from lines_if import EPS, caps  # noqa: E402

PICS, SHOTS = {}, {}
SPEC = spec(8, EPS[8], caps(8), "if08_ritorno", set=None, pics=PICS, shots=SHOTS)


def scene(key, u, ctx):
    pass
