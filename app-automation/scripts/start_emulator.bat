@echo off
rem Start Android emulator for UI automation (headless).
rem Usage: scripts\start_emulator.bat [avd_name]
setlocal
if "%1"=="" (set "AVD_NAME=mydemo_api33") else (set "AVD_NAME=%1")
if "%ANDROID_HOME%"=="" (
  if "%ANDROID_SDK_ROOT%"=="" (set "ANDROID_HOME=C:\Android\sdk") else (set "ANDROID_HOME=%ANDROID_SDK_ROOT%")
)
set "EMULATOR=%ANDROID_HOME%\emulator\emulator.exe"
if not exist "%EMULATOR%" (
  echo [ERROR] emulator.exe not found: %EMULATOR%
  echo Please set ANDROID_HOME to your Android SDK path.
  exit /b 1
)
echo [EMULATOR] Starting AVD %AVD_NAME% (headless) ...
echo [EMULATOR] Wait until "adb devices" shows device and boot completes (about 30s).
"%EMULATOR%" -avd %AVD_NAME% -no-window -no-audio -no-boot-anim -no-snapshot -gpu swiftshader_indirect
endlocal
