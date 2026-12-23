"""Timbre touch-up for voice A (23/12/2026).

Emmanuele chose «voce A»: a synthetic voice (Qwen3-TTS VoiceDesign, nobody's real voice) that exists as one
10-second sample, voci/vito_a_ref.wav. New lines come from the Qwen3-TTS clone, which keeps the words and the
delivery but drifts in timbre («Non è come la voce a»). Seed-VC (github.com/Plachtaa/seed-vc, GPL-3.0, zero-shot
voice conversion) repaints each take with the timbre of that sample.

Input: in/<branch>/out_vivace/*.wav for every branch fetched by the workflow (NAMES = comma-separated take names to
keep; empty = all). Output: out_vc/<take name>.wav. STEPS = diffusion steps, CFG = inference-cfg-rate.
F0=true: the f0 model keeps the take's own intonation and moves its pitch to voice A's (auto f0 adjust).
SHARD/NSHARDS: this job's share of the takes when several jobs run in parallel.
"""
import argparse
import glob
import os
import sys
import time

REPO = os.environ["GITHUB_WORKSPACE"]
REF = os.path.join(REPO, "voci", "vito_a_ref.wav")
OUT = os.path.join(REPO, "out_vc")
os.makedirs(OUT, exist_ok=True)

sys.path.insert(0, "/tmp/seedvc")
os.chdir("/tmp/seedvc")            # seed-vc uses relative paths (configs/, checkpoints/)
import inference as I  # noqa: E402

cache = {}
_load = I.load_models
I.load_models = lambda a: cache["m"] if "m" in cache else cache.setdefault("m", _load(a))   # load the models once

names = [n.strip() for n in os.environ.get("NAMES", "").split(",") if n.strip()]
src = sorted(glob.glob(os.path.join(REPO, "in", "*", "out_vivace", "*.wav")))
if names:
    src = [p for p in src if os.path.basename(p)[:-4] in names]
steps = int(os.environ.get("STEPS") or 30)
cfg = float(os.environ.get("CFG") or 0.7)
f0 = (os.environ.get("F0") or "false").lower() == "true"
shard, nshards = int(os.environ.get("SHARD") or 0), int(os.environ.get("NSHARDS") or 1)
src = src[shard::nshards]                     # parallel jobs: each one takes every n-th take
print(f"{len(src)} take (parte {shard + 1} di {nshards}), riferimento {REF}, passi {steps}, cfg {cfg}, f0 {f0}",
      flush=True)
for p in src:
    name = os.path.basename(p)[:-4]
    a = argparse.Namespace(source=p, target=REF, output="/tmp/vc_out", diffusion_steps=steps, length_adjust=1.0,
                           inference_cfg_rate=cfg, f0_condition=f0, auto_f0_adjust=f0, semi_tone_shift=0,
                           checkpoint=None, config=None, fp16=False)
    t = time.time()
    I.main(a)
    os.replace(f"/tmp/vc_out/vc_{name}_vito_a_ref_1.0_{steps}_{cfg}.wav", os.path.join(OUT, f"{name}.wav"))
    print(f"{name}: {time.time() - t:.0f} s", flush=True)
