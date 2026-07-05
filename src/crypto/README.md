# Crypto module

Code triển khai thật nằm trong `secure_report/crypto_utils.py` và `secure_report/package.py`.

- AES-256-GCM: mã hóa có xác thực.
- AAD: metadata được canonical JSON và đưa vào vùng xác thực.
- Nonce: 96-bit random, tạo mới cho từng gói tin thật.
- Key: sinh bằng `python -m secure_report.keygen --force`, lưu ở `keys/demo_aes.key`, không commit lên GitHub.
