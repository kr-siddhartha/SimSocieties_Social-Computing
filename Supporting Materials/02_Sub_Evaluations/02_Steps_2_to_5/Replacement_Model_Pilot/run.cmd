@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
where py >nul 2>nul
if errorlevel 1 goto use_python
py -3 -B -c "import sys; raise SystemExit(sys.version_info < (3, 10))" >nul 2>nul
if errorlevel 1 goto use_python
py -3 -B "%~dp0candidate_pilot.py" %*
exit /b %errorlevel%
:use_python
python -B -c "import sys; raise SystemExit(sys.version_info < (3, 10))" >nul 2>nul
if errorlevel 1 goto missing_python
python -B "%~dp0candidate_pilot.py" %*
exit /b %errorlevel%
:missing_python
echo Python 3.10 or newer is required. Use the same Python installation as Step 4 v3.
exit /b 1
