"""«Il prigioniero del Castello d'If» · Puntata 9. Testo: lines_if.IF09. Le inquadrature si scrivono sulle immagini definitive."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from if_common import spec  # noqa: E402
from lines_if import EPS, caps  # noqa: E402

PICS, SHOTS = {}, {}
SPEC = spec(9, EPS[9], caps(9), "if09_anello", set=None, pics=PICS, shots=SHOTS)


def scene(key, u, ctx):
    pass
