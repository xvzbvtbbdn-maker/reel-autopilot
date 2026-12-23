"""Replaces some videos on the `media` branch of reel-autopilot (same names, so the YouTube queue picks the new
files), keeping every other file, as one orphan commit like tools/queue_reel.py sync-media does.

python3 swap_media.py d38_regalo_omaggio=/path/new.mp4 [more name=path ...]
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path("/home/claude/reel-autopilot")
TRAILER = ("\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\n"
           "Claude-Session: https://claude.ai/code/session_019zKf4GjX9xRxfYLjSebGwc")


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def main():
    pairs = dict(a.split("=", 1) for a in sys.argv[1:])
    run(["git", "-C", str(REPO), "fetch", "-q", "origin", "media"])
    tmp = Path(tempfile.mkdtemp(prefix="media-swap-"))
    arc = subprocess.run(["git", "-C", str(REPO), "archive", "origin/media"], check=True, capture_output=True).stdout
    run(["tar", "-x", "-C", str(tmp)], input=arc)
    for rid, path in pairs.items():
        dst = tmp / f"{rid}.mp4"
        if not dst.exists():
            sys.exit(f"{dst.name} non è sul ramo media")
        shutil.copy2(path, dst)
    remote = subprocess.check_output(["git", "-C", str(REPO), "remote", "get-url", "origin"], text=True).strip()
    run(["git", "init", "-q", "-b", "media", str(tmp)])
    run(["git", "-C", str(tmp), "add", "-A"])
    names = ", ".join(pairs)
    run(["git", "-C", str(tmp), "-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com", "commit", "-q",
         "-m", f"video rifatti con HyperFrames (sottotitoli parola per parola, effetti CC0): {names}{TRAILER}"])
    run(["git", "-C", str(tmp), "push", "-q", "-f", remote, "media"])
    files = sorted(p.name for p in tmp.iterdir() if p.is_file())
    shutil.rmtree(tmp)
    print("ramo media aggiornato:", names, "|", len(files), "file")


if __name__ == "__main__":
    main()
