from secure_report.crypto_utils import generate_key
from secure_report.package import create_secure_package


def test_metadata_contains_required_fields(sample_report):
    key = generate_key()
    _package_bytes, metadata = create_secure_package(sample_report, key)

    required_fields = {
        "version",
        "package_id",
        "session_id",
        "sender_id",
        "receiver_id",
        "timestamp_utc",
        "nonce_b64",
        "encryption_algorithm",
        "original_filename",
        "original_size",
        "compressed_size",
        "compression_algorithm",
        "compression_time_ms",
        "encryption_time_ms",
        "original_sha256",
        "compressed_sha256",
        "compression_ratio",
    }

    assert required_fields.issubset(metadata.keys())
    assert metadata["encryption_algorithm"] == "AES-256-GCM"
    assert metadata["compression_algorithm"] == "zip-deflate"
    assert metadata["original_size"] > 0
    assert metadata["compressed_size"] > 0
