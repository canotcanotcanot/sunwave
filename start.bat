@echo off
chcp 65001 >nul
setlocal EnableExtensions
cd /d "%~dp0"
title SUNWAVE

rem ===== 1. Find Python =====
set "PY="
where py >nul 2>&1 && set "PY=py -3"
if not defined PY (
    where python >nul 2>&1 && set "PY=python"
)

rem ===== 2. Install Python if missing =====
if not defined PY (
    echo [*] Python not found. Installing via winget...
    where winget >nul 2>&1
    if errorlevel 1 (
        echo [!] winget not available. Install Python 3.10+ from https://www.python.org/downloads/
        echo     and tick "Add Python to PATH", then run this file again.
        pause
        exit /b 1
    )
    winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
    echo.
    echo [*] Python installed. Close this window and run start.bat again
    echo     so that PATH is refreshed.
    pause
    exit /b 0
)

rem ===== 3. Virtual environment =====
if not exist ".venv\Scripts\python.exe" (
    echo [*] Creating virtual environment...
    %PY% -m venv .venv
    if errorlevel 1 (
        echo [!] Failed to create venv.
        pause
        exit /b 1
    )
)

set "VPY=.venv\Scripts\python.exe"

rem ===== 4. Dependencies (reinstalled only when requirements.txt changes) =====
if exist requirements.txt (
    fc /b requirements.txt .venv\.req_installed >nul 2>&1
    if errorlevel 1 (
        echo [*] Installing dependencies...
        "%VPY%" -m pip install --upgrade pip -q
        "%VPY%" -m pip install -r requirements.txt
        if errorlevel 1 (
            echo [!] Dependency install failed. Check your internet connection.
            pause
            exit /b 1
        )
        copy /y requirements.txt .venv\.req_installed >nul
    )
)

rem ===== 5. Create .env if missing =====
if not exist ".env" type nul > ".env"

rem ===== 6. Run =====
cls
"%VPY%" main.py %*

echo.
pause
endlocal