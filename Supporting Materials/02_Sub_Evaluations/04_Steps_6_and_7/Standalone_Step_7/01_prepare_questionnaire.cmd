@echo off
call "%~dp0run.cmd" prepare "%~dp0instrument\PVQ-RR_English.pdf"
set "step7_exit=%errorlevel%"
echo Exit code %step7_exit%
pause
exit /b %step7_exit%
