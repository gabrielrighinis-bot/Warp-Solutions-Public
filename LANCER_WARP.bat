@echo off
REM WARP Launcher Shortcut - Start server + interface
REM Raccourci pour démarrer WARP facilement depuis le bureau

cd /d "%~dp0"

echo.
echo ========================================
echo WARP - I Am Speed
echo ========================================
echo.
echo Demarrage du serveur et interface...
echo.

python launcher.py

pause
