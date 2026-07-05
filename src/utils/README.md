# Utils module

Code tiện ích triển khai thật nằm trong:

- `secure_report/compression.py`: nén ZIP, giải nén, SHA-256, kiểm tra CRC.
- `secure_report/replay.py`: lưu `package_id` đã xử lý để chống replay.
- `secure_report/logger.py`: audit log không chứa khóa bí mật hoặc dữ liệu báo cáo dạng rõ.
- `secure_report/network.py`: truyền gói tin qua TCP theo length-prefix.
