@echo off
rem Double-click = fix free-kick camera. Args: off (restore) / status (show only)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0FK_Camera_Fix.ps1" %*
echo.
pause
