@echo off
chcp 65001 >nul
cd /d "%~dp0"
call .venv\Scripts\activate.bat
echo Dang khoi dong... Trinh duyet se tu mo http://localhost:8502
echo Dong cua so nay de tat phan mem.
start "" cmd /c "timeout /t 4 >nul & start http://localhost:8502"
streamlit run app.py --server.address localhost --server.port 8502
