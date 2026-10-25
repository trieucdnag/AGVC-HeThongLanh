@echo off
chcp 65001 >nul
cd /d "%~dp0"
call .venv\Scripts\activate.bat
echo Gia lap ESP32 gui du lieu len broker trong config.json (Ctrl+C de dung)
python gia_lap_esp32.py %*
pause
