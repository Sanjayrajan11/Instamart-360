@echo off
rem Creates the Windows task that stores weather once an hour while you are signed in, then starts it once as a test.
rem It needs no administrator rights, holds no password and never opens Power BI. Undo it with 6_remove_schedule.bat.
setlocal
for %%I in ("%~dp0..\..") do set "I360_ROOT=%%~fI"
cd /d "%I360_ROOT%\python"
if not exist .venv\Scripts\python.exe (echo Run 1_setup_environment.bat first. & timeout /t 30 & exit /b 1)
.venv\Scripts\python.exe -m Automation.schedule create > "%I360_ROOT%\automation\logs\schedule.log" 2>&1
timeout /t 25 > nul
.venv\Scripts\python.exe -m Automation.schedule status >> "%I360_ROOT%\automation\logs\schedule.log" 2>&1
type "%I360_ROOT%\automation\logs\schedule.log"
timeout /t 8
