"""Voice A jobs for a reel (from 27/12/2026): every line 4 takes «precisa» + 4 «viva», cloned from the clean sample
(vivace.yml, voice a3), split over several parallel runs so a reel takes ~20 minutes instead of over an hour.

usage: python3 jobs_a3.py <spec.py> [runs=4]  -> /tmp/a3_<stem>_<k>.json + the commands to start and collect them
"""
import importlib.util
import json
import re
import sys

VIVA = {"temperature": 0.85, "top_p": 0.95, "top_k": 50, "repetition_penalty": 1.05,
        "subtalker_temperature": 0.85, "subtalker_top_p": 0.95, "subtalker_top_k": 50}

sp = importlib.util.spec_from_file_location("spec", sys.argv[1])
m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
S = m.SPEC
runs = int(sys.argv[2]) if len(sys.argv) > 2 else 4
keys = list(S["lines"])
say = lambda s: re.sub(r"\s+", " ", s.replace("|", " ").replace("^", "").replace("«", "").replace("»", "")).strip()
for k in range(runs):
    part = keys[k::runs]
    if not part:
        continue
    jobs = []
    for i, key in enumerate(part):
        jobs.append({"name": f"{S['stem']}__{key}_p", "text": say(S["lines"][key]), "takes": 4,
                     "seed0": 2000 + 100 * keys.index(key), "gen": "precisa"})
        jobs.append({"name": f"{S['stem']}__{key}_v", "text": say(S["lines"][key]), "takes": 4,
                     "seed0": 5000 + 100 * keys.index(key), "gen": VIVA})
    br = f"vivace-{S['stem']}-{k}"
    json.dump({"ref": "main", "inputs": {"jobs": json.dumps(jobs, ensure_ascii=False), "branch": br, "voice": "a3"}},
              open(f"/tmp/a3_{S['stem']}_{k}.json", "w"))
    print(f"gh api -X POST repos/xvzbvtbbdn-maker/reel-autopilot/actions/workflows/vivace.yml/dispatches "
          f"--input /tmp/a3_{S['stem']}_{k}.json   # {', '.join(part)}")
print(f"# poi: per ogni k: git fetch origin vivace-{S['stem']}-k:refs/remotes/origin/vivace-{S['stem']}-k && "
      f"git archive origin/vivace-{S['stem']}-k out_vivace | tar -x -C <cartella take>")
