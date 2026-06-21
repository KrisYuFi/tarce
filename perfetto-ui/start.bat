@echo off
REM gem5 O3 Pipeline Trace Viewer - Windows 一键启动
set PORT=8080

echo =====================================
echo   gem5 O3 Pipeline Trace Viewer
echo =====================================
echo.
echo   浏览器打开: http://localhost:%PORT%
echo   按 Ctrl+C 停止
echo.

cd /d "%~dp0"
python -m http.server %PORT% --bind 127.0.0.1
pause
