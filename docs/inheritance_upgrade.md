# Bảng kế thừa và nâng cấp

| Thành phần | Bài khóa trước có gì? | Nhóm kế thừa gì? | Nhóm nâng cấp gì? | Minh chứng |
|---|---|---|---|---|
| Giao diện/CLI | Chạy client.py và server.py bằng terminal | Giữ cách chạy terminal dễ demo | Thêm tham số CLI, demo nhanh, benchmark, attack script | `secure_report/client.py`, `server.py`, `demo.py` |
| Thuật toán | Nén ZIP + mã hóa đối xứng | Kế thừa ý tưởng nén rồi mã hóa | Dùng AES-256-GCM có xác thực thay vì DES/Fernet đơn giản | `secure_report/crypto_utils.py` |
| Giao thức | Client gửi file mã hóa qua TCP | Giữ mô hình client/server | Thêm package format: MAGIC + metadata + ciphertext, length-prefix TCP | `secure_report/network.py`, `package.py` |
| Xác thực | Chưa rõ người nhận | Có sender/receiver demo | Kiểm tra `receiver_id`, metadata làm AAD | `tests/test_wrong_receiver.py` |
| Kiểm tra toàn vẹn | Giải nén file sau khi nhận | Giữ kiểm tra file sau giải nén | SHA-256 file gốc, SHA-256 ZIP, AES-GCM tag, ZIP CRC | `compression.py`, `tests/` |
| Chống replay | Chưa có | Không kế thừa | Lưu `package_id` đã xử lý | `replay.py`, `tests/test_replay.py` |
| Quản lý khóa | Lưu key file đơn giản | Vẫn dùng key file để dễ demo | Sinh key AES-256 bằng script, `.gitignore` không commit key | `keygen.py`, `.gitignore` |
| Logging | In ra màn hình | Giữ thông báo terminal | Ghi audit log không chứa plaintext/key | `logs/audit.log`, `logger.py` |
| Benchmark | Chưa có benchmark rõ | Không kế thừa | Benchmark 3 file small/medium/large | `benchmark.py`, `docs/benchmark.md` |
| GitHub | Có repo bài cũ để tham khảo | Tham khảo cấu trúc | Commit phần nâng cấp mới sau ngày nhận đề | Link repo nhóm |
