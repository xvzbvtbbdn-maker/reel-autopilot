"""«Un intero studio di animazione in una cartella» (method of @paglietta.spiega, 23/12/2026): one folder per reel
with everything that makes it, so the reel can be rebuilt or changed from the folder alone.

studio/<id>/
  copione.md        script line by line with times, sources, captions, sounds, publishing text
  voce/             the voice track, its timing and the takes report (which take, why)
  composizione/     the reel's spec (scenes) and the HyperFrames page (text layer)
  render/           the final video and its cover

python3 studio.py <spec.py>   (publishing text from the reel-autopilot queue)
"""
import importlib.util
import json
import os
import shutil
import sys

ROOT = "/home/claude/v5/studio"


def load(path, name):
    sp = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m


def main():
    spec_path = sys.argv[1]
    m = load(spec_path, "spec")
    S = m.SPEC
    rid = S["file"]
    d = os.path.join(ROOT, rid)
    for sub in ("voce", "composizione", "render"):
        os.makedirs(os.path.join(d, sub), exist_ok=True)
    work = S["work"]
    tim = json.load(open(os.path.join(work, "timing.json")))
    for f in ("voice.wav", "timing.json", "takes_report.txt"):
        if os.path.exists(os.path.join(work, f)):
            shutil.copyfile(os.path.join(work, f), os.path.join(d, "voce", f))
    shutil.copyfile(spec_path, os.path.join(d, "composizione", os.path.basename(spec_path)))
    for x in os.listdir(os.path.dirname(spec_path)):
        if x.startswith("lines_"):
            shutil.copyfile(os.path.join(os.path.dirname(spec_path), x), os.path.join(d, "composizione", x))
    hf = os.path.join(work, "hf", "index.html")
    if os.path.exists(hf):
        shutil.copyfile(hf, os.path.join(d, "composizione", "hyperframes_index.html"))
    for ext in ("mp4", "jpg"):
        for cand in (os.path.join(S["out_dir"], f"{rid}_hf.{ext}"), os.path.join(S["out_dir"], f"{rid}.{ext}")):
            if os.path.exists(cand):
                shutil.copyfile(cand, os.path.join(d, "render", f"{rid}.{ext}"))
                break
    q = os.path.join("/home/claude/reel-autopilot/queue", rid + ".json")
    R = json.load(open(q)) if os.path.exists(q) else None
    out = [f"# {rid}", "", f"Fonte a schermo: {S.get('src_screen') or S['src']}", f"Fonte completa: {S['src']}", f"Titolo del gancio: {S['title'][0]} / {S['title'][1]}",
           f"Sfondo: {os.path.basename(S['set'])}", f"Durata della voce: {tim['duration']:.2f} s"
           + (f" (tempo x{tim.get('tempo')})" if tim.get("tempo", 1) != 1 else ""), "", "## Copione", ""]
    for b in tim["beats"]:
        out.append(f"**{b['key']}** ({b['t0']:.2f}-{b['t1']:.2f} s, take {b.get('take', '?')})")
        for p in b["pieces"]:
            mark = " **(colpo)**" if p["punch"] else ""
            cap = f" → a schermo «{p['cap']}»" if p["cap"] != p["text"] else ""
            out.append(f"- {p['t0']:.2f} s «{p['text']}»{cap}{mark}")
        out.append("")
    if S.get("sfx"):
        out += ["## Suoni scelti a mano", ""]
        out += [f"- {k}, pezzo {i}, +{o:.2f} s: {n} (volume {g})" for k, i, o, n, g in S["sfx"]]
        out += ["", "Più: whoosh registrati a ogni cambio di battuta (finiscono prima della voce), pop sui colpi, "
                "ding sui colpi con numeri. Tutti CC0 da Openverse (sfx_lib/sfx/credits.json).", ""]
    if R:
        out += ["## Pubblicazione", "", f"Quando: {R['publish_at']}", f"Titolo YouTube: {R['youtube']['title']}", "",
                "Testo (YouTube, TikTok e Instagram):", "", "```", R["youtube"]["description"], "```", ""]
    open(os.path.join(d, "copione.md"), "w").write("\n".join(out))
    print(d)


if __name__ == "__main__":
    main()
