"""Encrypted state committed to the repository (today only the renewed Instagram token).

The key is the STATE_KEY secret, so the file is useless without it.
"""
import base64
import hashlib

from cryptography.fernet import Fernet, InvalidToken

from .common import STATE, mask, secret


def _fernet():
    raw = hashlib.pbkdf2_hmac("sha256", secret("STATE_KEY").encode(), b"reel-autopilot-state", 200_000)
    return Fernet(base64.urlsafe_b64encode(raw))


def save(name, value):
    STATE.mkdir(exist_ok=True)
    path = STATE / f"{name}.enc"
    path.write_bytes(_fernet().encrypt(value.encode()))
    return path


def load(name):
    path = STATE / f"{name}.enc"
    if not path.exists():
        return None
    try:
        value = _fernet().decrypt(path.read_bytes()).decode()
    except InvalidToken:
        return None  # STATE_KEY changed: fall back to the original secret
    mask(value)
    return value
