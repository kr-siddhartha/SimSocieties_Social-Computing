@echo off
setlocal
echo Step 3 retry: OLMo first, then Apertus. Use the summary after Apertus.
call "%~dp0run.cmd" step3 --model olmo3
set "OLMO_EXIT=%errorlevel%"
echo.
echo Now checking Apertus. The preceding all-four summary was interim.
call "%~dp0run.cmd" step3 --model apertus8
set "APERTUS_EXIT=%errorlevel%"
echo.
if not "%OLMO_EXIT%"=="0" echo OLMo did not clear Step 3. See its result above.
if not "%APERTUS_EXIT%"=="0" echo Apertus did not clear Step 3. See its result above.
pause
if not "%OLMO_EXIT%"=="0" exit /b %OLMO_EXIT%
exit /b %APERTUS_EXIT%
