"""Recogniser on the final video (music included): words heard vs the script, per line."""
import importlib.util, json, re, subprocess, sys
sys.path.insert(0, "/home/claude/v5")
import voice5 as V
spec, video = sys.argv[1], sys.argv[2]
sp = importlib.util.spec_from_file_location("spec", spec); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
S = m.SPEC
tim = json.load(open(S["work"] + "/timing.json"))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-ac", "1", "-ar", "48000", "/tmp/asr_check.wav"], check=True)
x = V.load("/tmp/asr_check.wav")
bad = 0
for b in tim["beats"]:
    a, z = int(max(0, b["t0"] - 0.08) * 48000), int((b["t1"] + 0.10) * 48000)
    ws = V.asr_words(x[a:z])
    ref = V.norm_words(re.sub(r"\s+", " ", S["lines"][b["key"]].replace("|", " ").replace("^", "")))
    hyp = V.norm_words(" ".join(w for w, _, _ in ws))
    e, _ = V.wer(ref, hyp)
    ok = V.squash(ref) == V.squash(hyp) or e == 0
    bad += 0 if ok else 1
    print(f"{b['key']:5s} {'OK ' if ok else 'DIFF'} {1 - e:4.0%} | {' '.join(w for w, _, _ in ws)}")
print("tutte giuste" if not bad else f"{bad} battute da controllare")
