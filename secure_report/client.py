from __future__ import annotations

import argparse
import socket
from pathlib import Path

from .crypto_utils import load_key
from .network import send_package
from .package import create_secure_package, save_metadata


def main() -> None:
    parser = argparse.ArgumentParser(description="Client: compress + AES-GCM encrypt + send financial report.")
    parser.add_argument("file", help="Financial report path, e.g. sample_data/report_small.csv")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=9999)
    parser.add_argument("--key", default="keys/demo_aes.key")
    parser.add_argument("--sender", default="sender_demo")
    parser.add_argument("--receiver", default="receiver_demo")
    parser.add_argument("--out", default="outgoing/report_package.scfr", help="Also save package to this file")
    args = parser.parse_args()

    key = load_key(args.key)
    package_bytes, metadata = create_secure_package(args.file, key, args.sender, args.receiver)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(package_bytes)
    save_metadata(metadata, out.with_suffix(".metadata.json"))

    try:
        send_package(args.host, args.port, package_bytes)
    except (ConnectionRefusedError, TimeoutError, socket.timeout) as exc:
        print("Không gửi được gói tin vì server chưa chạy hoặc sai cổng.")
        print("Hãy mở Terminal 1 và chạy: python -m secure_report.server --host 127.0.0.1 --port 9999")
        raise SystemExit(1) from exc

    print("Đã nén, mã hóa AES-GCM và gửi báo cáo thành công.")
    print(f"Package ID: {metadata['package_id']}")
    print(f"File gói tin: {out}")
    print(f"Metadata: {out.with_suffix('.metadata.json')}")


if __name__ == "__main__":
    main()
