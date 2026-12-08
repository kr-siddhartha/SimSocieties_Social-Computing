@echo off
setlocal
set "PYTHONUTF8=1"
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 goto check_python
py -3 -c "import sys; raise SystemExit(sys.version_info < (3, 10))" >nul 2>nul
if errorlevel 1 goto check_python
set "STEP6_PY=py -3"
goto run
:check_python
where python >nul 2>nul
if errorlevel 1 goto missing_python
python -c "import sys; raise SystemExit(sys.version_info < (3, 10))" >nul 2>nul
if errorlevel 1 goto missing_python
set "STEP6_PY=python"
goto run
:missing_python
echo Python 3.10 or newer is required. Install it and enable Add Python to PATH.
exit /b 1
:run
if /i "%~1"=="tests" goto tests
%STEP6_PY% -B step6.py %*
exit /b %errorlevel%
:tests
%STEP6_PY% -B -m unittest discover -s tests -v
exit /b %errorlevel%
