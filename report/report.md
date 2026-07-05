# BÁO CÁO BÀI TẬP LỚN FIT4012

## Đề tài 4: Secure Compressed Financial Report

**Tên hệ thống:** Secure Compressed Financial Report  
**Ngôn ngữ:** Python  
**Thư viện chính:** cryptography, pytest  
**Phiên bản nâng cấp:** 2.0

---

## 1. Giới thiệu bài toán

Báo cáo tài chính thường chứa dữ liệu nhạy cảm như doanh thu, chi phí, lợi nhuận, công nợ hoặc dữ liệu nội bộ của doanh nghiệp. Khi truyền báo cáo qua mạng, dữ liệu có thể bị nghe lén, chỉnh sửa hoặc gửi lại bởi kẻ tấn công. Ngoài ra, file báo cáo có thể có kích thước lớn nên cần nén để giảm dung lượng truyền tải.

Hệ thống Secure Compressed Financial Report được xây dựng để mô phỏng quá trình gửi báo cáo tài chính an toàn: người gửi chọn file, hệ thống nén file, mã hóa file đã nén, truyền sang server, server giải mã, giải nén và kiểm tra toàn vẹn dữ liệu sau giải nén.

## 2. Mục tiêu bảo mật

| Mục tiêu | Cách đáp ứng |
|---|---|
| Tính bí mật | Dùng AES-256-GCM để mã hóa file ZIP |
| Tính toàn vẹn | AES-GCM tag, SHA-256 file gốc, SHA-256 ZIP, ZIP CRC |
| Tính xác thực | Metadata sender_id, receiver_id được xác thực qua AAD |
| Chống replay | package_id được lưu trong ReplayCache |
| Khả năng truy vết | Audit log ghi sự kiện CREATE, RECEIVE_OK, lỗi replay, lỗi quyền |

## 3. Threat model

Tài sản cần bảo vệ gồm nội dung báo cáo tài chính, khóa AES, metadata quan trọng và log kiểm toán. Người dùng hợp lệ gồm người gửi và người nhận có khóa hợp lệ. Tác nhân tấn công giả định có thể nghe lén mạng, sửa ciphertext, gửi lại gói cũ, dùng sai khóa hoặc giả người nhận.

| Nguy cơ | Phòng thủ |
|---|---|
| Nghe lén dữ liệu | Báo cáo đã được mã hóa AES-GCM |
| Sửa ciphertext | AES-GCM tag phát hiện sửa đổi |
| Sửa metadata | Metadata được đưa vào AAD |
| Gửi lại gói cũ | ReplayCache kiểm tra package_id |
| Sai khóa | AES-GCM không giải mã được |
| ZIP bị lỗi | SHA-256 ZIP và CRC ZIP phát hiện |
| Sai người nhận | Kiểm tra receiver_id |

## 4. Kiến trúc hệ thống

Hệ thống gồm 4 nhóm thành phần chính:

1. Client: chọn file, nén, mã hóa, tạo package và gửi TCP.
2. Server: nhận package, kiểm tra replay, giải mã, giải nén, kiểm tra hash và lưu file.
3. Crypto/Compression: AES-256-GCM, ZIP Deflate, SHA-256.
4. Logging/Test/Benchmark: ghi log, kiểm thử bảo mật và đo hiệu năng.

Sơ đồ kiến trúc nằm trong `figures/architecture.mmd`.

## 5. Thiết kế giao thức và luồng xử lý

Quy trình xử lý:

1. Người gửi chọn file báo cáo.
2. Client đọc file và tính SHA-256 file gốc.
3. Client nén file thành ZIP bằng Deflate.
4. Client tạo metadata gồm package_id, session_id, sender_id, receiver_id, timestamp, nonce, kích thước gốc, kích thước nén, thuật toán nén, thời gian nén, thời gian mã hóa và hash.
5. Metadata được canonical JSON và đưa vào AES-GCM AAD.
6. Client mã hóa ZIP bytes bằng AES-256-GCM.
7. Client gửi gói SCFR sang server.
8. Server kiểm tra package_id chống replay.
9. Server giải mã AES-GCM. Nếu ciphertext hoặc metadata bị sửa, hệ thống từ chối.
10. Server giải nén ZIP, kiểm tra CRC và SHA-256.
11. Server lưu file nếu hash sau giải nén trùng hash gốc.

Sơ đồ sequence nằm trong `figures/sequence_diagram.mmd`.

## 6. Thuật toán và thư viện sử dụng

| Thành phần | Lựa chọn | Lý do |
|---|---|---|
| Mã hóa | AES-256-GCM | Mã hóa có xác thực, phát hiện sửa ciphertext |
| Nén | ZIP Deflate | Phổ biến, dễ kiểm tra CRC, phù hợp file báo cáo |
| Hash | SHA-256 | Kiểm tra toàn vẹn file gốc và ZIP |
| Replay | package_id + JSON cache | Phát hiện gói tin đã xử lý |
| Logging | Python logging | Ghi audit log không chứa khóa hoặc dữ liệu rõ |
| Test | pytest | Tự động hóa kiểm thử bảo mật |

## 7. Chức năng đã cài đặt

### Chức năng nền

- Chọn file báo cáo mẫu.
- Nén file bằng ZIP.
- Mã hóa file nén.
- Gửi qua TCP client/server.
- Server giải mã và giải nén.
- Kiểm tra dữ liệu sau giải nén.

### Chức năng nâng cấp

- AES-256-GCM thay cho cơ chế mã hóa cũ.
- Metadata đầy đủ và được xác thực bằng AAD.
- Kiểm tra hash SHA-256 sau giải nén.
- Phát hiện sửa ciphertext.
- Phát hiện ZIP bị lỗi.
- Chống replay.
- Audit log.
- Test bảo mật.
- Benchmark 3 file kích thước khác nhau.

## 8. Phân tích mã nguồn

| File | Vai trò |
|---|---|
| `secure_report/client.py` | Client gửi báo cáo |
| `secure_report/server.py` | Server nhận báo cáo |
| `secure_report/package.py` | Tạo/đọc gói SCFR |
| `secure_report/crypto_utils.py` | AES-GCM, key, nonce |
| `secure_report/compression.py` | ZIP, SHA-256, CRC |
| `secure_report/replay.py` | Chống replay |
| `secure_report/logger.py` | Ghi audit log |
| `secure_report/benchmark.py` | Benchmark |
| `tests/` | Kiểm thử bảo mật |

Cách chạy nhanh:

```powershell
python -m secure_report.demo
pytest -q
python -m secure_report.benchmark --rounds 3
```

## 9. Kiểm thử chức năng

| Test | Mục tiêu | Kết quả mong muốn |
|---|---|---|
| Demo nhanh | Nén, mã hóa, giải mã, giải nén | DEMO OK |
| Client/server | Gửi file qua TCP | Server nhận và lưu file |
| Metadata | Có đủ trường bắt buộc | Pass |
| Benchmark | Đo 3 file | Tạo benchmark.md/csv |

## 10. Kiểm thử bảo mật

| Test | Mô tả | Kết quả |
|---|---|---|
| `test_valid_flow.py` | Gói hợp lệ | Pass |
| `test_tampering_ciphertext.py` | Sửa ciphertext | Bị từ chối |
| `test_invalid_key.py` | Sai khóa | Bị từ chối |
| `test_corrupt_zip_after_decrypt.py` | ZIP lỗi sau giải mã | Bị từ chối |
| `test_replay.py` | Gửi lại gói cũ | Bị từ chối |
| `test_wrong_receiver.py` | Sai người nhận | Bị từ chối |
| `test_metadata_fields.py` | Kiểm tra metadata | Pass |

Kết quả chạy trên máy thử nghiệm: `7 passed`.

## 11. Benchmark hiệu năng

Benchmark đo trên 3 file mẫu: small, medium, large. Mỗi file được xử lý qua quy trình nén, mã hóa, giải mã, giải nén và kiểm tra hash. Kết quả chi tiết nằm trong `docs/benchmark.md` và `docs/benchmark.csv`.

Các chỉ số chính:

- Kích thước file gốc.
- Kích thước sau nén.
- Tỉ lệ nén.
- Thời gian nén.
- Thời gian mã hóa.
- Thời gian giải mã/giải nén tổng.

## 12. Bảng kế thừa và nâng cấp

| Thành phần | Bài khóa trước | Nhóm kế thừa | Nhóm nâng cấp | Minh chứng |
|---|---|---|---|---|
| Ý tưởng | Gửi báo cáo qua client/server | Giữ ý tưởng gửi nhận file | Thêm bảo mật toàn diện | README, code |
| Nén | ZIP cơ bản | Giữ nén ZIP | Thêm metadata, hash ZIP, CRC | compression.py |
| Mã hóa | Cơ chế cũ/đơn giản | Giữ ý tưởng mã hóa | AES-256-GCM có xác thực | crypto_utils.py |
| Giao thức | Gửi file qua mạng | Giữ client/server | Thêm package SCFR + length-prefix | network.py |
| Toàn vẹn | Chưa đầy đủ | Không dùng nguyên mẫu | SHA-256 + AES-GCM tag | tests |
| Chống replay | Chưa có | Không kế thừa | ReplayCache package_id | replay.py |
| Logging | Chưa đầy đủ | Không kế thừa | Audit log an toàn | logger.py |
| Benchmark | Chưa đầy đủ | Không kế thừa | Benchmark 3 file | benchmark.md |

## 13. Kết luận và hướng phát triển

Hệ thống đã đáp ứng yêu cầu đề tài 4: nén dữ liệu, mã hóa có xác thực, truyền tải, giải mã, giải nén và kiểm tra toàn vẹn. Hệ thống có khả năng phát hiện ciphertext bị sửa, ZIP bị lỗi, sai khóa, sai người nhận và replay. Nhóm cũng bổ sung test report, benchmark report, threat model, sơ đồ giao thức và báo cáo PDF.

Hạn chế hiện tại là khóa AES demo được chia sẻ sẵn giữa client và server. Trong sản phẩm thực tế, nên nâng cấp thêm RSA-OAEP hoặc ECDH/X25519 để trao đổi khóa phiên, thêm chữ ký số người gửi và xây dựng giao diện web.


## Phụ lục - Giao diện Web UI demo

Ngoài giao diện dòng lệnh, hệ thống được bổ sung Web UI bằng Flask để quá trình demo dễ hiểu hơn. Web UI cho phép người dùng upload file báo cáo, tạo gói tin `.scfr`, upload gói tin để giải mã. Phiên bản mới bổ sung phần **Test bảo mật tự chọn file**, nghĩa là sinh viên có thể chọn file bất kỳ rồi chọn loại kiểm thử: file hợp lệ, sửa ciphertext, sửa file nén, replay hoặc sai người nhận. Ngoài ra giao diện vẫn giữ phần test nhanh bằng dữ liệu mẫu để demo trong thời gian ngắn. Giao diện này không thay thế test tự động bằng pytest mà chỉ đóng vai trò minh chứng trực quan cho video demo và thuyết trình.

Cách chạy:

```powershell
python -m secure_report.web_app
```

Sau đó mở `http://127.0.0.1:5000` trên trình duyệt.


### Phụ lục A.1 - Test bảo mật tự chọn file trên giao diện

Phần này giúp quá trình demo trực quan hơn so với việc chỉ bấm các nút test mẫu. Người dùng tự chọn file báo cáo trên máy, sau đó chọn loại kiểm thử cần thực hiện. Hệ thống sẽ tự tạo gói `.scfr`, tự thực hiện thao tác tấn công giả lập nếu cần, rồi hiển thị kết quả PASS/FAIL trên giao diện.

| Loại test tự chọn | Mục đích | Kết quả đúng |
|---|---|---|
| File hợp lệ | Kiểm tra luồng nén, mã hóa, giải mã, giải nén | File được khôi phục và hash khớp |
| Sửa ciphertext | Giả lập gói `.scfr` bị chỉnh sửa | AES-GCM từ chối giải mã |
| Sửa file nén | Giả lập ZIP bị lỗi sau khi giải mã | SHA-256/ZIP CRC phát hiện lỗi |
| Replay | Gửi lại đúng gói tin cũ lần thứ hai | ReplayCache phát hiện package_id đã xử lý |
| Sai người nhận | Người nhận không đúng cố mở gói tin | Hệ thống từ chối theo receiver_id |

File sinh ra khi test tự chọn được lưu tại `outgoing/web/`, file giải mã thành công được lưu tại `received/web/custom_tests/`, log nằm trong `logs/audit.log`.
