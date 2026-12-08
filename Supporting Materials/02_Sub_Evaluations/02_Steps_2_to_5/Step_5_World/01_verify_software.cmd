@echo off
call "%~dp0run.cmd" test
set "STEP5_EXIT=%errorlevel%"
echo.
echo Exit code: %STEP5_EXIT% (0 means success). Read the software_tests.txt path above.
pause
exit /b %STEP5_EXIT%
