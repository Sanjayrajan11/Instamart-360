@echo off
rem Runs the automated tests. The test payloads never reach the project database.
setlocal
for %%I in ("%~dp0..\..") do set "I360_ROOT=%%~fI"
cd /d "%I360_ROOT%\python"
if not exist .venv\Scripts\python.exe (echo Run 1_setup_environment.bat first. & timeout /t 30 & exit /b 1)
.venv\Scripts\python.exe -m pytest ..\tests -v -p no:cacheprovider --basetemp "%I360_ROOT%\automation\logs\test_tmp" > "%I360_ROOT%\automation\logs\tests_windows.log" 2>&1
type "%I360_ROOT%\automation\logs\tests_windows.log"
timeout /t 8
