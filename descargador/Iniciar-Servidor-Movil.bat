@echo off
title Descargador YouTube - Servicio local Zimu Subtitler
chcp 65001 >nul
setlocal
set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"
if exist "C:\Python314\python.exe" (
    "C:\Python314\python.exe" "%SCRIPT_DIR%servidor_movil.py"
) else if exist "%SCRIPT_DIR%..\venv\Scripts\python.exe" (
    "%SCRIPT_DIR%..\venv\Scripts\python.exe" "%SCRIPT_DIR%servidor_movil.py"
) else (
    python "%SCRIPT_DIR%servidor_movil.py"
)
pause
endlocal
