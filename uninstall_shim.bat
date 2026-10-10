@echo off
title OpenHighlights - System Shim Uninstaller

echo ================================================================
echo   OpenHighlights Developer Environment - Cleanup
echo ================================================================
echo.

:: Check for Administrator privileges
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo [ERROR] Administrator privileges required!
    echo Please right-click uninstall_shim.bat and select "Run as administrator".
    echo.
    pause
    exit /b 1
)

echo [*] Removing registry entries...
reg delete "HKLM\SOFTWARE\NVIDIA Corporation" /f >nul 2>&1
reg delete "HKLM\SOFTWARE\WOW6432Node\NVIDIA Corporation" /f >nul 2>&1
echo     [+] Registry cleaned up.

echo [*] Removing C:\NvidiaShim folder...
if exist "C:\NvidiaShim" (
    rmdir /S /Q "C:\NvidiaShim" >nul 2>&1
    echo     [+] C:\NvidiaShim removed.
)

echo.
echo [DONE] Uninstallation complete! System returned to default state.
pause
