@echo off
call "%~dp0finish_run.cmd" prepare-history
set "STEP3_EXIT=%errorlevel%"
echo.
echo Finished with exit code %STEP3_EXIT%. Read the saved result and final status.
pause
exit /b %STEP3_EXIT%
