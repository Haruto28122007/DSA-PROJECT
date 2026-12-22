@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
set "PY=python"
where py >nul 2>&1 && set "PY=py -3"
%PY% -c "import sys; sys.exit(sys.version_info < (3,10))" >nul 2>&1
if errorlevel 1 (
 echo Can cai Python 3.10 tro len.
 pause
 exit /b 1
)

rem [D9] Nhom truong - Lap lai menu sau moi chuc nang. Phim 0 de thoat.
:menu
cls
echo ===== PHONG KHAM - NHOM 09 =====
echo 1. Web - http://127.0.0.1:8080/
echo 2. Giao dien dong lenh
echo 3. Kiem thu
echo 4. Benchmark - ghi lai CSV trong evidence
echo 0. Thoat
choice /c 12340 /m "Chon"
set "MODE=%errorlevel%"
if "%MODE%"=="5" exit /b 0
if "%MODE%"=="1" goto web
if "%MODE%"=="2" goto cli
if "%MODE%"=="3" goto tests
if "%MODE%"=="4" goto benchmark
exit /b 1

rem [D9] Chay Web o cua so rieng va doi den khi dung may chu.
:web
echo Bam Luu JSON tren web, sau do nhan Ctrl+C trong cua so may chu de ve menu.
start "" /b powershell -NoProfile -Command "Start-Sleep 2; Start-Process 'http://127.0.0.1:8080/'"
start "May chu web - Ctrl+C de quay lai menu" /wait %PY% -m presentation.web_visualizer
goto menu

:cli
%PY% -m presentation.cli_app
goto menu

:tests
%PY% -m unittest discover -s tests -v
goto result

rem [D9] Xac nhan truoc khi ghi de minh chung.
:benchmark
echo Dong cac file CSV trong Excel truoc khi do. Ket qua cu se bi ghi de.
choice /c YN /m "Chay benchmark? Y = chay, N = quay lai"
if not "%errorlevel%"=="1" goto menu
%PY% benchmark.py

:result
echo.
echo Nhan phim bat ky de quay lai menu.
pause >nul
goto menu
