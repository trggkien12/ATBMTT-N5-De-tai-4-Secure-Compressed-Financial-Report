import pytest

from secure_report.crypto_utils import generate_key
from secure_report.errors import UnauthorizedReceiverError
from secure_report.package import create_secure_package, receive_secure_package


def test_wrong_receiver_is_rejected(sample_report, tmp_path):
    key = generate_key()
    package_bytes, _metadata = create_secure_package(sample_report, key, "alice", "bob")

    with pytest.raises(UnauthorizedReceiverError):
        receive_secure_package(
            package_bytes,
            key,
            output_dir=tmp_path / "out",
            expected_receiver_id="charlie",
            replay_cache_path=None,
        )
