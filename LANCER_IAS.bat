@echo off
REM IAS Launcher Shortcut - Start server + interface
REM Raccourci pour démarrer IAS facilement depuis le bureau

cd /d "%~dp0"

echo.
echo ========================================
echo IAS - I Am Speed
echo ========================================
echo.
echo Demarrage du serveur et interface...
echo.

python launcher.py

pause
