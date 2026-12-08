@echo off
setlocal
echo Verify recovered GPU access, then resume a saved v3 run.
call "%~dp0run.cmd" recover
set "STEP4_EXIT=%errorlevel%"
echo.
if not "%STEP4_EXIT%"=="0" echo Stopped. Read the message above. Saved decisions are preserved.
pause
exit /b %STEP4_EXIT%
