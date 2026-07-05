# Threat model - Đề tài 4

## Tài sản cần bảo vệ

- Nội dung báo cáo tài chính.
- Khóa AES-256 dùng để mã hóa/giải mã.
- Metadata quan trọng: người gửi, người nhận, kích thước file, hash, nonce, package_id.
- File đã nén và ciphertext trong quá trình truyền.
- Log kiểm toán.

## Người dùng hợp lệ

- Sender: người gửi báo cáo.
- Receiver: người nhận báo cáo.
- Server/đường truyền TCP demo: chỉ chuyển gói tin đã mã hóa.

## Tác nhân tấn công giả định

- Kẻ nghe lén đường truyền.
- Kẻ sửa một byte ciphertext.
- Kẻ sửa file nén sau khi giải mã.
- Kẻ gửi lại gói tin cũ để replay.
- Người nhận không đúng định danh.
- Người dùng có sai khóa AES.

## Nguy cơ bảo mật

| Nguy cơ | Cách xử lý trong hệ thống |
|---|---|
| Lộ nội dung báo cáo | Mã hóa AES-256-GCM trước khi truyền |
| Sửa ciphertext | AES-GCM tag phát hiện và từ chối |
| Sửa metadata | Metadata là AAD nên sửa sẽ làm AES-GCM fail |
| Sửa file ZIP sau giải mã | So sánh SHA-256 compressed_sha256 và ZIP CRC |
| Sai file sau giải nén | So sánh original_sha256 |
| Replay gói tin cũ | Lưu package_id đã xử lý |
| Sai người nhận | Kiểm tra receiver_id |
| Lộ khóa trong log | Log không ghi khóa, mật khẩu, plaintext |

## Giới hạn demo

- Khóa AES demo được chia sẻ thủ công qua file `keys/demo_aes.key` để dễ chạy trên lớp.
- Dự án tập trung vào file transmission, chưa triển khai đăng nhập người dùng thật.
- TCP server demo chỉ nhận một gói tin mỗi lần chạy.
