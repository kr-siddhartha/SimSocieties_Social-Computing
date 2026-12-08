@echo off
setlocal
echo After reviewing development, record prompt choices, exclusions and reasons.
call "%~dp0run.cmd" freeze
set "STEP4_EXIT=%errorlevel%"
echo.
if not "%STEP4_EXIT%"=="0" echo Stopped. Read the message above. Saved decisions are preserved.
pause
exit /b %STEP4_EXIT%
