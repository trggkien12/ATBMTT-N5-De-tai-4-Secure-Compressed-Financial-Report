# Protocol design - Secure Compressed Financial Report

## Luồng xử lý

```text
Sender                         Network/TCP                      Receiver
  | chọn file báo cáo              |                              |
  | tính SHA-256 file gốc          |                              |
  | nén ZIP bằng deflate           |                              |
  | tính SHA-256 ZIP               |                              |
  | tạo metadata                   |                              |
  | AES-256-GCM encrypt ZIP        |                              |
  | metadata làm AAD               |                              |
  | package = MAGIC + metadata + ciphertext                         |
  |------------------------------->|                              |
  |                                | chuyển bytes                 |
  |                                |----------------------------->|
  |                                |                              | parse metadata
  |                                |                              | AES-GCM decrypt với AAD
  |                                |                              | check receiver_id
  |                                |                              | check replay package_id
  |                                |                              | verify compressed_sha256
  |                                |                              | unzip + CRC check
  |                                |                              | verify original_sha256
  |                                |                              | ghi file + audit log
```

## Metadata chính

```json
{
  "version": "2.0",
  "package_id": "uuid",
  "session_id": "uuid",
  "sender_id": "sender_demo",
  "receiver_id": "receiver_demo",
  "timestamp_utc": "2026-...",
  "nonce_b64": "...",
  "encryption_algorithm": "AES-256-GCM",
  "compression_algorithm": "zip-deflate",
  "original_size": 12345,
  "compressed_size": 6789,
  "compression_time_ms": 1.23,
  "encryption_time_ms": 0.45,
  "original_sha256": "...",
  "compressed_sha256": "..."
}
```

## Vì sao dùng AES-GCM?

AES-GCM vừa mã hóa vừa tạo thẻ xác thực. Nếu ciphertext hoặc metadata bị sửa, quá trình giải mã sẽ thất bại. Nhờ vậy hệ thống bảo vệ được tính bí mật và toàn vẹn trong cùng một cơ chế.
