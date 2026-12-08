@echo off
setlocal
echo Compare original, v2 and clarified instructions for Llama, Qwen and Phi.
call "%~dp0run.cmd" bridge
set "STEP4_EXIT=%errorlevel%"
echo.
if not "%STEP4_EXIT%"=="0" echo Stopped. Read the message above. Saved decisions are preserved.
pause
exit /b %STEP4_EXIT%
