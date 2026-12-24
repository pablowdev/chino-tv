@echo off
setlocal
set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"
if exist "C:\Python314\pythonw.exe" (
    start "" "C:\Python314\pythonw.exe" "%SCRIPT_DIR%descargador_youtube.py"
    goto :eof
)
if exist "%SCRIPT_DIR%..\venv\Scripts\pythonw.exe" (
    start "" "%SCRIPT_DIR%..\venv\Scripts\pythonw.exe" "%SCRIPT_DIR%descargador_youtube.py"
    goto :eof
)
start "" pythonw "%SCRIPT_DIR%descargador_youtube.py"
endlocal
