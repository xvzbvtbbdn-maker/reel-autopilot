"""Voice A continuity test (23/12/2026): new lines of d38 (t2-t4) in voice A, after the sample Emmanuele picked."""
import os
import sys

sys.path.insert(0, "/home/claude/v5")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines_2512 import D38  # noqa: E402

SPEC = dict(
    work="/home/claude/v5/work/d38f0", stem="d38f_prova", lines={k: D38[k] for k in ("t2", "t3", "t4")},
    voice="a", voice_chain="a", ref_hz=115.7,   # pitch of the sample Emmanuele chose
    rate_target=6.5,                            # 23/12 20:37 «la cadenza è troppo lenta»: a bit faster than the sample (6.06)
    pause_shape=True, pause_comma=0.24, pause_stop=0.28,   # a little shorter than the sample's 0.28-0.31 s
    lv_max=22,
    # no pitch shift: Seed-VC's own pitch for A's timbre (~1.4 st lower) measured closer to A than any shift
    sim_ref="/home/claude/prova_metodo/voci_nuove/round2/out_voci/R2_s31.wav", sim_floor=0.90,
    out_dir="/home/claude/prova_metodo/reel/render", file="d38f0_prova",
)
