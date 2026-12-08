@echo off
call "%~dp0run.cmd" ready
set "STEP5_EXIT=%errorlevel%"
echo.
echo Exit code: %STEP5_EXIT% (0 means success). Review the reports and saved test evidence.
pause
exit /b %STEP5_EXIT%
