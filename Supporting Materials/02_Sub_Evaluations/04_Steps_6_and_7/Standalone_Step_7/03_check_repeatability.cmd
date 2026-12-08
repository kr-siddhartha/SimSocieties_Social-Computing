@echo off
call "%~dp0run.cmd" repeat %*
set "step7_exit=%errorlevel%"
echo Exit code %step7_exit%
pause
exit /b %step7_exit%
