@echo off
setlocal
echo Compare v2 and clarified instructions for Ministral, Granite and Gemma.
call "%~dp0run.cmd" reference
set "STEP4_EXIT=%errorlevel%"
echo.
if not "%STEP4_EXIT%"=="0" echo Stopped. Read the message above. Saved decisions are preserved.
pause
exit /b %STEP4_EXIT%
