@echo off
setlocal EnableExtensions
title ATS Resume Scorer - Install
cd /d "%~dp0"
set "LOG=%~dp0install_log.txt"
echo === Install started %DATE% %TIME% === > "%LOG%"

echo.
echo ==========================================================
echo   ATS Resume Scorer - one-click installer
echo   This can take 5-15 minutes the first time.
echo ==========================================================
echo.

REM ---------- 1. Python ----------
set "PY=venv\Scripts\python.exe"
if exist "%PY%" goto have_venv

echo [1/6] Looking for Python...
set "BASEPY="
where py >nul 2>&1 && set "BASEPY=py -3"
if not defined BASEPY (
    where python >nul 2>&1 && set "BASEPY=python"
)
if defined BASEPY goto make_venv

echo       Python not found. Installing Python 3.12 with winget...
winget install --id Python.Python.3.12 -e --silent --accept-package-agreements --accept-source-agreements
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
    set "BASEPY=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
    goto make_venv
)
echo.
echo  ERROR: Could not install Python automatically.
echo  Install Python 3.12 from https://www.python.org/downloads/ (tick "Add to PATH"),
echo  then double-click install.bat again.
echo  ERROR: Python install failed >> "%LOG%"
pause
exit /b 1

:make_venv
echo       Creating virtual environment...
%BASEPY% -m venv venv
if not exist "%PY%" (
    echo  ERROR: Could not create the virtual environment.
    pause
    exit /b 1
)

:have_venv
echo [1/6] Python environment ready.

REM ---------- 2. pip ----------
echo [2/6] Updating pip...
"%PY%" -m pip install --upgrade pip >> "%LOG%" 2>&1

REM ---------- 3. Python packages ----------
echo [3/6] Installing Python packages from requirements.txt...
"%PY%" -m pip install -r requirements.txt
if errorlevel 1 (
    echo  ERROR: Package install failed. See the messages above.
    echo  ERROR: pip install -r requirements.txt failed >> "%LOG%"
    pause
    exit /b 1
)

REM ---------- 4. spaCy language models ----------
echo [4/6] Downloading spaCy language models...
"%PY%" -c "import en_core_web_md" >nul 2>&1 || "%PY%" -m spacy download en_core_web_md
"%PY%" -c "import en_core_web_sm" >nul 2>&1 || "%PY%" -m spacy download en_core_web_sm

REM ---------- 5. PDF export libraries (GTK/Pango for WeasyPrint) ----------
echo [5/6] Checking PDF export libraries...
if exist "C:\msys64\mingw64\bin" set "WEASYPRINT_DLL_DIRECTORIES=C:\msys64\mingw64\bin"
"%PY%" -c "from weasyprint import HTML; HTML(string='x').write_pdf()" >nul 2>&1
if not errorlevel 1 goto pdf_ok

echo       Installing MSYS2 + Pango (needed for PDF reports)...
if not exist "C:\msys64\usr\bin\bash.exe" (
    winget install --id MSYS2.MSYS2 -e --silent --accept-package-agreements --accept-source-agreements
)
if exist "C:\msys64\usr\bin\bash.exe" (
    tasklist /FI "IMAGENAME eq pacman.exe" 2>nul | find /I "pacman.exe" >nul || del /f /q "C:\msys64\var\lib\pacman\db.lck" 2>nul
    echo       Updating MSYS2 packages ^(may take a few minutes^)...
    "C:\msys64\usr\bin\bash.exe" -lc "pacman -Syu --noconfirm"
    "C:\msys64\usr\bin\bash.exe" -lc "pacman -Syu --noconfirm"
    "C:\msys64\usr\bin\bash.exe" -lc "pacman -S --noconfirm --needed mingw-w64-x86_64-pango mingw-w64-x86_64-zlib"
    set "WEASYPRINT_DLL_DIRECTORIES=C:\msys64\mingw64\bin"
)
"%PY%" -c "from weasyprint import HTML; HTML(string='x').write_pdf()" >nul 2>&1
if errorlevel 1 (
    echo       PDF export libraries could not be set up. Scoring will still work;
    echo       only "Download PDF report" will be unavailable.
) else (
    echo       PDF export ready.
)
goto pdf_done
:pdf_ok
echo       PDF export ready.
:pdf_done

REM ---------- 6. Settings file + final check ----------
echo [6/6] Final check...
set "NEW_ENV="
if not exist ".env" (
    copy ".env.example" ".env" >nul
    set "NEW_ENV=1"
)
"%PY%" scripts\check_setup.py >> "%LOG%" 2>&1
echo === Install finished %DATE% %TIME% === >> "%LOG%"

echo.
echo ==========================================================
echo   Check results:
echo ==========================================================
findstr /L /C:"[OK]" /C:"[FAIL]" /C:"[WARN]" /C:"RESULT" "%LOG%"
echo.
echo Full log: install_log.txt
if defined NEW_ENV (
    echo.
    echo  A settings file ^(.env^) was created. Fill in your Supabase and Groq keys,
    echo  save it, then double-click run.bat. Opening it in Notepad now...
    start "" notepad ".env"
) else (
    echo  All set. Double-click run.bat to start the app.
)
echo.
pause
