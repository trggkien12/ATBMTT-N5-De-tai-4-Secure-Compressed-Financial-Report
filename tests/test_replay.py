import pytest

from secure_report.crypto_utils import generate_key
from secure_report.errors import ReplayDetectedError
from secure_report.package import create_secure_package, receive_secure_package


def test_replay_package_is_rejected(sample_report, tmp_path):
    key = generate_key()
    package_bytes, _metadata = create_secure_package(sample_report, key, "alice", "bob")
    replay_db = tmp_path / "processed.json"

    receive_secure_package(
        package_bytes,
        key,
        output_dir=tmp_path / "out1",
        expected_receiver_id="bob",
        replay_cache_path=replay_db,
    )

    with pytest.raises(ReplayDetectedError):
        receive_secure_package(
            package_bytes,
            key,
            output_dir=tmp_path / "out2",
            expected_receiver_id="bob",
            replay_cache_path=replay_db,
        )
