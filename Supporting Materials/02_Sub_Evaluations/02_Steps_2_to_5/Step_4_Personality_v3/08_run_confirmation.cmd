@echo off
setlocal
echo Run the fresh frozen confirmation for selected target models.
call "%~dp0run.cmd" confirmation
set "STEP4_EXIT=%errorlevel%"
echo.
if not "%STEP4_EXIT%"=="0" echo Stopped. Read the message above. Saved decisions are preserved.
pause
exit /b %STEP4_EXIT%
