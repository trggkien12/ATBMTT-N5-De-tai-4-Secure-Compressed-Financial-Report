from __future__ import annotations

import argparse
import csv
import statistics
from pathlib import Path

from .crypto_utils import generate_key
from .package import create_secure_package, receive_secure_package


def benchmark_file(path: Path, rounds: int) -> dict[str, float | int | str]:
    key = generate_key()
    create_times: list[float] = []
    receive_times: list[float] = []
    metadata_last = None

    import time

    for _ in range(rounds):
        start = time.perf_counter()
        package_bytes, metadata = create_secure_package(path, key, sender_id="bench_sender", receiver_id="bench_receiver")
        create_times.append((time.perf_counter() - start) * 1000)

        start = time.perf_counter()
        receive_secure_package(
            package_bytes,
            key,
            output_dir="received/benchmark",
            expected_receiver_id="bench_receiver",
            replay_cache_path=None,
        )
        receive_times.append((time.perf_counter() - start) * 1000)
        metadata_last = metadata

    assert metadata_last is not None
    return {
        "file": str(path),
        "original_size": metadata_last["original_size"],
        "compressed_size": metadata_last["compressed_size"],
        "compression_ratio": metadata_last["compression_ratio"],
        "compression_time_ms": metadata_last["compression_time_ms"],
        "encryption_time_ms": metadata_last["encryption_time_ms"],
        "avg_create_package_ms": round(statistics.mean(create_times), 3),
        "avg_receive_verify_ms": round(statistics.mean(receive_times), 3),
    }


def write_markdown(rows: list[dict[str, float | int | str]], out_md: Path) -> None:
    lines = [
        "# Benchmark report - Đề tài 4",
        "",
        "Bảng này đo quy trình nén → mã hóa AES-GCM → giải mã → giải nén → kiểm tra hash.",
        "",
        "| File | Kích thước gốc | Sau nén | Tỉ lệ nén | Nén (ms) | Mã hóa (ms) | Tạo gói TB (ms) | Nhận/verify TB (ms) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        lines.append(
            f"| {r['file']} | {r['original_size']} | {r['compressed_size']} | {r['compression_ratio']} | "
            f"{r['compression_time_ms']} | {r['encryption_time_ms']} | {r['avg_create_package_ms']} | {r['avg_receive_verify_ms']} |"
        )
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark at least 3 financial report files.")
    parser.add_argument("files", nargs="*", default=[
        "sample_data/report_small.csv",
        "sample_data/report_medium.csv",
        "sample_data/report_large.csv",
    ])
    parser.add_argument("--rounds", type=int, default=3)
    parser.add_argument("--csv", default="docs/benchmark.csv")
    parser.add_argument("--md", default="docs/benchmark.md")
    args = parser.parse_args()

    rows = [benchmark_file(Path(p), args.rounds) for p in args.files]
    csv_path = Path(args.csv)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    write_markdown(rows, Path(args.md))
    print(f"Đã tạo benchmark: {csv_path} và {args.md}")


if __name__ == "__main__":
    main()
