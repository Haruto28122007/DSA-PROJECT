@echo off
setlocal EnableExtensions DisableDelayedExpansion
if /i "%~1"=="--menu" goto init
rem Giu cua so cha de doc loi neu menu con dung bat thuong.
"%ComSpec%" /d /c ""%~f0" --menu"
if errorlevel 1 (
 echo Menu da dung bat thuong. Hay chup lai thong bao loi phia tren.
 pause
)
exit /b 0

:init
cd /d "%~dp0" || exit /b 1
set "PYTHONUTF8=1"
set "PY=py -3"
%PY% -c "import sys; sys.exit(sys.version_info < (3,10))" >nul 2>&1
if not errorlevel 1 goto menu
set "PY=python"
%PY% -c "import sys; sys.exit(sys.version_info < (3,10))" >nul 2>&1
if not errorlevel 1 goto menu
echo Khong tim thay Python 3.10 tro len.
exit /b 1

:menu
echo.
echo ===== PHONG KHAM - NHOM 09 =====
echo 1. Web - http://127.0.0.1:8080/
echo 2. Giao dien dong lenh
echo 3. Kiem thu
echo 4. Chay benchmark ngay - tu sao luu ket qua cu
echo 0. Thoat
choice /c 12340 /m "Chon"
if errorlevel 6 exit /b 1
if errorlevel 5 exit /b 0
if errorlevel 4 goto do4
if errorlevel 3 goto do3
if errorlevel 2 goto do2
if errorlevel 1 goto do1
goto menu

:do4
echo Dang chuan bi benchmark...
if not exist "benchmark.py" (
 echo Khong tim thay benchmark.py. Hay giai nen va dat CHAY.bat cung thu muc voi benchmark.py.
 goto result
)
%PY% -c "from pathlib import Path; import shutil,tempfile; root=Path('evidence'); root.mkdir(exist_ok=True); files=[root/n for n in ('raw.csv','summary.csv','environment.txt') if (root/n).is_file()]; dst=Path(tempfile.mkdtemp(prefix='backup_',dir=root)) if files else None; [shutil.copy2(p,dst) for p in files]; print('Sao luu:',dst) if files else None"
if errorlevel 1 (
 echo Khong sao luu duoc. Hay dong Excel va kiem tra quyen ghi.
 goto result
)
echo Dang do 10.000 va 100.000 ho so. Co the mat vai phut, vui long doi.
%PY% -u benchmark.py
if errorlevel 1 (
 echo Benchmark gap loi. Hay chup lai cac dong loi ben tren.
) else (
 echo Da chay xong benchmark. Xem thu muc evidence.
)
goto result

:do3
%PY% -m unittest discover -s tests -v
goto result

:do2
%PY% -m presentation.cli_app
goto result

:do1
echo Luu JSON roi nhan Ctrl+C trong cua so may chu de dung web.
start "" /b powershell -NoProfile -Command "Start-Sleep 2; Start-Process 'http://127.0.0.1:8080/'"
start "May chu web" /wait %PY% -m presentation.web_visualizer
goto result

:result
echo.
echo Nhan phim bat ky de quay lai menu.
pause >nul
goto menu
