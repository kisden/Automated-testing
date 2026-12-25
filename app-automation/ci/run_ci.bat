@echo off
rem CI entry (ASCII only): run app UI regression and export JUnit XML + Allure raw results.
rem Always works from the project root (the parent of this ci\ folder), whatever the caller cwd /
rem Jenkins WORKSPACE is, so it can be called from a sub-directory of a multi-project repository.
rem Artifacts produced:
rem   report\runs\ci\junit.xml            (JUnit publisher -> marks build UNSTABLE on failures)
rem   report\runs\ci\allure-results\     (Allure publisher -> visual report)
rem NOTE: failing tests are expected on My Demo App RN 1.3.0 (BUG-APP-001 / BUG-APP-002),
rem       so this script always exits 0 and lets the JUnit publisher mark the build UNSTABLE.
setlocal
cd /d "%~dp0.."

if "%PYTHON_EXE%"=="" set "PYTHON_EXE=python"

rem keep the CI python isolated from any outer tooling env
set "PYTHONPATH="
set "PYTHONHOME="
set "PYTHONSTARTUP="

set "RUN_DIR=report\runs\ci"
if exist "%RUN_DIR%\allure-results" rmdir /s /q "%RUN_DIR%\allure-results"
if exist "%RUN_DIR%\junit.xml" del /q "%RUN_DIR%\junit.xml"
if not exist "%RUN_DIR%" mkdir "%RUN_DIR%"

echo [CI] Project dir: %CD%
echo [CI] Python: %PYTHON_EXE%
echo [CI] Step 1/2: run pytest
"%PYTHON_EXE%" -m pytest -q ./testcase --alluredir=%RUN_DIR%\allure-results --junitxml=%RUN_DIR%\junit.xml
set "RC=%ERRORLEVEL%"
echo [CI] pytest exit code: %RC% ^(1 = test failures, expected: 3 failed cases map to BUG-APP-001 / BUG-APP-002^)

echo [CI] Step 2/2: check artifacts
if not exist "%RUN_DIR%\junit.xml" echo [CI] WARN: %RUN_DIR%\junit.xml not found
if not exist "%RUN_DIR%\allure-results\environment.properties" echo [CI] WARN: allure results not found
exit /b 0
