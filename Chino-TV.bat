@echo off
setlocal
set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"
if exist "%SCRIPT_DIR%venv\Scripts\pythonw.exe" (
    start "" "%SCRIPT_DIR%venv\Scripts\pythonw.exe" "%SCRIPT_DIR%panel_control.py"
    goto :eof
)
where pythonw >nul 2>&1
if %errorlevel%==0 (
    start "" pythonw "%SCRIPT_DIR%panel_control.py"
) else (
    start "" "C:\Python314\pythonw.exe" "%SCRIPT_DIR%panel_control.py"
)
endlocal
