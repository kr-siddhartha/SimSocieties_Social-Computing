@echo off
setlocal
call "%~dp0run.cmd" report %*
set "STUDY_EXIT=%errorlevel%"
echo Exit code %STUDY_EXIT%
pause
exit /b %STUDY_EXIT%
