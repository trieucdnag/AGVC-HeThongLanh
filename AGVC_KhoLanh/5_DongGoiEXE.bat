@echo off
chcp 65001 >nul
cd /d "%~dp0"
call .venv\Scripts\activate.bat
pip install pyinstaller
pyinstaller --noconfirm --onedir --name AGVC_KhoLanh --collect-all streamlit --collect-all CoolProp --collect-all plotly --collect-submodules paho --copy-metadata streamlit run_app.py
copy /y app.py dist\AGVC_KhoLanh\
copy /y config.json dist\AGVC_KhoLanh\
echo.
echo ==== XONG: thu muc dist\AGVC_KhoLanh (chep ca thu muc cho may khac, chay AGVC_KhoLanh.exe) ====
pause
