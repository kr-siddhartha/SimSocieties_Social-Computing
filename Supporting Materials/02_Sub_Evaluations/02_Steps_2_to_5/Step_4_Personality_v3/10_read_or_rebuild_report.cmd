@echo off
setlocal
echo Choose a saved v3 run and rebuild/open its report. No model calls.
call "%~dp0run.cmd" report
set "STEP4_EXIT=%errorlevel%"
echo.
if not "%STEP4_EXIT%"=="0" echo Stopped. Read the message above. Saved decisions are preserved.
pause
exit /b %STEP4_EXIT%
