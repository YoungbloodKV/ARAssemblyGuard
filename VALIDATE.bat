@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv-app\Scripts\python.exe" (
  echo Please run SETUP.bat first.
  exit /b 1
)
".venv-app\Scripts\python.exe" -X utf8 -m Backend.launcher validate %*
exit /b %errorlevel%
