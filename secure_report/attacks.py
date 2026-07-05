from __future__ import annotations

import argparse
from pathlib import Path


def flip_byte(data: bytes, offset_from_end: int = 10) -> bytes:
    if not data:
        raise ValueError("Cannot tamper empty data.")
    pos = max(0, len(data) - offset_from_end)
    tampered = bytearray(data)
    tampered[pos] ^= 0x01
    return bytes(tampered)


def main() -> None:
    parser = argparse.ArgumentParser(description="Create tampered package for security testing.")
    parser.add_argument("input_package")
    parser.add_argument("output_package")
    parser.add_argument("--offset-from-end", type=int, default=10)
    args = parser.parse_args()
    data = Path(args.input_package).read_bytes()
    Path(args.output_package).write_bytes(flip_byte(data, args.offset_from_end))
    print(f"Đã tạo file bị sửa: {args.output_package}")


if __name__ == "__main__":
    main()
