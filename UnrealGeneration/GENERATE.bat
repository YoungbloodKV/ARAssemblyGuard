@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv-app\Scripts\python.exe" (
  echo Run SETUP.bat first.
  exit /b 1
)
".venv-app\Scripts\python.exe" -X utf8 Scripts\task_factory.py %*
exit /b %errorlevel%
