@echo off
call "%~dp0run.cmd" check
set "STEP5_EXIT=%errorlevel%"
echo.
echo Exit code: %STEP5_EXIT% (0 means success).
pause
exit /b %STEP5_EXIT%
