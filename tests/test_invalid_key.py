import pytest

from secure_report.crypto_utils import generate_key
from secure_report.errors import IntegrityError
from secure_report.package import create_secure_package, receive_secure_package


def test_invalid_key_is_rejected(sample_report, tmp_path):
    sender_key = generate_key()
    wrong_key = generate_key()
    package_bytes, _metadata = create_secure_package(sample_report, sender_key, "alice", "bob")

    with pytest.raises(IntegrityError):
        receive_secure_package(
            package_bytes,
            wrong_key,
            output_dir=tmp_path / "out",
            expected_receiver_id="bob",
            replay_cache_path=None,
        )
