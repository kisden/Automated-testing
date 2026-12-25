@echo off
rem Jenkins build wrapper for the "app-automation-regression" job (ASCII only).
rem   1) make sure the Android emulator is online (start headless AVD if needed)
rem   2) make sure Appium server is ready on 127.0.0.1:4723 (start it if needed)
rem   3) run ci\run_ci.bat to produce JUnit XML + Allure raw results
rem The emulator / Appium processes started here are left running for the next build:
rem BUILD_ID=dontKillMe stops the Jenkins process-tree killer from cleaning them up.
rem Overridable via environment: ANDROID_HOME, APPIUM_HOME, APPIUM_NODE_DIR, AVD_NAME, PYTHON_EXE.
setlocal
cd /d "%~dp0.."
set "PROJECT_DIR=%CD%"

if "%ANDROID_HOME%"=="" set "ANDROID_HOME=C:\Android\sdk"
set "ANDROID_SDK_ROOT=%ANDROID_HOME%"
if "%APPIUM_HOME%"=="" set "APPIUM_HOME=%USERPROFILE%\.appium"
if "%APPIUM_NODE_DIR%"=="" set "APPIUM_NODE_DIR=C:\Users\mpcos\.workbuddy\binaries\node\versions\22.23.4-6"
if "%AVD_NAME%"=="" set "AVD_NAME=mydemo_api33"
if "%PYTHON_EXE%"=="" set "PYTHON_EXE=C:\jrun\.venv\Scripts\python.exe"

set "ADB=%ANDROID_HOME%\platform-tools\adb.exe"
set "EMULATOR=%ANDROID_HOME%\emulator\emulator.exe"
set "PATH=%ANDROID_HOME%\platform-tools;%ANDROID_HOME%\emulator;%APPIUM_NODE_DIR%;%PATH%"
set "BUILD_ID=dontKillMe"
set "APPIUM_LOG=%TEMP%\mydemo_appium_ci.log"

echo [APP-CI] Project dir: %PROJECT_DIR%
echo [APP-CI] ANDROID_HOME=%ANDROID_HOME%
echo [APP-CI] APPIUM_NODE_DIR=%APPIUM_NODE_DIR%
echo [APP-CI] PYTHON_EXE=%PYTHON_EXE%

rem ---------- 1) Android emulator ----------
"%ADB%" devices | findstr /c:"emulator-5554" >nul
if errorlevel 1 (
  echo [APP-CI] Emulator is not running, starting AVD %AVD_NAME% in headless mode ...
  start "" /b "%EMULATOR%" -avd %AVD_NAME% -no-window -no-audio -no-boot-anim -no-snapshot -gpu swiftshader_indirect -netdelay none -netspeed full
)
set /a BOOT_TRIES=0
:wait_boot
set "BOOTED="
for /f "delims=" %%b in ('%ADB% -s emulator-5554 shell getprop sys.boot_completed 2^>nul') do set "BOOTED=%%b"
if "%BOOTED%"=="1" goto booted
set /a BOOT_TRIES+=1
if %BOOT_TRIES% GEQ 90 (
  echo [APP-CI] ERROR: emulator did not finish booting in time ^(adb devices / emulator log check^)
  exit /b 1
)
ping -n 3 127.0.0.1 >nul
goto wait_boot
:booted
echo [APP-CI] Emulator is online ^(sys.boot_completed=1, wait loops=%BOOT_TRIES%^)
"%ADB%" -s emulator-5554 shell settings put global window_animation_scale 0 >nul 2>nul
"%ADB%" -s emulator-5554 shell settings put global transition_animation_scale 0 >nul 2>nul
"%ADB%" -s emulator-5554 shell settings put global animator_duration_scale 0 >nul 2>nul

rem ---------- 2) Appium server ----------
curl.exe -s -m 3 http://127.0.0.1:4723/status 2>nul | findstr /i /c:"ready" >nul
if errorlevel 1 (
  echo [APP-CI] Appium is not running, starting it on 127.0.0.1:4723 ...
  start "" /b cmd /c "%APPIUM_NODE_DIR%\appium.cmd --address 127.0.0.1 --port 4723 --log-level warn >> %APPIUM_LOG% 2>&1"
)
set /a APPIUM_TRIES=0
:wait_appium
curl.exe -s -m 3 http://127.0.0.1:4723/status 2>nul | findstr /i /c:"ready" >nul
if not errorlevel 1 goto appium_ready
set /a APPIUM_TRIES+=1
if %APPIUM_TRIES% GEQ 45 (
  echo [APP-CI] ERROR: Appium did not become ready on 127.0.0.1:4723, see %APPIUM_LOG%
  exit /b 1
)
ping -n 2 127.0.0.1 >nul
goto wait_appium
:appium_ready
echo [APP-CI] Appium is ready on http://127.0.0.1:4723

rem ---------- 3) run UI regression ----------
echo [APP-CI] Running ci\run_ci.bat ...
call "%PROJECT_DIR%\ci\run_ci.bat"
set "RC=%ERRORLEVEL%"
echo [APP-CI] run_ci.bat exit code: %RC% ^(0 expected, failures are reported through JUnit^)
exit /b 0
