@echo off
cd /d "%~dp0"
curl.exe -fsS http://127.0.0.1:8765/data/catalog.json 2>nul | findstr /C:"hazelnut" >nul
if not errorlevel 1 (
  start "" "http://127.0.0.1:8765/"
  exit /b 0
)
if exist "..\..\work\qwen.gguf" (
  python launch.py --runtime "..\..\work"
) else (
  python launch.py
)
pause
