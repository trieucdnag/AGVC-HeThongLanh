#!/bin/bash
# Gửi dữ liệu giả lập lên broker trong config.json (Ctrl+C để dừng)
cd "$(dirname "$0")/.."
source .venv/bin/activate
python gia_lap_esp32.py "$@"
