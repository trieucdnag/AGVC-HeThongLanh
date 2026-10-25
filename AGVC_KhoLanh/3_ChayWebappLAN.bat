@echo off
chcp 65001 >nul
cd /d "%~dp0"
call .venv\Scripts\activate.bat
echo ==== CHAY WEBAPP CHO CA PHONG THUC HANH ====
echo Sinh vien mo trinh duyet, go dia chi:  http://[IP may nay]:8502
echo IP cua may nay:
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /c:"IPv4"') do for /f "tokens=*" %%b in ("%%a") do echo    http://%%b:8502
echo (Lan dau Windows hoi tuong lua: chon Allow / Cho phep)
streamlit run app.py --server.address 0.0.0.0 --server.port 8502
