@echo off
cd /d "%~dp0"
set "PY="

where py >nul 2>&1
if not errorlevel 1 (
    py -3 -c "import sys" >nul 2>&1
    if not errorlevel 1 set "PY=py -3"
)

if not defined PY (
    where python >nul 2>&1
    if not errorlevel 1 (
        python -c "import sys" >nul 2>&1
        if not errorlevel 1 set "PY=python"
    )
)

if not defined PY (
    echo [ERROR] Python 3 not found in PATH.
    echo Please install Python 3 and check "Add Python to PATH".
    pause
    exit /b 1
)

echo Starting KT02H20 Safe DSP Console...
echo Using: %PY%
%PY% server.py --open
if errorlevel 1 (
    echo [ERROR] Server exited with code %errorlevel%.
    pause
)
