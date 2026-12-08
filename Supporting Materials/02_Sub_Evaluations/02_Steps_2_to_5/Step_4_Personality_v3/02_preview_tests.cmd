@echo off
setlocal
echo Show call counts and development examples. No model calls.
call "%~dp0run.cmd" preview
set "STEP4_EXIT=%errorlevel%"
echo.
if not "%STEP4_EXIT%"=="0" echo Stopped. Read the message above. Saved decisions are preserved.
pause
exit /b %STEP4_EXIT%
