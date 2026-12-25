@echo off
rem Runs the full pipeline once: load, audit, weather history, quality checks, publish.
setlocal
for %%I in ("%~dp0..\..") do set "I360_ROOT=%%~fI"
cd /d "%I360_ROOT%\python"
if not exist .venv\Scripts\python.exe (echo Run 1_setup_environment.bat first. & timeout /t 30 & exit /b 1)
.venv\Scripts\python.exe -m Automation.run_pipeline %*
set "CODE=%ERRORLEVEL%"
if "%CODE%"=="2" echo Another run is active. Nothing was changed.
if "%CODE%"=="1" echo The run failed. See automation\logs.
timeout /t 10
exit /b %CODE%
