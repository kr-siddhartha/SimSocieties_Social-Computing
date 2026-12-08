@echo off
call "%~dp0run.cmd" resume %*
set "mixed_exit=%errorlevel%"
echo Exit code %mixed_exit%
pause
exit /b %mixed_exit%
