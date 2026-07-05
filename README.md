# FIT4012 - Đề tài 4: Secure Compressed Financial Report

## 1. Giới thiệu

Đây là project bài tập lớn học phần **FIT4012 - Nhập môn An toàn bảo mật thông tin**.

Tên đề tài:

**Secure Compressed Financial Report - Gửi báo cáo tài chính có nén dữ liệu**

Hệ thống mô phỏng quá trình gửi báo cáo tài chính an toàn. File báo cáo sẽ được xử lý theo quy trình:

1. Người dùng upload file báo cáo tài chính.
2. Hệ thống nén file để giảm kích thước truyền tải.
3. Hệ thống mã hóa file đã nén bằng AES-256-GCM.
4. Hệ thống tạo gói tin bảo mật `.scfr`.
5. Người nhận upload gói `.scfr` để giải mã.
6. Hệ thống giải mã, giải nén và kiểm tra toàn vẹn bằng SHA-256.
7. Hệ thống ghi log và hỗ trợ kiểm thử bảo mật.

Project có giao diện **Web UI** để dễ thao tác, upload file, mã hóa, giải mã và chạy các test bảo mật.

---

## 2. Công nghệ sử dụng

- Python 3.10 trở lên
- Flask
- cryptography
- pytest
- ZIP compression
- AES-256-GCM
- SHA-256

---

## 3. Chức năng chính

Hệ thống có các chức năng chính sau:

- Upload file báo cáo tài chính.
- Nén file trước khi mã hóa.
- Mã hóa file nén bằng AES-256-GCM.
- Tạo metadata cho mỗi gói tin.
- Giải mã gói `.scfr`.
- Giải nén file sau khi giải mã.
- So sánh hash SHA-256 để kiểm tra toàn vẹn.
- Phát hiện ciphertext bị sửa.
- Phát hiện file nén bị lỗi.
- Phát hiện replay package.
- Phát hiện sai người nhận.
- Ghi audit log.
- Chạy benchmark với nhiều kích thước file.
- Chạy test bảo mật bằng pytest.

Metadata của gói tin gồm:

- `package_id`
- `session_id`
- `sender_id`
- `receiver_id`
- tên file gốc
- kích thước file gốc
- kích thước sau nén
- thuật toán nén
- thời gian nén
- thời gian mã hóa
- hash SHA-256 của file gốc
- nonce dùng cho AES-GCM

---

## 4. Cấu trúc thư mục

```text
fit4012_de_tai_4_secure_report/
│
├── secure_report/              # Mã nguồn chính
│   ├── web_app.py              # Web UI Flask
│   ├── package.py              # Xử lý nén, mã hóa, giải mã, giải nén
│   ├── crypto_utils.py         # Tạo khóa, AES-GCM, hash
│   ├── compression.py          # Nén và giải nén ZIP
│   ├── replay.py               # Chống replay
│   ├── logger.py               # Ghi log
│   ├── keygen.py               # Tạo khóa AES
│   ├── benchmark.py            # Benchmark hiệu năng
│   ├── demo.py                 # Demo CLI
│   ├── templates/              # HTML giao diện web
│   └── static/                 # CSS giao diện web
│
├── sample_data/                # File báo cáo mẫu
├── tests/                      # Test bảo mật bằng pytest
├── docs/                       # Tài liệu, benchmark, test report
├── report/                     # Báo cáo PDF/Markdown
├── figures/                    # Sơ đồ kiến trúc, sequence diagram
├── keys/                       # Khóa AES, không push lên GitHub
├── outgoing/                   # Gói tin đã nén + mã hóa
├── received/                   # File sau khi giải mã + giải nén
├── logs/                       # Audit log
├── requirements.txt
├── pytest.ini
└── README.md
```

---

## 5. Cài đặt project

### Bước 1: Clone project từ GitHub

```powershell
git clone https://github.com/trggkien12/ATBMTT-N5-De-tai-4-Secure-Compressed-Financial-Report.git
```

### Bước 2: Vào thư mục project

```powershell
cd ATBMTT-N5-De-tai-4-Secure-Compressed-Financial-Report
```

Nếu chạy từ thư mục đã giải nén sẵn, ví dụ:

```powershell
cd "D:\BTL ALL\BTL N2 K3\ATBMTT\fit4012_de_tai_4_secure_report2"
```

### Bước 3: Cài thư viện

```powershell
pip install -r requirements.txt
```

Nếu thiếu Flask thì cài thêm:

```powershell
pip install flask
```

---

## 6. Tạo khóa AES

Trước khi chạy hệ thống, cần tạo khóa AES-256:

```powershell
python -m secure_report.keygen --force
```

Sau khi chạy thành công, hệ thống tạo file:

```text
keys/demo_aes.key
```

Lưu ý:

- File key dùng để mã hóa và giải mã.
- Không được upload thư mục `keys/` lên GitHub.
- Nếu tạo lại key mới, các gói `.scfr` cũ có thể không giải mã được nữa.

---

## 7. Chạy giao diện Web UI

Chạy lệnh:

```powershell
python -m secure_report.web_app
```

Nếu chạy thành công sẽ hiện dạng:

```text
Running on http://127.0.0.1:5000
```

Sau đó mở trình duyệt và truy cập:

```text
http://127.0.0.1:5000
```

Khi Web UI đang chạy, không được tắt cửa sổ PowerShell. Muốn dừng server web thì bấm:

```text
Ctrl + C
```

---

## 8. Cách sử dụng Web UI

### 8.1. Upload báo cáo để nén và mã hóa

Tại phần:

```text
Upload báo cáo để nén + mã hóa
```

Thực hiện:

1. Bấm `Choose File`.
2. Chọn file báo cáo, ví dụ:

```text
sample_data/report_small.csv
```

3. Nhập Sender ID:

```text
sender_demo
```

4. Nhập Receiver ID:

```text
receiver_demo
```

5. Bấm:

```text
Nén & mã hóa
```

Sau khi thành công, hệ thống sẽ tạo gói tin đã nén và mã hóa.

File được tạo tại:

```text
outgoing/web/
```

Ví dụ:

```text
outgoing/web/report_small_xxxxx.scfr
outgoing/web/report_small_xxxxx.metadata.json
```

Trong đó:

- `.scfr` là gói tin đã nén + mã hóa.
- `.metadata.json` là file metadata.

---

### 8.2. Giải mã và kiểm tra toàn vẹn

Tại phần:

```text
Upload gói .scfr để giải mã
```

Thực hiện:

1. Bấm `Choose File`.
2. Chọn file `.scfr` trong thư mục:

```text
outgoing/web/
```

3. Nhập Expected Receiver ID:

```text
receiver_demo
```

4. Bấm:

```text
Giải mã & kiểm tra
```

Nếu hợp lệ, hệ thống sẽ:

1. Giải mã AES-GCM.
2. Giải nén ZIP.
3. Tính lại SHA-256.
4. So sánh với hash gốc trong metadata.
5. Lưu file kết quả.

File sau giải mã và giải nén nằm tại:

```text
received/web/
```

Ví dụ:

```text
received/web/report_small.csv
```

---

### 8.3. Test bảo mật tự chọn file

Tại phần:

```text
Test bảo mật tự chọn file
```

Thực hiện:

1. Chọn file bất kỳ, ví dụ:

```text
sample_data/report_small.csv
```

2. Chọn loại test:

```text
File hợp lệ
Sửa ciphertext
Sửa file nén
Replay
Sai người nhận
```

3. Bấm:

```text
Chạy test với file tôi chọn
```

Ý nghĩa các test:

| Test | Ý nghĩa |
|---|---|
| File hợp lệ | File đúng được nén, mã hóa, giải mã, giải nén thành công |
| Sửa ciphertext | Giả lập kẻ tấn công sửa dữ liệu đã mã hóa |
| Sửa file nén | Giả lập file ZIP bị lỗi sau khi giải mã |
| Replay | Giả lập gửi lại gói tin cũ |
| Sai người nhận | Người nhận không đúng cố mở gói tin |

Với các test tấn công, kết quả `PASS` nghĩa là hệ thống đã phát hiện và chặn đúng lỗi.

---

## 9. Các thư mục kết quả

Sau khi chạy Web UI, các file sẽ xuất hiện ở các thư mục sau:

| Thư mục | Ý nghĩa |
|---|---|
| `outgoing/web/` | Chứa gói `.scfr` đã nén + mã hóa |
| `outgoing/web/` | Chứa file `.metadata.json` |
| `received/web/` | Chứa file sau giải mã + giải nén |
| `logs/audit.log` | Chứa log hệ thống |
| `data/` | Chứa dữ liệu chống replay |

Mở nhanh thư mục gói đã mã hóa:

```powershell
explorer outgoing\web
```

Mở nhanh thư mục file đã giải mã:

```powershell
explorer received\web
```

Mở log:

```powershell
notepad logs\audit.log
```

---

## 10. Chạy test bảo mật bằng pytest

Ngoài Web UI, có thể chạy test tự động bằng lệnh:

```powershell
pytest -q
```

Nếu thành công sẽ hiện dạng:

```text
7 passed
```

Các test gồm:

- Test file hợp lệ.
- Test ciphertext bị sửa.
- Test file nén bị lỗi.
- Test sai khóa.
- Test replay.
- Test sai người nhận.
- Test kiểm tra hash sau giải nén.

---

## 11. Chạy benchmark

Chạy lệnh:

```powershell
python -m secure_report.benchmark --rounds 3
```

Sau khi chạy, hệ thống tạo kết quả tại:

```text
docs/benchmark.csv
docs/benchmark.md
```

Mở file benchmark:

```powershell
notepad docs\benchmark.md
```

Benchmark đo các thông tin:

- Kích thước file gốc.
- Kích thước sau nén.
- Tỉ lệ nén.
- Thời gian nén.
- Thời gian mã hóa.
- Thời gian giải mã.
- Thời gian giải nén.

---

## 12. Chạy demo CLI nếu cần

Có thể chạy demo nhanh bằng terminal:

```powershell
python -m secure_report.demo
```

Kết quả demo sẽ tạo:

```text
outgoing/demo_report.scfr
outgoing/demo_report.metadata.json
received/demo/report_small.csv
```

---

## 13. Các lệnh chạy nhanh từ đầu

Chạy lần lượt:

```powershell
pip install -r requirements.txt
python -m secure_report.keygen --force
python -m secure_report.web_app
```

Sau đó mở:

```text
http://127.0.0.1:5000
```

Muốn kiểm thử thêm:

```powershell
pytest -q
python -m secure_report.benchmark --rounds 3
```

---


## 14. Tác giả

Nhóm thực hiện: Nhóm 5

Thành Viên: 

            Đỗ Trung Kiên
            Nguyễn Trung Kiên
            Trương Triệu Việt Hoàng
            Đinh Mạnh Tú

Học phần: FIT4012 - Nhập môn An toàn bảo mật thông tin

Đề tài: Secure Compressed Financial Report
