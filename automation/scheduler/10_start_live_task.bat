@echo off
rem Starts the 15-minute weather task for the Live edition. Run 9_setup_postgresql.bat once before. It changes the existing task and adds no second one.
rem It needs no administrator rights, holds no password and never opens Power BI. Undo it with 6_remove_schedule.bat.
setlocal
for %%I in ("%~dp0..\..") do set "I360_ROOT=%%~fI"
cd /d "%I360_ROOT%\python"
if not exist .venv\Scripts\python.exe (echo Run 1_setup_environment.bat first. & timeout /t 30 & exit /b 1)
.venv\Scripts\python.exe -m Automation.schedule live > "%I360_ROOT%\automation\logs\schedule.log" 2>&1
timeout /t 25 > nul
.venv\Scripts\python.exe -m Automation.schedule status >> "%I360_ROOT%\automation\logs\schedule.log" 2>&1
type "%I360_ROOT%\automation\logs\schedule.log"
timeout /t 8
