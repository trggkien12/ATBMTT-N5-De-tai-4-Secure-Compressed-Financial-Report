from __future__ import annotations

import base64
import json
import struct
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .compression import compress_file_to_zip_bytes, extract_and_verify_zip_bytes
from .crypto_utils import decrypt_aes_gcm, encrypt_aes_gcm, load_key, new_nonce
from .errors import IntegrityError, ReplayDetectedError, UnauthorizedReceiverError
from .logger import setup_logger
from .replay import ReplayCache

MAGIC = b"SCFR1"  # Secure Compressed Financial Report v1
HEADER_LEN_SIZE = 4
VERSION = "2.0"


def canonical_json(data: dict[str, Any]) -> bytes:
    """Stable JSON encoding for AES-GCM Additional Authenticated Data."""
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def build_package_bytes(metadata: dict[str, Any], ciphertext: bytes) -> bytes:
    header = canonical_json(metadata)
    if len(header) > 10_000_000:
        raise ValueError("Header too large.")
    return MAGIC + struct.pack("!I", len(header)) + header + ciphertext


def parse_package_bytes(package_bytes: bytes) -> tuple[dict[str, Any], bytes]:
    if len(package_bytes) < len(MAGIC) + HEADER_LEN_SIZE:
        raise IntegrityError("Package is too short.")
    if not package_bytes.startswith(MAGIC):
        raise IntegrityError("Invalid package magic header.")
    header_len = struct.unpack("!I", package_bytes[len(MAGIC): len(MAGIC) + HEADER_LEN_SIZE])[0]
    header_start = len(MAGIC) + HEADER_LEN_SIZE
    header_end = header_start + header_len
    if header_end > len(package_bytes):
        raise IntegrityError("Header length is invalid.")
    try:
        metadata = json.loads(package_bytes[header_start:header_end].decode("utf-8"))
    except json.JSONDecodeError as exc:
        raise IntegrityError("Package metadata is not valid JSON.") from exc
    ciphertext = package_bytes[header_end:]
    if not ciphertext:
        raise IntegrityError("Ciphertext is empty.")
    return metadata, ciphertext


def create_secure_package(
    input_file: str | Path,
    key: bytes,
    sender_id: str = "sender_demo",
    receiver_id: str = "receiver_demo",
    package_id: str | None = None,
) -> tuple[bytes, dict[str, Any]]:
    """Compress -> encrypt -> return portable package bytes and public metadata."""
    logger = setup_logger()
    zip_bytes, stats = compress_file_to_zip_bytes(input_file)
    nonce = new_nonce()

    metadata: dict[str, Any] = {
        "version": VERSION,
        "package_id": package_id or str(uuid.uuid4()),
        "session_id": str(uuid.uuid4()),
        "sender_id": sender_id,
        "receiver_id": receiver_id,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "nonce_b64": base64.urlsafe_b64encode(nonce).decode("ascii"),
        "encryption_algorithm": "AES-256-GCM",
        **stats,
    }

    # AES-GCM yêu cầu không dùng lại nonce với cùng một khóa.
    # Để metadata cuối cùng vẫn có encryption_time_ms và vẫn được xác thực trong AAD,
    # hệ thống đo thời gian bằng một nonce thử nghiệm, bỏ ciphertext thử nghiệm,
    # sau đó tạo nonce mới cho gói tin thật và chỉ mã hóa gói tin thật một lần.
    benchmark_metadata = dict(metadata)
    benchmark_metadata["encryption_time_ms"] = 0
    benchmark_nonce = new_nonce()
    benchmark_metadata["nonce_b64"] = base64.urlsafe_b64encode(benchmark_nonce).decode("ascii")
    start = time.perf_counter()
    _ = encrypt_aes_gcm(zip_bytes, key, benchmark_nonce, canonical_json(benchmark_metadata))
    encryption_time_ms = (time.perf_counter() - start) * 1000

    actual_nonce = new_nonce()
    metadata["nonce_b64"] = base64.urlsafe_b64encode(actual_nonce).decode("ascii")
    metadata["encryption_time_ms"] = round(encryption_time_ms, 3)
    aad = canonical_json(metadata)
    ciphertext = encrypt_aes_gcm(zip_bytes, key, actual_nonce, aad)

    logger.info(
        "CREATE package_id=%s sender=%s receiver=%s original_size=%s compressed_size=%s algorithm=%s",
        metadata["package_id"], sender_id, receiver_id, metadata["original_size"], metadata["compressed_size"],
        metadata["encryption_algorithm"],
    )
    return build_package_bytes(metadata, ciphertext), metadata


def write_secure_package(
    input_file: str | Path,
    output_package: str | Path,
    key_path: str | Path = "keys/demo_aes.key",
    sender_id: str = "sender_demo",
    receiver_id: str = "receiver_demo",
) -> dict[str, Any]:
    key = load_key(key_path)
    package_bytes, metadata = create_secure_package(input_file, key, sender_id, receiver_id)
    output_package = Path(output_package)
    output_package.parent.mkdir(parents=True, exist_ok=True)
    output_package.write_bytes(package_bytes)
    return metadata


def decrypt_package_to_zip_bytes(package_bytes: bytes, key: bytes) -> tuple[bytes, dict[str, Any]]:
    metadata, ciphertext = parse_package_bytes(package_bytes)
    try:
        nonce = base64.urlsafe_b64decode(metadata["nonce_b64"].encode("ascii"))
    except Exception as exc:  # noqa: BLE001
        raise IntegrityError("Invalid nonce in metadata.") from exc
    aad = canonical_json(metadata)
    zip_bytes = decrypt_aes_gcm(ciphertext, key, nonce, aad)
    return zip_bytes, metadata


def receive_secure_package(
    package_bytes: bytes,
    key: bytes,
    output_dir: str | Path = "received",
    expected_receiver_id: str | None = "receiver_demo",
    replay_cache_path: str | Path | None = "data/processed_packages.json",
    allow_replay: bool = False,
) -> tuple[Path, dict[str, Any]]:
    """Decrypt -> verify -> decompress -> verify original hash -> save file."""
    logger = setup_logger()
    zip_bytes, metadata = decrypt_package_to_zip_bytes(package_bytes, key)

    if expected_receiver_id is not None and metadata.get("receiver_id") != expected_receiver_id:
        logger.warning(
            "UNAUTHORIZED package_id=%s expected_receiver=%s actual_receiver=%s",
            metadata.get("package_id"), expected_receiver_id, metadata.get("receiver_id"),
        )
        raise UnauthorizedReceiverError("Receiver is not allowed to open this package.")

    if replay_cache_path and not allow_replay:
        cache = ReplayCache(replay_cache_path)
        cache.check_and_mark(metadata["package_id"])

    output_path = extract_and_verify_zip_bytes(zip_bytes, metadata, output_dir)
    logger.info(
        "RECEIVE_OK package_id=%s output=%s hash=%s",
        metadata.get("package_id"), output_path, metadata.get("original_sha256"),
    )
    return output_path, metadata


def read_package_file(path: str | Path) -> bytes:
    return Path(path).read_bytes()


def save_metadata(metadata: dict[str, Any], path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    return path
