@echo off
call "%~dp0finish_run.cmd" retry-qwen-phi
set "STEP3_EXIT=%errorlevel%"
echo.
echo Qwen and Phi checks finished with exit code %STEP3_EXIT%.
echo Read the final status above. Each run has a new saved results folder.
echo Next: double-click 11_show_final_step3_status.cmd.
pause
exit /b %STEP3_EXIT%
