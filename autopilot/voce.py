"""Voce di Vito (18/12/2026, Emmanuele 01:37 «Utilizza questa voce», 01:41 «È la mia voce"): Vito speaks with
Emmanuele's own voice, cloned with Chatterbox Multilingual (Resemble AI, MIT licence) on this GitHub runner.

This repository is PUBLIC, so the reference clip of his voice never appears here in clear. Protocol on branch voce-in:
 1. the runner makes an RSA-3072 key pair and pushes only the public key: voce/pub/<run_id>.pem;
 2. the sandbox pushes voce/in/<run_id>.bin = RSA-OAEP(AES key) + AES-256-GCM(JSON {ref_b64, jobs, reply_pub});
 3. the runner decrypts it in memory, says the lines and pushes voce/out/<run_id>.bin, encrypted for reply_pub
    (the sandbox's own public key), so the generated audio is not readable here either;
 4. the runner deletes voce/in and voce/pub for this run; its private key dies with the virtual machine.
Nothing secret is ever printed to the log.
"""
import base64
import io
import json
import os
import subprocess
import sys
import tarfile
import tempfile
import time

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

RUN = os.environ.get("GITHUB_RUN_ID", "local")
BR = "voce-in"
WT = "/tmp/voce-in"
OAEP = padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
WAIT_S = int(os.environ.get("VOCE_WAIT", "1500"))


def git(*a, cwd=None, check=True):
    # 18/12 sera: GitHub answered 503 / refused connections for a while; network commands retry 6 times
    for attempt in range(6 if a and a[0] in ("fetch", "push", "pull") else 1):
        r = subprocess.run(["git", *a], cwd=cwd, capture_output=True)
        if r.returncode == 0:
            break
        time.sleep(10 * (attempt + 1))
    if check and r.returncode:
        raise RuntimeError(f"git {' '.join(a)}: {r.stderr.decode(errors='replace')[-400:]}")
    return r


def seal(data: bytes, pub_pem: bytes) -> bytes:
    """RSA-OAEP(SHA-256) wrapped AES-256-GCM: [2-byte key length][wrapped key][12-byte nonce][ciphertext]."""
    pub = serialization.load_pem_public_key(pub_pem)
    key, nonce = AESGCM.generate_key(256), os.urandom(12)
    wk = pub.encrypt(key, OAEP)
    return len(wk).to_bytes(2, "big") + wk + nonce + AESGCM(key).encrypt(nonce, data, b"vito")


def unseal(blob: bytes, priv) -> bytes:
    n = int.from_bytes(blob[:2], "big")
    key = priv.decrypt(blob[2:2 + n], OAEP)
    nonce = blob[2 + n:14 + n]
    return AESGCM(key).decrypt(nonce, blob[14 + n:], b"vito")


def push(msg):
    git("add", "-A", cwd=WT)
    git("commit", "-m", msg, cwd=WT)
    for _ in range(5):
        if git("push", "origin", f"HEAD:{BR}", cwd=WT, check=False).returncode == 0:
            return
        git("fetch", "origin", f"+refs/heads/{BR}:refs/remotes/origin/{BR}", cwd=WT)
        git("rebase", f"origin/{BR}", cwd=WT, check=False)
        time.sleep(3)
    raise RuntimeError("push failed")


def main():
    git("config", "--global", "user.name", "reel-autopilot")
    git("config", "--global", "user.email", "41898282+github-actions[bot]@users.noreply.github.com")
    git("fetch", "origin", f"+refs/heads/{BR}:refs/remotes/origin/{BR}")
    git("worktree", "add", "-B", BR, WT, f"origin/{BR}")
    os.makedirs(f"{WT}/voce/pub", exist_ok=True)

    priv = rsa.generate_private_key(public_exponent=65537, key_size=3072)
    pub_pem = priv.public_key().public_bytes(serialization.Encoding.PEM,
                                             serialization.PublicFormat.SubjectPublicKeyInfo)
    open(f"{WT}/voce/pub/{RUN}.pem", "wb").write(pub_pem)
    push(f"voce: chiave pubblica della run {RUN}")
    print(f"chiave pubblica pubblicata: voce/pub/{RUN}.pem; attendo il pacchetto cifrato", flush=True)

    blob, t0 = None, time.time()
    while time.time() - t0 < WAIT_S:
        # 18/12: a network hiccup on the runner must not kill the job while it waits (run 50377382771)
        git("fetch", "origin", f"+refs/heads/{BR}:refs/remotes/origin/{BR}", check=False)
        r = git("show", f"origin/{BR}:voce/in/{RUN}.bin", check=False)
        if r.returncode == 0 and r.stdout:
            blob = r.stdout
            break
        time.sleep(10)
    if blob is None:
        print("nessun pacchetto arrivato: fine", flush=True)
        sys.exit(1)
    job = json.loads(unseal(blob, priv))
    print(f"pacchetto ricevuto dopo {time.time() - t0:.0f} s: {len(job['jobs'])} reel", flush=True)

    import torch
    import torchaudio as ta
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    torch.set_num_threads(os.cpu_count() or 2)
    models = {}

    def cbx(t3_model):
        """Chatterbox Multilingual, loaded once per checkpoint (None = V2, "v3" = Multilingual V3 of June 2026)."""
        if t3_model not in models:
            t1 = time.time()
            kw = {"t3_model": t3_model} if t3_model else {}
            models[t3_model] = ChatterboxMultilingualTTS.from_pretrained(device="cpu", **kw)
            print(f"modello {t3_model or 'v2'} pronto in {time.time() - t1:.0f} s", flush=True)
        return models[t3_model]

    work = tempfile.mkdtemp()
    ref = os.path.join(work, "ref.wav")
    open(ref, "wb").write(base64.b64decode(job["ref_b64"]))
    out = io.BytesIO()
    log = {}
    vc = None

    def add(tar, name, wav, sr):
        buf = io.BytesIO()
        ta.save(buf, wav, sr, format="wav")
        data = buf.getvalue()
        info = tarfile.TarInfo(name)
        info.size = len(data)
        tar.addfile(info, io.BytesIO(data))

    with tarfile.open(fileobj=out, mode="w") as tar:
        for j in job["jobs"]:
            jref = ref
            if j.get("ref_b64"):                      # optional per-job reference (e.g. a cleaned copy)
                jref = os.path.join(work, f"ref_{j['name']}.wav")
                open(jref, "wb").write(base64.b64decode(j["ref_b64"]))
            if j.get("mode") == "vc":                 # 18/12: voice conversion of clear source speech to the voice
                if vc is None:
                    from chatterbox.vc import ChatterboxVC
                    vc = ChatterboxVC.from_pretrained(device="cpu")
                for k, b64 in j["sources"].items():
                    t2 = time.time()
                    src = os.path.join(work, f"src_{j['name']}_{k}.wav")
                    open(src, "wb").write(base64.b64decode(b64))
                    wav = vc.generate(audio=src, target_voice_path=jref)
                    add(tar, f"{j['name']}/raw_{k}.wav", wav, vc.sr)
                    os.remove(src)
                    dur = wav.shape[-1] / vc.sr
                    log[f"{j['name']}/{k}/vc"] = dict(dur=round(dur, 2), secs=round(time.time() - t2, 1))
                    print(f"{j['name']:4s} {k:5s} vc: {dur:5.2f} s in {time.time() - t2:5.1f} s", flush=True)
                continue
            if j.get("engine") == "llama":            # 18/12: llama.cpp llama-tts (Qwen3-TTS 1.7B Base, Italian)
                exe = os.environ.get("LLAMA_TTS")
                if not exe:
                    print("llama-tts non disponibile: salto", j["name"], flush=True)
                    continue
                for k, text in j["lines"].items():
                    for n in range(j.get("takes", 2)):
                        t2 = time.time()
                        dst = os.path.join(work, f"llama_{j['name']}_{k}_{n}.wav")
                        cmd = [exe, "-hf", j.get("hf", "ggml-org/Qwen3-TTS-12Hz-1.7B-Base-GGUF"), "-p", text,
                               "--tts-lang", j.get("lang", "it"), "--tts-speaker-file", jref, "--output", dst,
                               "-t", str(os.cpu_count() or 4), "--seed", str(j.get("seed", 1000) + n)]
                        if j.get("ref_text"):
                            cmd += ["--tts-speaker-text", j["ref_text"]]
                        if j.get("temp") is not None:
                            cmd += ["--temp", str(j["temp"])]
                        r = subprocess.run(cmd, capture_output=True, text=True)
                        if r.returncode != 0 or not os.path.exists(dst):
                            # the log of this public repo must never show the reference or its transcript
                            err = "" if j.get("ref_text") else (r.stderr or "")[-1500:].replace(jref, "<ref>")
                            print(f"llama-tts errore ({r.returncode})", err, flush=True)
                            break
                        wav, sr_ = ta.load(dst)
                        add(tar, f"{j['name']}/raw_{k}" + ("" if n == 0 else f"_take{n}") + ".wav", wav, sr_)
                        os.remove(dst)
                        dur = wav.shape[-1] / sr_
                        log[f"{j['name']}/{k}/{n}"] = dict(dur=round(dur, 2), secs=round(time.time() - t2, 1))
                        print(f"{j['name']:4s} {k:5s} take {n}: {dur:5.2f} s in {time.time() - t2:5.1f} s", flush=True)
                continue
            model = cbx(j.get("t3_model"))
            exag, cfg, takes = j.get("exag", 0.6), j.get("cfg", 0.4), j.get("takes", 2)
            gen = dict(temperature=j.get("temperature", 0.8), repetition_penalty=j.get("repetition_penalty", 2.0),
                       min_p=j.get("min_p", 0.05), top_p=j.get("top_p", 1.0))
            model.prepare_conditionals(jref, exaggeration=exag)
            for k, text in j["lines"].items():
                for n in range(takes):
                    t2 = time.time()
                    torch.manual_seed(j.get("seed", 1000) + n)
                    wav = model.generate(text, language_id="it", exaggeration=exag, cfg_weight=cfg, **gen)
                    add(tar, f"{j['name']}/raw_{k}" + ("" if n == 0 else f"_take{n}") + ".wav", wav, model.sr)
                    dur = wav.shape[-1] / model.sr
                    log[f"{j['name']}/{k}/{n}"] = dict(dur=round(dur, 2), secs=round(time.time() - t2, 1))
                    print(f"{j['name']:4s} {k:5s} take {n}: {dur:5.2f} s in {time.time() - t2:5.1f} s", flush=True)
        data = json.dumps(log, indent=1).encode()
        info = tarfile.TarInfo("log.json"); info.size = len(data); tar.addfile(info, io.BytesIO(data))
    os.remove(ref)

    git("fetch", "origin", f"+refs/heads/{BR}:refs/remotes/origin/{BR}", cwd=WT)
    git("reset", "--hard", f"origin/{BR}", cwd=WT)
    os.makedirs(f"{WT}/voce/out", exist_ok=True)
    open(f"{WT}/voce/out/{RUN}.bin", "wb").write(seal(out.getvalue(), job["reply_pub"].encode()))
    for p in (f"{WT}/voce/in/{RUN}.bin", f"{WT}/voce/pub/{RUN}.pem"):
        if os.path.exists(p):
            os.remove(p)
    push(f"voce: audio cifrato della run {RUN}")
    print(f"fatto: voce/out/{RUN}.bin (cifrato per la sandbox)", flush=True)


if __name__ == "__main__":
    main()
