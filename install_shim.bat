@echo off
setlocal enabledelayedexpansion
title OpenHighlights - System Shim Installer

echo ================================================================
echo   OpenHighlights Developer Environment - Setup
echo ================================================================
echo.

:: Check for Administrator privileges
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo [ERROR] Administrator privileges required!
    echo Please right-click install_shim.bat and select "Run as administrator".
    echo.
    pause
    exit /b 1
)

set SCRIPT_DIR=%~dp0
set TARGET_DIR=C:\NvidiaShim

echo [*] Creating shim directory: %TARGET_DIR%...
if not exist "%TARGET_DIR%" mkdir "%TARGET_DIR%"

echo [*] Installing genuine signed MessageBus.dll...
if exist "%SCRIPT_DIR%bin\MessageBus.dll" (
    copy /Y "%SCRIPT_DIR%bin\MessageBus.dll" "%TARGET_DIR%\MessageBus.dll" >nul
    echo     [+] MessageBus.dll copied to %TARGET_DIR%
) else (
    echo     [-] Error: bin\MessageBus.dll not found!
    pause
    exit /b 1
)

echo [*] Registering NVIDIA NvContainer in Windows Registry...
reg add "HKLM\SOFTWARE\NVIDIA Corporation\NvContainer\MessageBus" /v "InstallPath" /t REG_SZ /d "%TARGET_DIR%" /f >nul
reg add "HKLM\SOFTWARE\NVIDIA Corporation\NvContainer\MessageBus" /v "LogPath" /t REG_SZ /d "%TARGET_DIR%" /f >nul
reg add "HKLM\SOFTWARE\NVIDIA Corporation\NvContainer\MessageBus" /v "LogLevel" /t REG_DWORD /d 5 /f >nul
reg add "HKLM\SOFTWARE\NVIDIA Corporation\NvContainer\ModuleMap" /v "MessageBus.dll" /t REG_SZ /d "%TARGET_DIR%\MessageBus.dll" /f >nul

echo     [+] Windows Registry configured successfully!
echo.
echo ================================================================
echo   SETUP COMPLETE!
echo ================================================================
echo Games loading GfeSDK.dll can now connect to OpenHighlights.
echo.
pause
