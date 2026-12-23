"""Reel lines with the «vivace» voice (19/12/2026 10:48, Emmanuele: «Ragazzo molto vivace il 2 mi piace»).

The voice is synthetic: Qwen3-TTS VoiceDesign made it from a written description (sample «Q1_ragazzo_allegro», seed 11),
so no real person is cloned. To keep it identical in every reel, each line is generated with Qwen3-TTS 12Hz 1.7B Base
(Apache 2.0) cloning that sample in ICL mode (reference audio + its exact text). Input: env JOBS = JSON list of
{"name", "text", "takes", "seed0", "gen"}; output: <name>.wav, <name>_take1.wav, ... and _log.json in out_vivace/.

22/12/2026: Emmanuele says the voice «ogni tanto si mangia le parole». "gen" picks the sampling: "default" = the
library defaults used until 22/12 (temperature 0.9, top_p 1.0, top_k 50); "precisa" = tighter sampling, fewer skipped
syllables; or a dict of generate() kwargs. A kwarg the library refuses is dropped and logged, never fatal.
"""
import json
import os
import time

import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

VOICES = {
    # 19/12: «Ragazzo molto vivace il 2 mi piace» (VoiceDesign sample Q1, seed 11)
    "vivace": ("voci/vivace_ref.wav",
               "La palestra guadagna di più quando tu non ci vai? Puoi pagarla così: più di settanta dollari al mese, "
               "oppure dieci per ogni ingresso."),
    # 23/12 18:43: «La voce a». A new synthetic voice (VoiceDesign, prompt «Italian male narrator in his twenties
    # with a low, warm, round baritone voice…», seed 31), picked among 16 for its general traits (pitch, range,
    # warmth, pauses, pace) close to the ElevenLabs test; nobody's voice is cloned. Long pauses capped at 0.36 s.
    "a": ("voci/vito_a_ref.wav",
          "Un regalo, o lo stesso regalo con un omaggio: quale vale di più? Sembra ovvio: più cose, più valore."),
    # 23/12 21:00: the same sample exactly as Emmanuele heard and chose it (pauses capped, warmer, x1.2 faster):
    # cloning from this one copies its quick cadence too, so the lines need no time stretch (no metallic sound)
    # and no voice conversion (which blurred the pronunciation).
    "a2": ("voci/vito_a_ref_sentita.wav",
           "Un regalo, o lo stesso regalo con un omaggio: quale vale di più? Sembra ovvio: più cose, più valore."),
    # 23/12 21:23 «ancora meno metallica e leggermente più vivace»: the same x1.2 sample made with Praat's PSOLA
    # (cleaner than the phase vocoder: harmonicity 11.6 against 11.5 dB, 0.994 like the one he heard) + same finish.
    "a3": ("voci/vito_a_ref_pulita.wav",
           "Un regalo, o lo stesso regalo con un omaggio: quale vale di più? Sembra ovvio: più cose, più valore."),
}
VOICE = os.environ.get("VOICE") or "a3"   # 23/12 21:38: «PERFETTA» (test 4) -> voice A from the clean sample
REF, REF_TEXT = VOICES[VOICE]
PROFILES = {
    "default": {},
    "precisa": dict(temperature=0.75, top_p=0.9, top_k=40, repetition_penalty=1.05,
                    subtalker_temperature=0.75, subtalker_top_p=0.9, subtalker_top_k=40),
}
DEFAULT_PROFILE = os.environ.get("VIVACE_GEN", "precisa")   # 22/12: A/B 12+12 take, 0 sillabe finali perse contro 2


def generate(model, text, prompt, kw):
    """generate_voice_clone with kw; drops refused kwargs (subtalker_* first, then all). Returns (wav, sr, kw used)."""
    tries = [kw, {k: v for k, v in kw.items() if not k.startswith("subtalker")}, {}]
    last = None
    for t in tries:
        if last is not None and t == last:
            continue
        last = t
        try:
            wavs, sr = model.generate_voice_clone(text=text, language="Italian", voice_clone_prompt=prompt, **t)
            return wavs[0], sr, t
        except (TypeError, ValueError) as e:
            if not t:
                raise
            print(f"  parametri rifiutati {sorted(t)}: {e}", flush=True)
    raise RuntimeError("generazione fallita")


jobs = json.loads(os.environ["JOBS"])
os.makedirs("out_vivace", exist_ok=True)
torch.set_num_threads(os.cpu_count() or 4)
t0 = time.time()
model = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cpu", dtype=torch.float32,
                                      attn_implementation="sdpa")
prompt = model.create_voice_clone_prompt(ref_audio=REF, ref_text=REF_TEXT, x_vector_only_mode=False)
print(f"modello e voce «{VOICE}» pronti in {time.time() - t0:.0f} s", flush=True)
log = []
for j in jobs:
    g = j.get("gen", DEFAULT_PROFILE)
    kw = dict(PROFILES[g]) if isinstance(g, str) else dict(g)
    for k in range(int(j.get("takes", 2))):
        t1 = time.time()
        torch.manual_seed(int(j.get("seed0", 100)) + 17 * k)
        wav, sr, used = generate(model, j["text"], prompt, kw)
        name = j["name"] + ("" if k == 0 else f"_take{k}")
        sf.write(f"out_vivace/{name}.wav", wav, sr)
        log.append({"name": name, "voice": VOICE, "gen": g if isinstance(g, str) else "custom", "kwargs": used,
                    "dur": round(len(wav) / sr, 2), "secs": round(time.time() - t1)})
        print(f"{name}: {len(wav) / sr:.1f} s in {time.time() - t1:.0f} s ({g if isinstance(g, str) else 'custom'})",
              flush=True)
with open("out_vivace/_log.json", "w") as f:
    json.dump(log, f, ensure_ascii=False, indent=1)
