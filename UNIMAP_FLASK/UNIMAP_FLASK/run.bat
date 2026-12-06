@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
title UNIMAP - School 19

echo.
echo  =============================================
echo     UNIMAP - digital school platform
echo  =============================================
echo.

rem ---- 1. Python izdeu ----
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY (
  where python >nul 2>nul && set "PY=python"
)
if not defined PY goto :nopython
%PY% -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" >nul 2>nul
if errorlevel 1 goto :nopython

rem ---- 2. Virtual environment ----
if not exist ".venv\Scripts\python.exe" (
  echo [1/4] Creating virtual environment .venv ...
  %PY% -m venv .venv
  if errorlevel 1 goto :fail
) else (
  echo [1/4] Virtual environment found.
)
set "VPY=.venv\Scripts\python.exe"

rem ---- 3. Libraries ----
echo [2/4] Installing libraries from requirements.txt ...
"%VPY%" -m pip install --disable-pip-version-check --upgrade pip >nul 2>nul
"%VPY%" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto :fail

rem ---- 4. SQLite database ----
echo [3/4] Preparing SQLite database ...
"%VPY%" -m database.seed
if errorlevel 1 goto :fail

rem ---- 5. Server + browser ----
echo [4/4] Starting UNIMAP. The browser will open automatically.
echo        To stop the server close this window or press Ctrl+C.
echo.
"%VPY%" app.py --open
echo.
pause
exit /b 0

:nopython
echo [ERROR] Python 3.9+ was not found.
echo         1) Download Python from https://www.python.org/downloads/
echo         2) During installation tick "Add python.exe to PATH"
echo         3) Run run.bat again.
echo.
pause
exit /b 1

:fail
echo.
echo [ERROR] Something went wrong. Read the messages above.
echo         Check the internet connection (needed once to install libraries).
echo.
pause
exit /b 1
