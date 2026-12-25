@echo off
rem One-click runner for app-automation:
rem   1) run pytest via run.py (JUnit XML + Allure raw results, one folder per run)
rem   2) generate Allure HTML report with portable JRE17 + Allure 2.30
rem   3) serve report on http://127.0.0.1:8899 (override port with REPORT_PORT)
rem Note: test failures caused by known app defects BUG-APP-001 / BUG-APP-002 are expected;
rem       the report is still generated so the failures can be reviewed in Allure.
setlocal
set "ROOT=%~dp0"
set "JAVA_HOME=%ROOT%..\tools\jre17\jdk-17.0.21.1+2-jre"
set "PATH=%JAVA_HOME%\bin;%ROOT%..\tools\allure-2.30.0\bin;%PATH%"
if "%REPORT_PORT%"=="" set "REPORT_PORT=8899"
cd /d "%ROOT%"

if not exist "..\.venv\Scripts\python.exe" (
  echo [ERROR] venv python not found: ..\.venv\Scripts\python.exe
  echo Create it with: python -m venv .venv ^&^& .venv\Scripts\pip install -r requirements.txt
  exit /b 1
)

"..\.venv\Scripts\python.exe" run.py --no-serve %*
set "RC=%ERRORLEVEL%"
echo [RUN] run.py exit code: %RC% (1 = some tests failed, see Allure report)

if not exist "%ROOT%report\allure-report\index.html" (
  echo [ERROR] report not generated. Check Appium server / emulator / Allure installation.
  exit /b %RC%
)

start "" /min "..\.venv\Scripts\python.exe" -m http.server %REPORT_PORT% --bind 127.0.0.1 --directory "%ROOT%report\allure-report"
timeout /t 2 >nul
start "" "http://127.0.0.1:%REPORT_PORT%/index.html"
endlocal
