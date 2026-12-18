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
    r = subprocess.run(["git", *a], cwd=cwd, capture_output=True)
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
        git("fetch", "origin", f"+refs/heads/{BR}:refs/remotes/origin/{BR}")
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
    t1 = time.time()
    model = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    print(f"modello pronto in {time.time() - t1:.0f} s", flush=True)
    work = tempfile.mkdtemp()
    ref = os.path.join(work, "ref.wav")
    open(ref, "wb").write(base64.b64decode(job["ref_b64"]))
    out = io.BytesIO()
    log = {}
    with tarfile.open(fileobj=out, mode="w") as tar:
        for j in job["jobs"]:
            exag, cfg, takes = j.get("exag", 0.6), j.get("cfg", 0.4), j.get("takes", 2)
            model.prepare_conditionals(ref, exaggeration=exag)
            for k, text in j["lines"].items():
                for n in range(takes):
                    t2 = time.time()
                    torch.manual_seed(1000 + n)
                    wav = model.generate(text, language_id="it", exaggeration=exag, cfg_weight=cfg)
                    buf = io.BytesIO()
                    ta.save(buf, wav, model.sr, format="wav")
                    data = buf.getvalue()
                    info = tarfile.TarInfo(f"{j['name']}/raw_{k}" + ("" if n == 0 else f"_take{n}") + ".wav")
                    info.size = len(data)
                    tar.addfile(info, io.BytesIO(data))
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
