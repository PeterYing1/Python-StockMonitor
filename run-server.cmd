@echo off
setlocal

set "PROJECT_DIR=%~dp0"
set "PYTHON_EXE=C:\Users\peter\AppData\Local\Programs\Python\Python314\python.exe"
set "VENV_PYTHON=%PROJECT_DIR%.venv\Scripts\python.exe"
if "%STOCK_MONITOR_PORT%"=="" set "STOCK_MONITOR_PORT=9092"

cd /d "%PROJECT_DIR%"

if not exist "%PYTHON_EXE%" (
    echo Python was not found at:
    echo %PYTHON_EXE%
    echo.
    echo Update PYTHON_EXE in run-server.cmd to point to your installed python.exe.
    exit /b 1
)

if not exist "%VENV_PYTHON%" (
    echo Creating virtual environment...
    "%PYTHON_EXE%" -m venv .venv
    if errorlevel 1 exit /b 1
)

"%VENV_PYTHON%" -c "import uvicorn" >nul 2>nul
if errorlevel 1 (
    echo Installing dependencies...
    "%VENV_PYTHON%" -m pip install -r requirements.txt
    if errorlevel 1 exit /b 1
)

netstat -ano -p tcp | findstr /R /C:":%STOCK_MONITOR_PORT% .*LISTENING" >nul
if not errorlevel 1 (
    echo Port %STOCK_MONITOR_PORT% is already in use.
    echo.
    echo If the stock monitor is already running, open:
    echo http://127.0.0.1:%STOCK_MONITOR_PORT%
    echo.
    echo To start another copy on a different port:
    echo set STOCK_MONITOR_PORT=8001
    echo run-server.cmd
    exit /b 1
)

echo Starting Python Stock Monitor at http://127.0.0.1:%STOCK_MONITOR_PORT%
"%VENV_PYTHON%" -m uvicorn app.main:app --host 127.0.0.1 --port %STOCK_MONITOR_PORT% --reload --no-use-colors %*
