@echo off
call "%~dp0run.cmd" test
set "mixed_exit=%errorlevel%"
echo Exit code %mixed_exit%
pause
exit /b %mixed_exit%
