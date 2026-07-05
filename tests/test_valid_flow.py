from secure_report.crypto_utils import generate_key
from secure_report.package import create_secure_package, receive_secure_package


def test_valid_flow(sample_report, tmp_path):
    key = generate_key()
    package_bytes, metadata = create_secure_package(sample_report, key, "alice", "bob")

    output_path, received_metadata = receive_secure_package(
        package_bytes,
        key,
        output_dir=tmp_path / "out",
        expected_receiver_id="bob",
        replay_cache_path=tmp_path / "processed.json",
    )

    assert output_path.read_bytes() == sample_report.read_bytes()
    assert received_metadata["package_id"] == metadata["package_id"]
    assert received_metadata["encryption_algorithm"] == "AES-256-GCM"
    assert received_metadata["compression_algorithm"] == "zip-deflate"
    assert received_metadata["original_size"] > received_metadata["compressed_size"]
