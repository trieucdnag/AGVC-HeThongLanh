#!/bin/bash
# Chạy trên máy cá nhân: http://localhost:8504  (đóng cửa sổ Terminal để tắt)
cd "$(dirname "$0")/.."
source .venv/bin/activate
echo "Đang khởi động... trình duyệt sẽ tự mở http://localhost:8504"
(sleep 4; open "http://localhost:8504") &
streamlit run app.py --server.address localhost --server.port 8504
