"""L'eredità di nonno Ettore, puntata 2."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines_serie import E02  # noqa: E402

SPEC = dict(
    work="/home/claude/v5/work/e02", stem="e02_eredita", lines=E02,
    voice="a3", voice_target=40.0, tempo_above=40.5,      # stories: 30-40 s
    out_dir="/home/claude/serie/render", file="e02_eredita",
)
