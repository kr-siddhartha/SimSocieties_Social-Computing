@echo off
setlocal
call "%~dp0run.cmd" confirmation
set "PILOT_EXIT=%errorlevel%"
echo.
if not "%PILOT_EXIT%"=="0" echo See the message above and the saved results.
pause
exit /b %PILOT_EXIT%
