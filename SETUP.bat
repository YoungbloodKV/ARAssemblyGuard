@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  where python >nul 2>nul
  if errorlevel 1 (
    echo Install Python 3.10 or newer from python.org, then rerun SETUP.bat.
    exit /b 1
  )
  python Backend\setup_app.py
) else (
  py -3 Backend\setup_app.py
)
exit /b %errorlevel%
