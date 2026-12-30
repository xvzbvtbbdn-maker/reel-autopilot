"""«Il prigioniero del Castello d'If» · Puntata 6. Testo: lines_if.IF06. Le inquadrature si scrivono sulle immagini definitive."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from if_common import spec  # noqa: E402
from lines_if import EPS, caps  # noqa: E402

PICS, SHOTS = {}, {}
SPEC = spec(6, EPS[6], caps(6), "if06_sacco", set=None, pics=PICS, shots=SHOTS)


def scene(key, u, ctx):
    pass
