# Security checklist

| Yêu cầu | Trạng thái | Minh chứng |
|---|---:|---|
| Nén trước khi mã hóa | Đạt | `compress_file_to_zip_bytes()` |
| Mã hóa có xác thực | Đạt | AES-256-GCM trong `crypto_utils.py` |
| Metadata có kích thước gốc/nén, thuật toán, thời gian | Đạt | `create_secure_package()` |
| Kiểm tra toàn vẹn sau giải nén | Đạt | SHA-256 trong `extract_and_verify_zip_bytes()` |
| Phát hiện ciphertext bị sửa | Đạt | `test_tampering_ciphertext.py` |
| Phát hiện file nén bị lỗi | Đạt | `test_corrupt_zip_after_decrypt.py` |
| Chống replay | Đạt | `ReplayCache`, `test_replay.py` |
| Không hard-code khóa bí mật | Đạt | `keygen.py`, `.gitignore` bỏ `keys/*.key` |
| Không log khóa/dữ liệu rõ | Đạt | `logger.py`, log chỉ ghi package_id/hash/size |
| Benchmark ít nhất 3 file | Đạt | `benchmark.py`, `docs/benchmark.md` |
