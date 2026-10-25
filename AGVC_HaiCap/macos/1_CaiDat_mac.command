#!/bin/bash
# Cài đặt lần đầu trên macOS (cần Internet)
cd "$(dirname "$0")/.."
echo "==== CÀI ĐẶT PHẦN MỀM AGVC Hai cấp nén (macOS) ===="
if ! command -v python3 >/dev/null 2>&1; then
  echo "[LỖI] Chưa có Python 3. Tải Python 3.12 tại https://www.python.org/downloads/macos/ rồi chạy lại."
  read -p "Nhấn Enter để đóng..."; exit 1
fi
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)' || {
  echo "[LỖI] Cần Python 3.10 trở lên (hiện có: $(python3 --version))."; read -p "Nhấn Enter..."; exit 1; }
[ -d .venv ] || python3 -m venv .venv
[ -f config.json ] || cp config.example.json config.json
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
chmod +x macos/*.command
echo; echo "==== CÀI ĐẶT XONG. Chạy file macos/2_ChayPhanMem_mac.command ===="
read -p "Nhấn Enter để đóng..."
