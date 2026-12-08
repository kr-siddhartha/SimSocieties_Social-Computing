@echo off
call "%~dp0run.cmd" demo --seed 20261113 --all-supplies
set "STEP5_EXIT=%errorlevel%"
echo.
echo Exit code: %STEP5_EXIT% (0 means success). This runs nine scripted societies.
pause
exit /b %STEP5_EXIT%
