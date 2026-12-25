@echo off
rem Reads processor, memory, graphics and disk load with tools that Windows already has. Installs nothing.
setlocal
for %%I in ("%~dp0..\..") do set "I360_ROOT=%%~fI"
cd /d "%I360_ROOT%\python"
if not exist .venv\Scripts\python.exe (echo Run 1_setup_environment.bat first. & timeout /t 30 & exit /b 1)
.venv\Scripts\python.exe -m Automation.system_check %*
timeout /t 5
