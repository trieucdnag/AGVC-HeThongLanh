@echo off
chcp 65001 >nul
cd /d "%~dp0"
call .venv\Scripts\activate.bat
pip install pyinstaller
pyinstaller --noconfirm --onedir --name AGVC_GhepTang --collect-all streamlit --collect-all CoolProp --collect-all plotly --collect-submodules paho --copy-metadata streamlit run_app.py
copy /y app.py dist\AGVC_GhepTang\
copy /y config.json dist\AGVC_GhepTang\
echo.
echo ==== XONG: thu muc dist\AGVC_GhepTang (chep ca thu muc cho may khac, chay AGVC_GhepTang.exe) ====
pause
