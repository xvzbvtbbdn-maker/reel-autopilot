"""Reel lines with the «vivace» voice (19/12/2026 10:48, Emmanuele: «Ragazzo molto vivace il 2 mi piace»).

The voice is synthetic: Qwen3-TTS VoiceDesign made it from a written description (sample «Q1_ragazzo_allegro», seed 11),
so no real person is cloned. To keep it identical in every reel, each line is generated with Qwen3-TTS 12Hz 1.7B Base
(Apache 2.0) cloning that sample in ICL mode (reference audio + its exact text). Input: env JOBS = JSON list of
{"name", "text", "takes", "seed0"}; output: <name>.wav, <name>_take1.wav, ... in out_vivace/.
"""
import json
import os
import time

import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

REF = "voci/vivace_ref.wav"
REF_TEXT = ("La palestra guadagna di più quando tu non ci vai? Puoi pagarla così: più di settanta dollari al mese, "
            "oppure dieci per ogni ingresso.")
jobs = json.loads(os.environ["JOBS"])
os.makedirs("out_vivace", exist_ok=True)
torch.set_num_threads(os.cpu_count() or 4)
t0 = time.time()
model = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cpu", dtype=torch.float32,
                                      attn_implementation="sdpa")
prompt = model.create_voice_clone_prompt(ref_audio=REF, ref_text=REF_TEXT, x_vector_only_mode=False)
print(f"modello e voce pronti in {time.time() - t0:.0f} s", flush=True)
for j in jobs:
    for k in range(int(j.get("takes", 2))):
        t1 = time.time()
        torch.manual_seed(int(j.get("seed0", 100)) + 17 * k)
        wavs, sr = model.generate_voice_clone(text=j["text"], language="Italian", voice_clone_prompt=prompt)
        name = j["name"] + ("" if k == 0 else f"_take{k}")
        sf.write(f"out_vivace/{name}.wav", wavs[0], sr)
        print(f"{name}: {len(wavs[0]) / sr:.1f} s in {time.time() - t1:.0f} s", flush=True)
