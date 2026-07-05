from __future__ import annotations

import hashlib
import io
import time
import zipfile
from pathlib import Path
from typing import Any

from .errors import IntegrityError


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def compress_file_to_zip_bytes(input_path: str | Path) -> tuple[bytes, dict[str, Any]]:
    """Compress one report file into ZIP bytes and return benchmark metadata."""
    input_path = Path(input_path)
    if not input_path.exists() or not input_path.is_file():
        raise FileNotFoundError(f"Input report not found: {input_path}")

    start = time.perf_counter()
    raw = input_path.read_bytes()
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zipf:
        zipf.writestr(input_path.name, raw)
    zip_bytes = buffer.getvalue()
    compression_time_ms = (time.perf_counter() - start) * 1000

    stats = {
        "original_filename": input_path.name,
        "original_size": len(raw),
        "compressed_size": len(zip_bytes),
        "compression_algorithm": "zip-deflate",
        "compression_time_ms": round(compression_time_ms, 3),
        "original_sha256": sha256_bytes(raw),
        "compressed_sha256": sha256_bytes(zip_bytes),
        "compression_ratio": round(len(zip_bytes) / len(raw), 6) if raw else 0,
    }
    return zip_bytes, stats


def extract_and_verify_zip_bytes(zip_bytes: bytes, metadata: dict[str, Any], output_dir: str | Path) -> Path:
    """Verify compressed hash, extract one file, and compare original SHA-256."""
    expected_compressed_hash = metadata.get("compressed_sha256")
    if expected_compressed_hash and sha256_bytes(zip_bytes) != expected_compressed_hash:
        raise IntegrityError("Compressed ZIP hash mismatch: file nén bị sửa sau khi giải mã.")

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    try:
        with zipfile.ZipFile(io.BytesIO(zip_bytes), "r") as zipf:
            bad_member = zipf.testzip()
            if bad_member:
                raise IntegrityError(f"ZIP CRC check failed at member: {bad_member}")
            names = [name for name in zipf.namelist() if not name.endswith("/")]
            if len(names) != 1:
                raise IntegrityError("ZIP must contain exactly one report file.")
            name = names[0]
            data = zipf.read(name)
    except zipfile.BadZipFile as exc:
        raise IntegrityError("Compressed ZIP is corrupted and cannot be opened.") from exc

    expected_original_hash = metadata.get("original_sha256")
    actual_original_hash = sha256_bytes(data)
    if expected_original_hash and actual_original_hash != expected_original_hash:
        raise IntegrityError("Original file hash mismatch after decompression.")

    safe_name = Path(metadata.get("original_filename") or name).name
    output_path = output_dir / safe_name
    output_path.write_bytes(data)
    return output_path
