# Benchmark report - Đề tài 4

Bảng này đo quy trình nén → mã hóa AES-GCM → giải mã → giải nén → kiểm tra hash.

| File | Kích thước gốc | Sau nén | Tỉ lệ nén | Nén (ms) | Mã hóa (ms) | Tạo gói TB (ms) | Nhận/verify TB (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|
| sample_data\report_small.csv | 6971 | 1315 | 0.188639 | 0.35 | 0.046 | 1.237 | 1.632 |
| sample_data\report_medium.csv | 130166 | 7944 | 0.06103 | 3.901 | 0.062 | 5.044 | 1.833 |
| sample_data\report_large.csv | 694041 | 34476 | 0.049674 | 34.781 | 0.074 | 29.68 | 3.851 |
