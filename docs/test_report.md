# Test report - Đề tài 4

| Mã test | Mục tiêu | File test | Kết quả mong đợi |
|---|---|---|---|
| TC01 | Gửi báo cáo hợp lệ | `tests/test_valid_flow.py` | Giải mã, giải nén thành công, hash trùng |
| TC02 | Sửa ciphertext | `tests/test_tampering_ciphertext.py` | AES-GCM từ chối, raise `IntegrityError` |
| TC03 | Sai khóa | `tests/test_invalid_key.py` | Không giải mã được, raise `IntegrityError` |
| TC04 | Replay gói tin | `tests/test_replay.py` | Lần gửi lại bị từ chối, raise `ReplayDetectedError` |
| TC05 | Sửa file nén sau giải mã | `tests/test_corrupt_zip_after_decrypt.py` | Phát hiện hash/ZIP lỗi, raise `IntegrityError` |
| TC06 | Sai người nhận | `tests/test_wrong_receiver.py` | Từ chối, raise `UnauthorizedReceiverError` |
| TC07 | Kiểm tra metadata bắt buộc | `tests/test_metadata_fields.py` | Metadata có đủ trường theo đề tài 4 |

Chạy toàn bộ test:

```bash
pytest -q
.......                                                                  [100%]
7 passed in 0.52s
```

Mục tiêu của test là chứng minh hệ thống xử lý được cả tình huống đúng và tình huống sai theo yêu cầu bảo mật.
