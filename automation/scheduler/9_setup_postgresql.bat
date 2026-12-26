@echo off
rem ONE TIME. Creates the live weather database on the PostgreSQL server of this computer, then starts the 15-minute task.
rem You type the passwords in this window. They are not shown and not written to any file.
setlocal
title Instamart 360 - live weather setup
for %%I in ("%~dp0..\..") do set "I360_ROOT=%%~fI"
cd /d "%I360_ROOT%\python"
if not exist .venv\Scripts\python.exe (echo Run 1_setup_environment.bat first. & pause & exit /b 1)
.venv\Scripts\python.exe -m pip install --quiet --disable-pip-version-check --no-cache-dir -r ..\requirements.txt
if errorlevel 1 (echo The Python packages could not be installed. Check the internet connection. & pause & exit /b 1)
.venv\Scripts\python.exe -m Automation.setup_postgres %*
if errorlevel 1 (echo. & echo The 15-minute task was NOT started. & pause & exit /b 1)
.venv\Scripts\python.exe -m Automation.schedule live
echo.
echo You can close this window.
pause
