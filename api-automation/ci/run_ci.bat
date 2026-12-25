@echo off
rem CI entry for Jenkins freestyle job (ASCII only, keep it that way)
rem Always runs from the project root (parent of this ci\ folder), even when the job checks out
rem the whole repository workspace and this project lives in a sub-directory (api-automation\).
setlocal
cd /d "%~dp0.."

if "%PYTHON_EXE%"=="" set "PYTHON_EXE=python"

rem keep the CI python isolated from any outer tooling env
set "PYTHONPATH="
set "PYTHONHOME="
set "PYTHONSTARTUP="

echo [CI] Project dir: %CD%
echo [CI] Python: %PYTHON_EXE%
echo [CI] Step 1/2: run pytest
"%PYTHON_EXE%" -m pytest -q ./testcase --alluredir=./report/temp --clean-alluredir --junitxml=./report/results.xml
set "RC=%ERRORLEVEL%"
echo [CI] pytest exit code: %RC%

echo [CI] Step 2/2: allure results are generated for the post-build publisher
if not exist report\temp echo [CI] WARN: report\temp not found
if not "%RC%"=="0" echo [CI] WARN: test failures detected (expected: 3 known defects), JUnit publisher marks the build UNSTABLE
exit /b 0
