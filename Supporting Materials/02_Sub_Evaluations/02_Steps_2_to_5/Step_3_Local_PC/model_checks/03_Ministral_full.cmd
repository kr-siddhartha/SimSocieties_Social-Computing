@echo off
call "%~dp0..\finish_run.cmd" one --model ministral3_8b --download
set "STEP3_EXIT=%errorlevel%"
echo.
echo Finished with exit code %STEP3_EXIT%.
pause
exit /b %STEP3_EXIT%
