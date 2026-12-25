@echo off
rem OPTIONAL. Loads the same data into a PostgreSQL server that you already run, then compares the row counts.
rem You type the password in this window. It is not shown and not saved.
setlocal
for %%I in ("%~dp0..\..") do set "I360_ROOT=%%~fI"
cd /d "%I360_ROOT%\python"
if not exist .venv\Scripts\python.exe (echo Run 1_setup_environment.bat first. & timeout /t 30 & exit /b 1)
.venv\Scripts\python.exe -m Automation.load_postgres %*
echo.
echo The report still reads the CSV files that the pipeline publishes, so it works with either database.
pause
