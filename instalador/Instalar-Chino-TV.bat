@echo off
title Instalador de Zimu Subtitler
chcp 65001 >nul
setlocal
set "SCRIPT_DIR=%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT_DIR%Instalar-Chino-TV.ps1"
echo.
pause
endlocal
