@echo off
setlocal
call "%~dp0run.cmd" step3 --model smollm3
set "SMOLLM3_EXIT=%errorlevel%"
call "%~dp0run.cmd" step3 --model deepseek8
set "DEEPSEEK_EXIT=%errorlevel%"
echo.
if not "%SMOLLM3_EXIT%"=="0" echo SmolLM3 did not clear Step 3. See its result above.
if not "%DEEPSEEK_EXIT%"=="0" echo DeepSeek did not clear Step 3. See its result above.
pause
if not "%SMOLLM3_EXIT%"=="0" exit /b %SMOLLM3_EXIT%
exit /b %DEEPSEEK_EXIT%
