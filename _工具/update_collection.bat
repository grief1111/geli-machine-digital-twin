@echo off
chcp 65001 >nul
rem Locate a usable Python interpreter (does not rely on system PATH)
set "PY=C:\Users\gyf07\.workbuddy\binaries\python\versions\3.13.12\python.exe"
if not exist "%PY%" set "PY=C:\Users\gyf07\AppData\Local\DoubaoWork\User Data\sandbox_runtime\bases\fa694f517e5995233c80a9a8db5212c2\python\python.exe"
if not exist "%PY%" (
    where python >nul 2>nul && set "PY=python"
)
if not exist "%PY%" (
    echo [ERROR] Python interpreter not found. Please contact the assistant.
    pause
    exit /b 1
)
"%PY%" "%~dp0build_collection.py"
if errorlevel 1 (
    echo [FAILED] Collection build failed. Please contact the assistant.
) else (
    echo [DONE] Collection updated, browser opened.
)
pause
