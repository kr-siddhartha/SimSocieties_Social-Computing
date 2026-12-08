@echo off
call "%~dp0run.cmd" context
set "STEP3_EXIT=%errorlevel%"
echo.
echo Finished with exit code %STEP3_EXIT%. Results and explanations are in the results folder.
pause
exit /b %STEP3_EXIT%
