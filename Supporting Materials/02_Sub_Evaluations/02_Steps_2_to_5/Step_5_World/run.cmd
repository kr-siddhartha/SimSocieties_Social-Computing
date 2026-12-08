@echo off
setlocal
pushd "%~dp0"
where py >nul 2>nul
if errorlevel 1 goto use_python
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)" >nul 2>nul
if errorlevel 1 goto use_python
py -3 -B "%~dp0step5.py" %*
set "STEP5_EXIT=%errorlevel%"
goto finish
:use_python
where python >nul 2>nul
if errorlevel 1 goto missing
python -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)" >nul 2>nul
if errorlevel 1 goto missing
python -B "%~dp0step5.py" %*
set "STEP5_EXIT=%errorlevel%"
goto finish
:missing
echo Python 3.10 or newer was not found. Use the Python installation from Step 3.
echo No packages, Ollama service, model download or GPU are required for Step 5.
set "STEP5_EXIT=1"
:finish
popd
exit /b %STEP5_EXIT%
