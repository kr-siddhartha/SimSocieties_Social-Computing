@echo off
setlocal
set "PYTHONUTF8=1"
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 goto use_python
py -3 gpu_recovery.py recover
set "RECOVERY_EXIT=%errorlevel%"
goto finish
:use_python
python gpu_recovery.py recover
set "RECOVERY_EXIT=%errorlevel%"
:finish
pause
exit /b %RECOVERY_EXIT%
