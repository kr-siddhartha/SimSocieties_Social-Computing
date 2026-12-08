@echo off
call "%~dp0run.cmd" prepare "%~dp0instrument\PVQ-RR_English.pdf"
set "mixed_exit=%errorlevel%"
echo Exit code %mixed_exit%
pause
exit /b %mixed_exit%
