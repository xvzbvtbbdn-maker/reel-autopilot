"""Free Italian voice samples on the runner (19/12/2026, Emmanuele: «vorrei capire se ci sono altre voci gratuite
italiane e se possono essere felici e giovanili»).

Qwen3-TTS 12Hz 1.7B VoiceDesign (Apache 2.0, Italian among its 10 languages): a NEW synthetic voice made from a written
description, so nobody's real voice is cloned. Input: env JOBS = JSON list of {"name", "text", "instruct"}; output:
one WAV per job in out_voci/, pushed to the branch «prove-voci» (synthetic voices and public reel lines only).
"""
import json
import os
import time

import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

jobs = json.loads(os.environ["JOBS"])
os.makedirs("out_voci", exist_ok=True)
torch.set_num_threads(os.cpu_count() or 4)
t0 = time.time()
model = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu",
                                      dtype=torch.float32, attn_implementation="sdpa")
print(f"modello caricato in {time.time() - t0:.0f} s", flush=True)
for j in jobs:
    t1 = time.time()
    torch.manual_seed(int(j.get("seed", 1234)))
    wavs, sr = model.generate_voice_design(text=j["text"], language="Italian", instruct=j["instruct"])
    sf.write(f"out_voci/{j['name']}.wav", wavs[0], sr)
    print(f"{j['name']}: {len(wavs[0]) / sr:.1f} s di audio in {time.time() - t1:.0f} s", flush=True)
