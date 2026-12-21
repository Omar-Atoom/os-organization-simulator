@echo off
cd /d "%~dp0"
python main.py
if errorlevel 1 (
    echo.
    echo Failed to start OS Organization Simulator. Ensure Python 3 is installed.
    pause
)
