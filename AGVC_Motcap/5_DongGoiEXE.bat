@echo off
chcp 65001 >nul
cd /d "%~dp0"
call .venv\Scripts\activate.bat
pip install pyinstaller
pyinstaller --noconfirm --onedir --name AGVC_Motcap --collect-all streamlit --collect-all CoolProp --collect-all plotly --collect-submodules paho --copy-metadata streamlit run_app.py
copy /y app.py dist\AGVC_Motcap\
copy /y config.json dist\AGVC_Motcap\
echo.
echo ==== XONG: thu muc dist\AGVC_Motcap (chep ca thu muc cho may khac, chay AGVC_Motcap.exe) ====
pause
