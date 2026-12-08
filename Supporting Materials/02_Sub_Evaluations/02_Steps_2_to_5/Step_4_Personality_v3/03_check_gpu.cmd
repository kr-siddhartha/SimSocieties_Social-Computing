@echo off
setlocal
echo Check NVIDIA and make one labelled technical Ollama probe.
call "%~dp0run.cmd" gpu
set "STEP4_EXIT=%errorlevel%"
echo.
if not "%STEP4_EXIT%"=="0" echo Stopped. Read the message above. Saved decisions are preserved.
pause
exit /b %STEP4_EXIT%
