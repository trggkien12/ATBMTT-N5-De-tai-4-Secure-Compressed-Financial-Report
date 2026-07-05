from __future__ import annotations

import argparse
from pathlib import Path

from .crypto_utils import generate_key, save_key


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate AES-256 key for Secure Financial Report demo.")
    parser.add_argument("--out", default="keys/demo_aes.key", help="Output key path")
    parser.add_argument("--force", action="store_true", help="Overwrite existing key")
    args = parser.parse_args()

    out = Path(args.out)
    if out.exists() and not args.force:
        print(f"Key already exists: {out}. Add --force to overwrite.")
        return
    save_key(generate_key(), out)
    print(f"Đã tạo khóa AES-256 tại: {out}")
    print("Lưu ý: không push file .key lên GitHub.")


if __name__ == "__main__":
    main()
