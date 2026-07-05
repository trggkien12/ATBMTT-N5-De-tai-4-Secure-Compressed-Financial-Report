import pytest

from secure_report.attacks import flip_byte
from secure_report.crypto_utils import generate_key
from secure_report.errors import IntegrityError
from secure_report.package import create_secure_package, receive_secure_package


def test_tampered_ciphertext_is_rejected(sample_report, tmp_path):
    key = generate_key()
    package_bytes, _metadata = create_secure_package(sample_report, key, "alice", "bob")
    tampered = flip_byte(package_bytes, offset_from_end=5)

    with pytest.raises(IntegrityError):
        receive_secure_package(
            tampered,
            key,
            output_dir=tmp_path / "out",
            expected_receiver_id="bob",
            replay_cache_path=None,
        )
