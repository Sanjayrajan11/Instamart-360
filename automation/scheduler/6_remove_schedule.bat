@echo off
rem Removes the hourly weather task. The stored weather history stays in the database.
setlocal
for %%I in ("%~dp0..\..") do set "I360_ROOT=%%~fI"
cd /d "%I360_ROOT%\python"
.venv\Scripts\python.exe -m Automation.schedule remove
timeout /t 15
