@echo off
call "%~dp0run.cmd" pilot %*
set "step7_exit=%errorlevel%"
echo Exit code %step7_exit%
pause
exit /b %step7_exit%
