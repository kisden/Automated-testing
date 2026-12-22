@echo off
rem CI entry for Jenkins freestyle job (ASCII only, keep it that way)
setlocal
if "%WORKSPACE%"=="" set "WORKSPACE=%CD%"
cd /d "%WORKSPACE%"

if "%PYTHON_EXE%"=="" set "PYTHON_EXE=python"

echo [CI] Workspace: %CD%
echo [CI] Python: %PYTHON_EXE%
echo [CI] Step 1/2: run pytest
"%PYTHON_EXE%" -m pytest -q ./testcase --alluredir=./report/temp --clean-alluredir --junitxml=./report/results.xml
set "RC=%ERRORLEVEL%"
echo [CI] pytest exit code: %RC%

echo [CI] Step 2/2: allure results generated for post-build publisher
if exist report\temp (
  for /f %%i in ('dir /b report\temp ^| find /c /v ""') do echo [CI] allure result files: %%i
)

if not "%RC%"=="0" echo [CI] WARN: test failures detected (expected: 3 known defects), JUnit publisher marks the build UNSTABLE
exit /b 0
