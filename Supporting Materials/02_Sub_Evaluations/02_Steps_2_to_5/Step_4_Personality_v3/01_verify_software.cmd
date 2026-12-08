@echo off
setlocal
echo Offline software tests. No Ollama or GPU required.
call "%~dp0run.cmd" verify
set "STEP4_EXIT=%errorlevel%"
echo.
if not "%STEP4_EXIT%"=="0" echo Stopped. Read the message above. Saved decisions are preserved.
pause
exit /b %STEP4_EXIT%
