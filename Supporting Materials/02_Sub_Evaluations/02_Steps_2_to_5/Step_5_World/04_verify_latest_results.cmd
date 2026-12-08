@echo off
call "%~dp0run.cmd" verify
set "STEP5_EXIT=%errorlevel%"
echo.
echo Exit code: %STEP5_EXIT% (0 means success). Newest simulation/batch checked by replay.
pause
exit /b %STEP5_EXIT%
