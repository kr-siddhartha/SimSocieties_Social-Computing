@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
py -3 -B -c "import sys; raise SystemExit(sys.version_info < (3, 10))" >nul 2>nul
if errorlevel 1 goto use_python
py -3 -B "%~dp0run_study.py" %*
exit /b %errorlevel%
:use_python
python -B -c "import sys; raise SystemExit(sys.version_info < (3, 10))" >nul 2>nul
if errorlevel 1 (
    echo Python 3.10 or newer is required.
    exit /b 1
)
python -B "%~dp0run_study.py" %*
exit /b %errorlevel%
