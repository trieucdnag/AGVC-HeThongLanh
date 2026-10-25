@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ==== CAI DAT PHAN MEM AGVC Hai cap nen (chi chay 1 lan, can Internet) ====
where python >nul 2>nul || (echo [LOI] Chua cai Python. Tai Python 3.11/3.12 tai python.org, tick "Add python.exe to PATH". & pause & exit /b)
if not exist .venv python -m venv .venv
if not exist config.json copy config.example.json config.json >nul
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
echo.
echo ==== CAI DAT XONG. Chay file 2_ChayPhanMem.bat ====
pause
