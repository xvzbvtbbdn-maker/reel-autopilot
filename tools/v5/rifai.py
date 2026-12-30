"""python3 rifai.py specs/<spec>.py <key> [<key> ...] [--ramo r2]: new takes for a few lines only (text already changed in the
lines file). Writes the job and starts it; the branch is vivace-<stem>-<ramo>."""
import importlib.util
import json
import re
import subprocess
import sys

VIVA = {"temperature": 0.85, "top_p": 0.95, "top_k": 50, "repetition_penalty": 1.05, "subtalker_temperature": 0.85,
        "subtalker_top_p": 0.95, "subtalker_top_k": 50}
a = sys.argv[1:]
ramo = a.pop(a.index("--ramo") + 1) if "--ramo" in a else "r"
a = [x for x in a if x != "--ramo"]
sp = importlib.util.spec_from_file_location("spec", a[0]); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
S = m.SPEC; jobs = []
for i, k in enumerate(a[1:]):
    t = re.sub(r"\s+", " ", re.sub(r"[|^«»]", " ", S["lines"][k])).strip(); t = re.sub(r" ([,.;:?!])", r"\1", t)
    jobs += [dict(name=f"{S['stem']}__{k}_p", text=t, takes=4, seed0=7000 + 100 * i, gen="precisa"),
             dict(name=f"{S['stem']}__{k}_v", text=t, takes=4, seed0=8000 + 100 * i, gen=VIVA)]
    print(k, t)
f = f"/tmp/a3_{S['stem']}_{ramo}.json"
json.dump({"ref": "main", "inputs": {"jobs": json.dumps(jobs, ensure_ascii=False), "branch": f"vivace-{S['stem']}-{ramo}", "voice": "a3"}}, open(f, "w"))
subprocess.run(["gh", "api", "-X", "POST", "repos/xvzbvtbbdn-maker/reel-autopilot/actions/workflows/vivace.yml/dispatches", "--input", f], check=True)
print("avviato", f)
