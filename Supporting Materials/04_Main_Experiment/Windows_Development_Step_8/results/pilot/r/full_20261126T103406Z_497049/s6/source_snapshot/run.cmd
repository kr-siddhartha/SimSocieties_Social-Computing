@echo off
setlocal
set "PYTHONUTF8=1"
cd /d "%~dp0"
py -3 -c "import sys; raise SystemExit(sys.version_info < (3, 10))" >nul 2>nul
if errorlevel 1 goto use_python
set "MIXED_PY=py -3"
goto dispatch
:use_python
python -c "import sys; raise SystemExit(sys.version_info < (3, 10))" >nul 2>nul
if errorlevel 1 (
    echo Python 3.10 or newer is required.
    exit /b 1
)
set "MIXED_PY=python"
:dispatch
if /i "%~1"=="test" goto test
if /i "%~1"=="install" goto install
if /i "%~1"=="prepare" goto prepare
%MIXED_PY% -B mixed.py %*
exit /b %errorlevel%
:test
%MIXED_PY% -B -m unittest discover -s tests -v
exit /b %errorlevel%
:install
%MIXED_PY% -m pip install -r requirements.txt
exit /b %errorlevel%
:prepare
if "%~2"=="" goto missing
%MIXED_PY% -B instrument.py "%~2"
exit /b %errorlevel%
:missing
echo Supply the source Word, PDF or text path after prepare.
exit /b 1
