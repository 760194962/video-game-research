@echo off
rem Drag the game ISO onto this file.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0RedNinja_Patch.ps1" -Iso "%~1"
echo.
pause
