"""Voice A test 4 (21:23 «ancora meno metallica e leggermente più vivace»); was test 3 (23/12/2026 21:00, «È veramente tanto metallica / anche la pronuncia non è precisa»): new lines of d38
cloned straight from the sample as Emmanuele heard it (voice «a2»): no voice conversion, almost no time stretch."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines_2512 import D38  # noqa: E402

HEARD = "/home/claude/prova_metodo/voci_nuove/R2_s31_ritmo.wav"
SPEC = dict(
    work="/home/claude/v5/work/d38k_prova_eq", stem="d38k_prova", lines={k: D38[k] for k in ("t2", "t3", "t4")},
    voice="a3", ref_hz=115.7, band=(-3.0, 3.5), sim_ref=HEARD, rank="lively_close", sim_margin=0.025, lv_max=22,
    voice_chain="a", tempo_tol=0.04,                   # finish like the sample; no stretch if within 4%
    rate_target=6.5,                                     # «la cadenza è troppo lenta» (sample: 6.06)
    pause_shape=True, pause_comma=0.24, pause_stop=0.28,
    eq_match="/home/claude/prova_metodo/ref_pulito/psola_fin.wav", eq_max_db=3.0, eq_fmax=4000.0,
    out_dir="/home/claude/prova_metodo/reel/render", file="d38k_prova_eq",
)
