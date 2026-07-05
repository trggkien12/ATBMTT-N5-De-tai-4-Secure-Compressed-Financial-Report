# Kịch bản video demo 5-7 phút

## 0:00 - 0:40: Giới thiệu

- Tên đề tài: Secure Compressed Financial Report.
- Bối cảnh: báo cáo tài chính lớn cần nén để giảm kích thước và mã hóa để bảo mật khi truyền qua mạng.
- Điểm kế thừa: ý tưởng client/server gửi báo cáo từ bài khóa trước.
- Điểm nâng cấp: AES-256-GCM, metadata, hash, replay protection, test bảo mật, benchmark.

## 0:40 - 1:40: Giải thích luồng xử lý

Mở `figures/flowchart.mmd` hoặc `docs/protocol_design.md` và nói:

1. Client chọn file báo cáo.
2. Hệ thống tính SHA-256 file gốc.
3. File được nén bằng ZIP Deflate.
4. ZIP được mã hóa bằng AES-256-GCM.
5. Metadata được đưa vào AAD để phát hiện sửa metadata.
6. Server nhận gói tin, kiểm tra replay, giải mã, giải nén và so sánh hash.

## 1:40 - 2:30: Demo nhanh

```powershell
python -m secure_report.demo
```

Giải thích kết quả `DEMO OK`, đường dẫn package, file output, hash và compression ratio.

## 2:30 - 3:40: Demo client/server

Terminal 1:

```powershell
python -m secure_report.keygen --force
python -m secure_report.server --host 127.0.0.1 --port 9999
```

Terminal 2:

```powershell
python -m secure_report.client sample_data/report_small.csv --host 127.0.0.1 --port 9999
```

Nói rõ: server là người nhận, client là người gửi.

## 3:40 - 4:50: Test bảo mật

```powershell
pytest -q
```

Giải thích các case: valid flow, sửa ciphertext, sai khóa, replay, sai người nhận, ZIP lỗi.

## 4:50 - 5:50: Benchmark

```powershell
python -m secure_report.benchmark --rounds 3
notepad docsenchmark.md
```

Giải thích: đo tỉ lệ nén và thời gian xử lý với 3 file kích thước khác nhau.

## 5:50 - 7:00: Kết luận

- Đã đáp ứng quy trình nén -> mã hóa -> truyền -> giải mã -> giải nén -> kiểm tra toàn vẹn.
- Hệ thống phát hiện sửa dữ liệu, sai khóa, replay và sai người nhận.
- Hướng phát triển: dùng RSA-OAEP để trao đổi khóa, thêm giao diện web, thêm chữ ký số người gửi.
