@echo off
rem Points powerbi\Instamart_360.pbip at this folder. Close Power BI first. Run it again if you move the repository.
setlocal
for %%I in ("%~dp0..\..") do set "ROOT=%%~fI"
if exist "%ROOT%\python\.venv\Scripts\python.exe" ("%ROOT%\python\.venv\Scripts\python.exe" "%ROOT%\powerbi\set_project_root.py") else (py -3 "%ROOT%\powerbi\set_project_root.py")
timeout /t 10
