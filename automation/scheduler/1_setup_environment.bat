@echo off
rem Creates this project's own Python environment inside the project folder. Run once.
setlocal
for %%I in ("%~dp0..\..") do set "ROOT=%%~fI"
set "PIP_CACHE_DIR=%ROOT%\python\.pip-cache"
set "PIP_DISABLE_PIP_VERSION_CHECK=1"
set "LOG=%ROOT%\automation\logs\setup.log"
cd /d "%ROOT%\python"
echo ==== Setup started %DATE% %TIME% > "%LOG%"
echo Creating the Python environment. This takes a few minutes the first time.
if not exist .venv\Scripts\python.exe (
  py -3 -m venv .venv >> "%LOG%" 2>&1 || python -m venv .venv >> "%LOG%" 2>&1
)
if not exist .venv\Scripts\python.exe (
  echo FAILED: Python 3.10 or newer was not found. >> "%LOG%"
  echo Python 3.10 or newer was not found. Install it from python.org, then run this file again.
  timeout /t 60 & exit /b 1
)
.venv\Scripts\python.exe --version >> "%LOG%" 2>&1
.venv\Scripts\python.exe -m pip install -r ..\requirements.txt >> "%LOG%" 2>&1
if errorlevel 1 (
  echo FAILED: package installation >> "%LOG%"
  echo Package installation failed. See automation\logs\setup.log
  timeout /t 60 & exit /b 1
)
.venv\Scripts\python.exe -m pip freeze >> "%LOG%" 2>&1
echo SETUP OK %DATE% %TIME% >> "%LOG%"
echo Setup finished. Run 2_run_pipeline.bat next.
timeout /t 8
