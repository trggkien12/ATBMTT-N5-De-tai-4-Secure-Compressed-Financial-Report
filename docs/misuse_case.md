# Misuse case

## Tài sản cần bảo vệ

- Nội dung báo cáo tài chính.
- Khóa AES dùng để mã hóa/giải mã.
- Metadata quan trọng: sender, receiver, package_id, session_id, hash, kích thước, thời gian.
- Log kiểm toán.

## Kịch bản tấn công và cách phòng thủ

| Kịch bản sai/tấn công | Mục tiêu của kẻ tấn công | Cơ chế phòng thủ | Test |
|---|---|---|---|
| Sửa ciphertext | Làm thay đổi nội dung báo cáo | AES-GCM tag phát hiện sửa đổi | `test_tampering_ciphertext.py` |
| Gửi lại gói tin cũ | Replay báo cáo đã gửi | `package_id` + `ReplayCache` | `test_replay.py` |
| Dùng sai khóa | Mở trái phép báo cáo | AES-GCM không giải mã được | `test_invalid_key.py` |
| Sửa ZIP sau khi giải mã | Làm hỏng/đổi nội dung file nén | SHA-256 ZIP + CRC ZIP | `test_corrupt_zip_after_decrypt.py` |
| Sai người nhận | Người không đúng quyền mở file | Kiểm tra `receiver_id` | `test_wrong_receiver.py` |
