@echo off
call "%~dp0run.cmd" verify
set "STEP6_RESULT=%errorlevel%"
echo(
echo Exit code %STEP6_RESULT%
pause
exit /b %STEP6_RESULT%
