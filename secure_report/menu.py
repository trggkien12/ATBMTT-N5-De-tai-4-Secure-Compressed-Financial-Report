from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from .crypto_utils import generate_key, save_key
from .demo import main as run_demo

PROJECT_ROOT = Path.cwd()


def run(cmd: list[str]) -> None:
    print("\n$ " + " ".join(cmd))
    subprocess.run(cmd, check=False)


def create_key() -> None:
    path = save_key(generate_key(), "keys/demo_aes.key")
    print(f"Đã tạo khóa demo: {path}")
    print("Lưu ý: không đưa file .key lên GitHub.")


def show_menu() -> None:
    print("\n=== SECURE COMPRESSED FINANCIAL REPORT ===")
    print("1. Chạy demo nhanh: nén -> mã hóa -> giải mã -> giải nén -> kiểm tra hash")
    print("2. Tạo khóa AES demo")
    print("3. Chạy test bảo mật")
    print("4. Chạy benchmark")
    print("5. In hướng dẫn client/server")
    print("6. Mở giao diện web demo")
    print("0. Thoát")


def main() -> None:
    while True:
        show_menu()
        choice = input("Chọn: ").strip()
        if choice == "1":
            run_demo()
        elif choice == "2":
            create_key()
        elif choice == "3":
            run([sys.executable, "-m", "pytest", "-q"])
        elif choice == "4":
            run([sys.executable, "-m", "secure_report.benchmark", "--rounds", "3"])
        elif choice == "5":
            print("\nTerminal 1:")
            print("  python -m secure_report.keygen --force")
            print("  python -m secure_report.server --host 127.0.0.1 --port 9999")
            print("\nTerminal 2:")
            print("  cd \"D:\\BTL ALL\\BTL N2 K3\\ATBMTT\\fit4012_de_tai_4_secure_report\"")
            print("  python -m secure_report.client sample_data/report_small.csv --host 127.0.0.1 --port 9999")
        elif choice == "6":
            print("\nMở trình duyệt: http://127.0.0.1:5000")
            run([sys.executable, "-m", "secure_report.web_app"])
        elif choice == "0":
            break
        else:
            print("Lựa chọn không hợp lệ.")


if __name__ == "__main__":
    main()
