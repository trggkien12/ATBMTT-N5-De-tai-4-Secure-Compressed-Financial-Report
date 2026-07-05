# Gợi ý lịch sử commit GitHub

Đề yêu cầu có lịch sử commit sau thời điểm nhận đề. Khi đưa project lên GitHub, nên commit theo từng bước thay vì upload một lần.

Gợi ý:

```bash
git init
git add README.md requirements.txt .gitignore
git commit -m "init secure compressed financial report project"

git add secure_report/compression.py secure_report/crypto_utils.py secure_report/package.py
git commit -m "add zip compression and AES-GCM secure package"

git add secure_report/client.py secure_report/server.py secure_report/network.py
git commit -m "add client server transfer flow"

git add secure_report/replay.py secure_report/logger.py tests/
git commit -m "add replay protection logging and security tests"

git add secure_report/benchmark.py docs/ sample_data/
git commit -m "add benchmark reports and documentation"

git add report/ figures/ scripts/ src/
git commit -m "add final report figures scripts and submission checklist"
```
