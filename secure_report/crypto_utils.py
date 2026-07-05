from __future__ import annotations

import base64
import os
from pathlib import Path

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag

from .errors import IntegrityError, KeyErrorSecure

AES_KEY_SIZE = 32  # 256-bit
AES_GCM_NONCE_SIZE = 12  # recommended size for GCM


def generate_key() -> bytes:
    """Generate a random AES-256 key."""
    return AESGCM.generate_key(bit_length=256)


def save_key(key: bytes, path: str | Path = "keys/demo_aes.key") -> Path:
    """Save a base64 encoded AES key. Do not commit this file to GitHub."""
    if len(key) != AES_KEY_SIZE:
        raise KeyErrorSecure("AES-256 key must be exactly 32 bytes.")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(base64.urlsafe_b64encode(key).decode("ascii"), encoding="utf-8")
    return path


def load_key(path: str | Path = "keys/demo_aes.key") -> bytes:
    """Load a base64 AES-256 key from file."""
    path = Path(path)
    if not path.exists():
        raise KeyErrorSecure(f"Key file not found: {path}. Run: python -m secure_report.keygen")
    try:
        key = base64.urlsafe_b64decode(path.read_text(encoding="utf-8").strip())
    except Exception as exc:  # noqa: BLE001
        raise KeyErrorSecure("Key file is not valid base64.") from exc
    if len(key) != AES_KEY_SIZE:
        raise KeyErrorSecure("Invalid AES key length. Expected 32 bytes for AES-256.")
    return key


def new_nonce() -> bytes:
    """Return a fresh random 96-bit nonce for AES-GCM."""
    return os.urandom(AES_GCM_NONCE_SIZE)


def encrypt_aes_gcm(plaintext: bytes, key: bytes, nonce: bytes, aad: bytes) -> bytes:
    """Encrypt plaintext using AES-GCM with authenticated metadata as AAD."""
    if len(key) != AES_KEY_SIZE:
        raise KeyErrorSecure("Invalid AES key length.")
    return AESGCM(key).encrypt(nonce, plaintext, aad)


def decrypt_aes_gcm(ciphertext: bytes, key: bytes, nonce: bytes, aad: bytes) -> bytes:
    """Decrypt AES-GCM. Invalid tag means ciphertext or metadata was changed."""
    if len(key) != AES_KEY_SIZE:
        raise KeyErrorSecure("Invalid AES key length.")
    try:
        return AESGCM(key).decrypt(nonce, ciphertext, aad)
    except InvalidTag as exc:
        raise IntegrityError("AES-GCM authentication failed: ciphertext or metadata was modified.") from exc
