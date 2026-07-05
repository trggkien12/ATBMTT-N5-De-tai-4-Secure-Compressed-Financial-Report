from __future__ import annotations

import argparse

from .crypto_utils import load_key
from .errors import SecureReportError
from .network import listen_once, save_received_raw
from .package import receive_secure_package, save_metadata


def main() -> None:
    parser = argparse.ArgumentParser(description="Server: receive + AES-GCM decrypt + unzip + verify hash.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=9999)
    parser.add_argument("--key", default="keys/demo_aes.key")
    parser.add_argument("--receiver", default="receiver_demo")
    parser.add_argument("--out-dir", default="received")
    parser.add_argument("--replay-db", default="data/processed_packages.json")
    args = parser.parse_args()

    try:
        key = load_key(args.key)
    except SecureReportError as exc:
        print(f"Không thể mở khóa AES: {exc}")
        print("Hãy chạy trước: python -m secure_report.keygen --force")
        raise SystemExit(1) from exc

    print(f"Server đang chờ client tại {args.host}:{args.port} ...")
    package_bytes = listen_once(args.host, args.port)
    raw_path = save_received_raw(package_bytes)

    try:
        output_path, metadata = receive_secure_package(
            package_bytes,
            key,
            output_dir=args.out_dir,
            expected_receiver_id=args.receiver,
            replay_cache_path=args.replay_db,
        )
    except SecureReportError as exc:
        print(f"Từ chối gói tin: {exc}")
        raise SystemExit(1) from exc

    save_metadata(metadata, "received/received_metadata.json")
    print("Đã nhận, giải mã, giải nén và kiểm tra toàn vẹn thành công.")
    print(f"Raw package: {raw_path}")
    print(f"File sau giải nén: {output_path}")
    print(f"SHA-256 gốc: {metadata['original_sha256']}")


if __name__ == "__main__":
    main()
