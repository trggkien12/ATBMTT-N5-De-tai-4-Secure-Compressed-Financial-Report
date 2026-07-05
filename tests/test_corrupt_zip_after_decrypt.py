import pytest

from secure_report.crypto_utils import generate_key
from secure_report.errors import IntegrityError
from secure_report.package import create_secure_package, decrypt_package_to_zip_bytes
from secure_report.compression import extract_and_verify_zip_bytes


def test_corrupt_zip_after_decrypt_is_rejected(sample_report, tmp_path):
    key = generate_key()
    package_bytes, _metadata = create_secure_package(sample_report, key, "alice", "bob")
    zip_bytes, metadata = decrypt_package_to_zip_bytes(package_bytes, key)

    tampered_zip = bytearray(zip_bytes)
    tampered_zip[len(tampered_zip) // 2] ^= 0x01

    with pytest.raises(IntegrityError):
        extract_and_verify_zip_bytes(bytes(tampered_zip), metadata, tmp_path / "out")
