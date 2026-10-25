#!/bin/bash
# Đóng gói thành phần mềm chạy độc lập cho máy Mac không cài Python.
# Lưu ý: bản đóng gói chỉ chạy trên cùng loại chip với máy đóng gói (Apple Silicon M1-M4 hoặc Intel).
cd "$(dirname "$0")/.."
source .venv/bin/activate
pip install pyinstaller
pyinstaller --noconfirm --onedir --name AGVC_GhepTang \
  --collect-all streamlit --collect-all CoolProp --collect-all plotly \
  --collect-submodules paho --copy-metadata streamlit run_app.py
cp app.py config.json dist/AGVC_GhepTang/
# Tạo file nhấp đúp để chạy
cat > dist/AGVC_GhepTang/ChayAGVC.command <<'EOS'
#!/bin/bash
cd "$(dirname "$0")"
xattr -dr com.apple.quarantine . 2>/dev/null
./AGVC_GhepTang
EOS
chmod +x dist/AGVC_GhepTang/ChayAGVC.command
echo; echo "==== XONG: thư mục dist/AGVC_GhepTang — chép cả thư mục sang máy Mac khác, nhấp đúp ChayAGVC.command ===="
read -p "Nhấn Enter để đóng..."
