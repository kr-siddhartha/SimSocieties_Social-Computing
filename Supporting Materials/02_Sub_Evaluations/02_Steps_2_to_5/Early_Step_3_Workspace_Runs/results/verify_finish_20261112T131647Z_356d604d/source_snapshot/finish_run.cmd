@echo off
setlocal
set "PYTHONUTF8=1"
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 goto use_python
py -3 -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>nul
if errorlevel 1 goto use_python
py -3 finish_step3.py %*
exit /b %errorlevel%
:use_python
where python >nul 2>nul
if errorlevel 1 goto missing_python
python finish_step3.py %*
exit /b %errorlevel%
:missing_python
echo Python was not found. Install Python 3.10 or newer, then reopen this window.
exit /b 1
