#!/bin/bash
# Chạy làm webapp cho cả phòng thực hành
cd "$(dirname "$0")/.."
source .venv/bin/activate
IP=$(ipconfig getifaddr en0 2>/dev/null || ipconfig getifaddr en1 2>/dev/null)
echo "==== WEBAPP CHO PHÒNG THỰC HÀNH ===="
echo "Sinh viên mở trình duyệt, gõ:  http://${IP:-<IP-máy-này>}:8504"
echo "(Nếu macOS hỏi cho phép kết nối mạng đến: chọn Allow / Cho phép)"
(sleep 4; open "http://localhost:8504") &
streamlit run app.py --server.address 0.0.0.0 --server.port 8504
