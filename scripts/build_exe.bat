@echo off
rem Dong goi ClusterLab.exe tren Windows. Chay tu thu muc goc project:
rem     scripts\build_exe.bat
rem Ket qua: dist\ClusterLab.exe

cd /d "%~dp0\.."

python -m pip install -r requirements.txt || goto :error
python -m pip install -e . || goto :error

set QT_QPA_PLATFORM=offscreen
python -m pytest -q || goto :error
set QT_QPA_PLATFORM=

pyinstaller clusterlab.spec --noconfirm --clean || goto :error

echo.
echo Xong: dist\ClusterLab.exe
exit /b 0

:error
echo.
echo Dong goi that bai, xem thong bao loi o tren.
exit /b 1
