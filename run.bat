@echo off
setlocal EnableExtensions
title ATS Resume Scorer - Launcher
cd /d "%~dp0"
set "PY=%~dp0venv\Scripts\python.exe"

if not exist "%PY%" (
    echo The app isn't installed yet. Double-click install.bat first.
    pause
    exit /b 1
)
if not exist ".env" (
    echo WARNING: No .env settings file found. Sign-in and AI suggestions won't work
    echo          until you run install.bat and fill in your keys.
    echo.
)
if exist "C:\msys64\mingw64\bin" set "WEASYPRINT_DLL_DIRECTORIES=C:\msys64\mingw64\bin"

echo Stopping any copy of the app that is already running...
powershell -NoProfile -Command "Get-NetTCPConnection -LocalPort 8000,8501 -State Listen -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue }" >nul 2>&1
timeout /t 2 /nobreak >nul

echo Starting the backend (loading AI models, this takes ~30 seconds)...
start "ATS Backend - close this window to stop" cmd /k ""%PY%" -m uvicorn backend.main:app --host 127.0.0.1 --port 8000"

set /a TRIES=0
:wait_backend
set /a TRIES+=1
powershell -NoProfile -Command "try { Invoke-WebRequest -UseBasicParsing -TimeoutSec 2 http://127.0.0.1:8000/ | Out-Null; exit 0 } catch { exit 1 }" >nul 2>&1
if not errorlevel 1 goto backend_up
if %TRIES% GEQ 90 (
    echo The backend didn't start. Check the "ATS Backend" window for errors.
    pause
    exit /b 1
)
timeout /t 2 /nobreak >nul
goto wait_backend

:backend_up
echo Backend is running at http://localhost:8000
echo Starting the website...
set "BACKEND_URL=http://127.0.0.1:8000"
start "ATS Frontend - close this window to stop" cmd /k ""%PY%" -m streamlit run frontend\streamlit_app.py --server.port 8501 --server.headless true"
echo Waiting for the website to finish loading (this can take up to a minute)...
set /a TRIES=0
:wait_frontend
set /a TRIES+=1
powershell -NoProfile -Command "try { Invoke-WebRequest -UseBasicParsing -TimeoutSec 2 http://127.0.0.1:8501/ | Out-Null; exit 0 } catch { exit 1 }" >nul 2>&1
if not errorlevel 1 goto frontend_up
if %TRIES% GEQ 90 goto frontend_up
timeout /t 2 /nobreak >nul
goto wait_frontend
:frontend_up
start "" http://localhost:8501

echo.
echo The app is open at http://localhost:8501
echo To stop it, close the "ATS Backend" and "ATS Frontend" windows.
timeout /t 10 >nul
