"""Voice A test 3 (23/12/2026 21:00, «È veramente tanto metallica / anche la pronuncia non è precisa»): new lines of d38
cloned straight from the sample as Emmanuele heard it (voice «a2»): no voice conversion, almost no time stretch."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines_2512 import D38  # noqa: E402

HEARD = "/home/claude/prova_metodo/voci_nuove/R2_s31_ritmo.wav"
SPEC = dict(
    work="/home/claude/v5/work/d38h", stem="d38h_prova", lines={k: D38[k] for k in ("t2", "t3", "t4")},
    voice="a2", ref_hz=115.7, sim_ref=HEARD, rank_sim=True, lv_max=22,
    rate_target=6.5,                                     # «la cadenza è troppo lenta» (sample: 6.06)
    pause_shape=True, pause_comma=0.24, pause_stop=0.28,
    eq_match=HEARD,                                      # same tonal balance as the sample he heard
    out_dir="/home/claude/prova_metodo/reel/render", file="d38h_prova",
)
