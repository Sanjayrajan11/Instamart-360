@echo off
rem Runs steps 1 to 5 in one minimised window: setup, tests, full pipeline, weather run, hardware reading, hourly task.
if not "%I360_MIN%"=="1" (set "I360_MIN=1" & start "Instamart 360 first run" /min "%~f0" & exit /b)
setlocal
cd /d "%~dp0"
call 1_setup_environment.bat
call 4_run_tests.bat
call 2_run_pipeline.bat
call 2_run_pipeline.bat --weather-only
call 5_system_check.bat first run
call 3_schedule_weather.bat
exit
