from __future__ import annotations

from pathlib import Path

from .crypto_utils import generate_key
from .package import create_secure_package, receive_secure_package, save_metadata


def main() -> None:
    key = generate_key()
    input_file = Path("sample_data/report_small.csv")
    package_bytes, metadata = create_secure_package(input_file, key)

    out_pkg = Path("outgoing/demo_report.scfr")
    out_pkg.parent.mkdir(parents=True, exist_ok=True)
    out_pkg.write_bytes(package_bytes)
    save_metadata(metadata, "outgoing/demo_report.metadata.json")

    output_file, received_metadata = receive_secure_package(
        package_bytes,
        key,
        output_dir="received/demo",
        replay_cache_path=None,
    )
    print("DEMO OK")
    print(f"Input: {input_file}")
    print(f"Package: {out_pkg}")
    print(f"Output: {output_file}")
    print(f"Hash: {received_metadata['original_sha256']}")
    print(f"Compression ratio: {received_metadata['compression_ratio']}")


if __name__ == "__main__":
    main()
