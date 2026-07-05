from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any

from flask import Flask, flash, redirect, render_template, request, send_from_directory, url_for
from werkzeug.utils import secure_filename

from .attacks import flip_byte
from .compression import extract_and_verify_zip_bytes
from .crypto_utils import generate_key, load_key, save_key
from .errors import IntegrityError, ReplayDetectedError, UnauthorizedReceiverError
from .package import (
    create_secure_package,
    decrypt_package_to_zip_bytes,
    receive_secure_package,
    save_metadata,
)

PROJECT_ROOT = Path.cwd()
KEY_PATH = PROJECT_ROOT / "keys" / "demo_aes.key"
UPLOAD_DIR = PROJECT_ROOT / "web_uploads"
OUTGOING_DIR = PROJECT_ROOT / "outgoing" / "web"
RECEIVED_DIR = PROJECT_ROOT / "received" / "web"
REPLAY_CACHE = PROJECT_ROOT / "data" / "web_processed_packages.json"

app = Flask(__name__, template_folder="templates", static_folder="static")
app.secret_key = "fit4012-demo-ui-local-only"


def ensure_dirs() -> None:
    for path in [UPLOAD_DIR, OUTGOING_DIR, RECEIVED_DIR, REPLAY_CACHE.parent, KEY_PATH.parent]:
        path.mkdir(parents=True, exist_ok=True)


def ensure_key() -> bytes:
    ensure_dirs()
    if not KEY_PATH.exists():
        save_key(generate_key(), KEY_PATH)
    return load_key(KEY_PATH)


def read_recent_results() -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for meta_path in sorted(OUTGOING_DIR.glob("*.metadata.json"), key=lambda p: p.stat().st_mtime, reverse=True)[:8]:
        try:
            data = json.loads(meta_path.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            continue
        package_path = meta_path.with_suffix("").with_suffix(".scfr")
        items.append({
            "filename": data.get("original_filename"),
            "package_id": data.get("package_id"),
            "sender_id": data.get("sender_id"),
            "receiver_id": data.get("receiver_id"),
            "original_size": data.get("original_size"),
            "compressed_size": data.get("compressed_size"),
            "compression_ratio": data.get("compression_ratio"),
            "compression_time_ms": data.get("compression_time_ms"),
            "encryption_time_ms": data.get("encryption_time_ms"),
            "package_file": package_path.name if package_path.exists() else None,
            "metadata_file": meta_path.name,
        })
    return items


def result(status: str, title: str, detail: str, meta: dict[str, Any] | None = None) -> dict[str, Any]:
    return {"status": status, "title": title, "detail": detail, "meta": meta or {}}


@app.get("/")
def index():
    ensure_dirs()
    key_exists = KEY_PATH.exists()
    return render_template(
        "index.html",
        key_exists=key_exists,
        key_path=str(KEY_PATH),
        recent=read_recent_results(),
        result=None,
    )


@app.post("/keygen")
def keygen():
    ensure_dirs()
    save_key(generate_key(), KEY_PATH)
    flash("Đã tạo lại khóa AES-256 demo. Lưu ý: client và server phải dùng cùng khóa này.", "success")
    return redirect(url_for("index"))


@app.post("/encrypt")
def encrypt_file():
    ensure_dirs()
    uploaded = request.files.get("report_file")
    if not uploaded or uploaded.filename == "":
        flash("Bạn chưa chọn file báo cáo.", "error")
        return redirect(url_for("index"))

    filename = secure_filename(uploaded.filename)
    if not filename:
        filename = f"report_{uuid.uuid4().hex}.csv"
    input_path = UPLOAD_DIR / filename
    uploaded.save(input_path)

    sender_id = request.form.get("sender_id", "sender_demo").strip() or "sender_demo"
    receiver_id = request.form.get("receiver_id", "receiver_demo").strip() or "receiver_demo"

    try:
        key = ensure_key()
        package_bytes, metadata = create_secure_package(input_path, key, sender_id=sender_id, receiver_id=receiver_id)
        safe_stem = Path(filename).stem
        out_pkg = OUTGOING_DIR / f"{safe_stem}_{metadata['package_id'][:8]}.scfr"
        out_meta = OUTGOING_DIR / f"{safe_stem}_{metadata['package_id'][:8]}.metadata.json"
        out_pkg.write_bytes(package_bytes)
        save_metadata(metadata, out_meta)
        ui_result = result(
            "success",
            "Tạo gói tin thành công",
            f"Đã nén + mã hóa file {filename}. Gói tin lưu tại {out_pkg}.",
            metadata,
        )
    except Exception as exc:  # noqa: BLE001
        ui_result = result("error", "Tạo gói tin thất bại", str(exc))

    return render_template("index.html", key_exists=KEY_PATH.exists(), key_path=str(KEY_PATH), recent=read_recent_results(), result=ui_result)


@app.post("/decrypt")
def decrypt_file():
    ensure_dirs()
    uploaded = request.files.get("package_file")
    if not uploaded or uploaded.filename == "":
        flash("Bạn chưa chọn file .scfr để giải mã.", "error")
        return redirect(url_for("index"))

    filename = secure_filename(uploaded.filename) or f"package_{uuid.uuid4().hex}.scfr"
    package_path = UPLOAD_DIR / filename
    uploaded.save(package_path)
    expected_receiver = request.form.get("expected_receiver_id", "receiver_demo").strip() or "receiver_demo"
    allow_replay = request.form.get("allow_replay") == "on"

    try:
        key = ensure_key()
        output_path, metadata = receive_secure_package(
            package_path.read_bytes(),
            key,
            output_dir=RECEIVED_DIR,
            expected_receiver_id=expected_receiver,
            replay_cache_path=REPLAY_CACHE,
            allow_replay=allow_replay,
        )
        ui_result = result(
            "success",
            "Giải mã và kiểm tra toàn vẹn thành công",
            f"File sau giải nén đã lưu tại {output_path}. Hash sau giải nén khớp với hash gốc.",
            metadata,
        )
    except (IntegrityError, ReplayDetectedError, UnauthorizedReceiverError) as exc:
        ui_result = result("warning", "Gói tin bị từ chối", str(exc))
    except Exception as exc:  # noqa: BLE001
        ui_result = result("error", "Giải mã thất bại", str(exc))

    return render_template("index.html", key_exists=KEY_PATH.exists(), key_path=str(KEY_PATH), recent=read_recent_results(), result=ui_result)


@app.post("/quick-test/<case>")
def quick_test(case: str):
    ensure_dirs()
    key = ensure_key()
    sample = PROJECT_ROOT / "sample_data" / "report_small.csv"
    test_cache = PROJECT_ROOT / "data" / f"web_test_{case}.json"
    if test_cache.exists():
        test_cache.unlink()

    try:
        if case == "valid":
            package_bytes, metadata = create_secure_package(sample, key)
            output_path, _ = receive_secure_package(
                package_bytes,
                key,
                output_dir=RECEIVED_DIR / "test_valid",
                replay_cache_path=test_cache,
            )
            ui_result = result("success", "Test hợp lệ PASS", f"Server nhận, giải mã, giải nén và kiểm tra hash thành công: {output_path}", metadata)

        elif case == "tamper":
            package_bytes, metadata = create_secure_package(sample, key)
            tampered = flip_byte(package_bytes, offset_from_end=10)
            try:
                receive_secure_package(tampered, key, output_dir=RECEIVED_DIR / "test_tamper", replay_cache_path=test_cache)
                ui_result = result("error", "Test sửa ciphertext FAIL", "Hệ thống không phát hiện ciphertext bị sửa.", metadata)
            except IntegrityError as exc:
                ui_result = result("success", "Test sửa ciphertext PASS", f"AES-GCM đã từ chối gói tin bị sửa: {exc}", metadata)

        elif case == "replay":
            package_bytes, metadata = create_secure_package(sample, key, package_id="web-replay-demo")
            receive_secure_package(package_bytes, key, output_dir=RECEIVED_DIR / "test_replay", replay_cache_path=test_cache)
            try:
                receive_secure_package(package_bytes, key, output_dir=RECEIVED_DIR / "test_replay", replay_cache_path=test_cache)
                ui_result = result("error", "Test replay FAIL", "Hệ thống không phát hiện gói tin gửi lại.", metadata)
            except ReplayDetectedError as exc:
                ui_result = result("success", "Test replay PASS", f"Hệ thống đã phát hiện gửi lại gói cũ: {exc}", metadata)

        elif case == "wrong_receiver":
            package_bytes, metadata = create_secure_package(sample, key, receiver_id="receiver_demo")
            try:
                receive_secure_package(
                    package_bytes,
                    key,
                    output_dir=RECEIVED_DIR / "test_wrong_receiver",
                    expected_receiver_id="attacker_user",
                    replay_cache_path=test_cache,
                )
                ui_result = result("error", "Test sai người nhận FAIL", "Hệ thống vẫn cho người nhận sai mở file.", metadata)
            except UnauthorizedReceiverError as exc:
                ui_result = result("success", "Test sai người nhận PASS", f"Hệ thống đã từ chối người nhận không hợp lệ: {exc}", metadata)

        elif case == "corrupt_zip":
            package_bytes, metadata = create_secure_package(sample, key)
            zip_bytes, metadata = decrypt_package_to_zip_bytes(package_bytes, key)
            corrupt_zip = flip_byte(zip_bytes, offset_from_end=20)
            try:
                extract_and_verify_zip_bytes(corrupt_zip, metadata, RECEIVED_DIR / "test_corrupt_zip")
                ui_result = result("error", "Test sửa file nén FAIL", "Hệ thống không phát hiện ZIP bị sửa sau giải mã.", metadata)
            except IntegrityError as exc:
                ui_result = result("success", "Test sửa file nén PASS", f"Hệ thống đã phát hiện file nén bị lỗi/sửa: {exc}", metadata)
        else:
            ui_result = result("error", "Test không tồn tại", f"Không có test: {case}")

    except Exception as exc:  # noqa: BLE001
        ui_result = result("error", "Không chạy được test", str(exc))

    return render_template("index.html", key_exists=KEY_PATH.exists(), key_path=str(KEY_PATH), recent=read_recent_results(), result=ui_result)


@app.post("/custom-test")
def custom_test():
    """Run a security test using a file selected by the user in the Web UI.

    This is intentionally separate from quick_test(): quick_test is for one-click
    demonstration with sample_data/report_small.csv, while custom_test lets the
    student choose any report file and observe the same security controls.
    """
    ensure_dirs()
    uploaded = request.files.get("custom_report_file")
    if not uploaded or uploaded.filename == "":
        flash("Bạn chưa chọn file để chạy test tự chọn.", "error")
        return redirect(url_for("index"))

    filename = secure_filename(uploaded.filename) or f"custom_report_{uuid.uuid4().hex}.csv"
    input_path = UPLOAD_DIR / f"custom_{uuid.uuid4().hex[:8]}_{filename}"
    uploaded.save(input_path)

    test_case = request.form.get("custom_case", "valid")
    sender_id = request.form.get("custom_sender_id", "sender_demo").strip() or "sender_demo"
    receiver_id = request.form.get("custom_receiver_id", "receiver_demo").strip() or "receiver_demo"
    expected_receiver_id = request.form.get("custom_expected_receiver_id", receiver_id).strip() or receiver_id
    wrong_receiver_id = request.form.get("custom_wrong_receiver_id", "attacker_user").strip() or "attacker_user"
    allow_replay = request.form.get("custom_allow_replay") == "on"

    key = ensure_key()
    test_cache = PROJECT_ROOT / "data" / f"custom_test_{test_case}_{uuid.uuid4().hex[:8]}.json"
    output_base = RECEIVED_DIR / "custom_tests" / test_case

    try:
        if test_case == "valid":
            package_bytes, metadata = create_secure_package(
                input_path,
                key,
                sender_id=sender_id,
                receiver_id=receiver_id,
            )
            out_pkg = OUTGOING_DIR / f"custom_valid_{Path(filename).stem}_{metadata['package_id'][:8]}.scfr"
            out_meta = OUTGOING_DIR / f"custom_valid_{Path(filename).stem}_{metadata['package_id'][:8]}.metadata.json"
            out_pkg.write_bytes(package_bytes)
            save_metadata(metadata, out_meta)
            output_path, _ = receive_secure_package(
                package_bytes,
                key,
                output_dir=output_base,
                expected_receiver_id=expected_receiver_id,
                replay_cache_path=test_cache,
                allow_replay=allow_replay,
            )
            ui_result = result(
                "success",
                "Test tự chọn: file hợp lệ PASS",
                f"File bạn chọn đã được nén, mã hóa, giải mã, giải nén và kiểm tra hash thành công. Output: {output_path}. Package: {out_pkg}",
                metadata,
            )

        elif test_case == "tamper":
            package_bytes, metadata = create_secure_package(
                input_path,
                key,
                sender_id=sender_id,
                receiver_id=receiver_id,
            )
            tampered = flip_byte(package_bytes, offset_from_end=10)
            out_pkg = OUTGOING_DIR / f"custom_tampered_{Path(filename).stem}_{metadata['package_id'][:8]}.scfr"
            out_pkg.write_bytes(tampered)
            try:
                receive_secure_package(
                    tampered,
                    key,
                    output_dir=output_base,
                    expected_receiver_id=expected_receiver_id,
                    replay_cache_path=test_cache,
                    allow_replay=allow_replay,
                )
                ui_result = result(
                    "error",
                    "Test tự chọn: sửa ciphertext FAIL",
                    "Hệ thống vẫn giải mã được gói tin đã bị sửa. Đây là lỗi cần kiểm tra lại.",
                    metadata,
                )
            except IntegrityError as exc:
                ui_result = result(
                    "success",
                    "Test tự chọn: sửa ciphertext PASS",
                    f"Hệ thống đã từ chối gói tin bị sửa từ file bạn chọn. File tấn công mẫu: {out_pkg}. Lý do: {exc}",
                    metadata,
                )

        elif test_case == "corrupt_zip":
            package_bytes, metadata = create_secure_package(
                input_path,
                key,
                sender_id=sender_id,
                receiver_id=receiver_id,
            )
            zip_bytes, metadata = decrypt_package_to_zip_bytes(package_bytes, key)
            corrupt_zip = flip_byte(zip_bytes, offset_from_end=20)
            out_zip = OUTGOING_DIR / f"custom_corrupt_zip_{Path(filename).stem}_{metadata['package_id'][:8]}.zip"
            out_zip.write_bytes(corrupt_zip)
            try:
                extract_and_verify_zip_bytes(corrupt_zip, metadata, output_base)
                ui_result = result(
                    "error",
                    "Test tự chọn: sửa file nén FAIL",
                    "Hệ thống không phát hiện ZIP đã bị sửa sau giải mã.",
                    metadata,
                )
            except IntegrityError as exc:
                ui_result = result(
                    "success",
                    "Test tự chọn: sửa file nén PASS",
                    f"Hệ thống đã phát hiện ZIP bị sửa/hỏng từ file bạn chọn. File ZIP lỗi mẫu: {out_zip}. Lý do: {exc}",
                    metadata,
                )

        elif test_case == "replay":
            package_bytes, metadata = create_secure_package(
                input_path,
                key,
                sender_id=sender_id,
                receiver_id=receiver_id,
                package_id=f"custom-replay-{uuid.uuid4().hex[:8]}",
            )
            first_output, _ = receive_secure_package(
                package_bytes,
                key,
                output_dir=output_base,
                expected_receiver_id=expected_receiver_id,
                replay_cache_path=test_cache,
            )
            try:
                receive_secure_package(
                    package_bytes,
                    key,
                    output_dir=output_base,
                    expected_receiver_id=expected_receiver_id,
                    replay_cache_path=test_cache,
                )
                ui_result = result(
                    "error",
                    "Test tự chọn: replay FAIL",
                    "Hệ thống không phát hiện gói tin cũ bị gửi lại.",
                    metadata,
                )
            except ReplayDetectedError as exc:
                ui_result = result(
                    "success",
                    "Test tự chọn: replay PASS",
                    f"Lần nhận đầu hợp lệ tại {first_output}. Lần gửi lại cùng package_id đã bị chặn. Lý do: {exc}",
                    metadata,
                )

        elif test_case == "wrong_receiver":
            package_bytes, metadata = create_secure_package(
                input_path,
                key,
                sender_id=sender_id,
                receiver_id=receiver_id,
            )
            try:
                receive_secure_package(
                    package_bytes,
                    key,
                    output_dir=output_base,
                    expected_receiver_id=wrong_receiver_id,
                    replay_cache_path=test_cache,
                    allow_replay=allow_replay,
                )
                ui_result = result(
                    "error",
                    "Test tự chọn: sai người nhận FAIL",
                    f"Gói tin dành cho {receiver_id} nhưng {wrong_receiver_id} vẫn mở được.",
                    metadata,
                )
            except UnauthorizedReceiverError as exc:
                ui_result = result(
                    "success",
                    "Test tự chọn: sai người nhận PASS",
                    f"Gói tin dành cho {receiver_id}; người nhận sai {wrong_receiver_id} đã bị từ chối. Lý do: {exc}",
                    metadata,
                )

        else:
            ui_result = result("error", "Test tự chọn không tồn tại", f"Không có case: {test_case}")

    except (IntegrityError, ReplayDetectedError, UnauthorizedReceiverError) as exc:
        ui_result = result("warning", "Test tự chọn bị từ chối", str(exc))
    except Exception as exc:  # noqa: BLE001
        ui_result = result("error", "Không chạy được test tự chọn", str(exc))

    return render_template("index.html", key_exists=KEY_PATH.exists(), key_path=str(KEY_PATH), recent=read_recent_results(), result=ui_result)


@app.get("/download/<kind>/<path:filename>")
def download_file(kind: str, filename: str):
    if kind == "outgoing":
        return send_from_directory(OUTGOING_DIR, filename, as_attachment=True)
    if kind == "received":
        return send_from_directory(RECEIVED_DIR, filename, as_attachment=True)
    if kind == "docs":
        return send_from_directory(PROJECT_ROOT / "docs", filename, as_attachment=True)
    return "Not found", 404


def main() -> None:
    ensure_dirs()
    ensure_key()
    app.run(host="127.0.0.1", port=5000, debug=False)


if __name__ == "__main__":
    main()
