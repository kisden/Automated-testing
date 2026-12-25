@echo off
rem Start Appium server on 127.0.0.1:4723 for UiAutomator2 driver.
rem IMPORTANT: ANDROID_HOME must be set in this window, otherwise UiAutomator2 driver fails to start.
setlocal
if "%ANDROID_HOME%"=="" (
  if "%ANDROID_SDK_ROOT%"=="" (set "ANDROID_HOME=C:\Android\sdk") else (set "ANDROID_HOME=%ANDROID_SDK_ROOT%")
)
set "ANDROID_SDK_ROOT=%ANDROID_HOME%"
if "%APPIUM_HOME%"=="" set "APPIUM_HOME=%USERPROFILE%\.appium"

where appium >nul 2>nul
if errorlevel 1 (
  echo [ERROR] appium not found in PATH.
  echo Install: npm i -g appium ^&^& appium driver install uiautomator2
  exit /b 1
)
echo [APPIUM] ANDROID_HOME=%ANDROID_HOME%
echo [APPIUM] Starting Appium on http://127.0.0.1:4723 ...
call appium --address 127.0.0.1 --port 4723 --log-level info
endlocal
