@echo off
rem ======================================================================
rem  DONG GOI BO CAI WINDOWS - PHAN MEM AGVC
rem  Truong Cao dang nghe An Giang - Khoa Dien - Bo mon Dien lanh
rem  Yeu cau: Windows 10/11 64-bit, Python 3.12 (python.org), Inno Setup 6
rem  Nhap dup file nay, chon ung dung, nhap phien ban. Ket qua: packaging\output
rem ======================================================================
setlocal
chcp 65001 >nul
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
cd /d "%~dp0"

set PY=
py -3.12 -c "import sys" >nul 2>&1 && set PY=py -3.12
if not defined PY (
  python -c "import sys; sys.exit(0 if sys.version_info[:2]==(3,12) else 1)" >nul 2>&1 && set PY=python
)
if not defined PY (
  echo.
  echo  KHONG TIM THAY PYTHON 3.12.
  echo  Tai Python 3.12 ban Windows installer 64-bit tai https://www.python.org/downloads/
  echo  Khi cai, danh dau "Add python.exe to PATH". Sau do chay lai file nay.
  echo.
  pause
  exit /b 1
)

if not exist ".venv-build\Scripts\python.exe" (
  echo Tao moi truong Python rieng cho dong goi ^(lan dau, mat vai phut^)...
  %PY% -m venv .venv-build || goto :loi
)
set VPY=%~dp0.venv-build\Scripts\python.exe
echo Cai / kiem tra thu vien dong goi...
"%VPY%" -m pip install --upgrade pip -q || goto :loi
"%VPY%" -m pip install -r requirements-build.txt -q || goto :loi

"%VPY%" dong_goi.py %*
if errorlevel 1 goto :loi
echo.
pause
exit /b 0

:loi
echo.
echo  CO LOI XAY RA - xem thong bao phia tren.
pause
exit /b 1
