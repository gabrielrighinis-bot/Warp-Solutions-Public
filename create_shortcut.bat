@echo off
REM Script pour créer un raccourci sur le bureau
REM Execute avec: create_shortcut.bat

setlocal enabledelayedexpansion

set PROJECT_ROOT=%~dp0
set DESKTOP=%USERPROFILE%\Desktop
set SHORTCUT_PATH=%DESKTOP%\WARP.lnk
set LAUNCHER_PATH=%PROJECT_ROOT%LANCER_WARP.bat
set ICON_PATH=%PROJECT_ROOT%assets\WARP_launcher_icon.png

echo.
echo ========================================
echo Création du raccourci WARP
echo ========================================
echo.

REM Create VBS script to create shortcut with icon
set VBS_FILE=%TEMP%\create_shortcut.vbs

(
echo Set oWS = WScript.CreateObject("WScript.Shell"^)
echo sLinkFile = "%SHORTCUT_PATH%"
echo Set oLink = oWS.CreateShortcut(sLinkFile^)
echo oLink.TargetPath = "%LAUNCHER_PATH%"
echo oLink.WorkingDirectory = "%PROJECT_ROOT%"
echo oLink.Description = "WARP - I Am Speed Launcher"
echo oLink.IconLocation = "%ICON_PATH%"
echo oLink.WindowStyle = 1
echo oLink.Save
) > "%VBS_FILE%"

echo [*] Exécution script création raccourci...
cscript.exe "%VBS_FILE%"

if exist "%SHORTCUT_PATH%" (
    echo.
    echo [SUCCESS] Raccourci créé sur le bureau!
    echo Chemin: %SHORTCUT_PATH%
    echo.
    echo Vous pouvez maintenant double-cliquer sur "WARP" sur le bureau
    echo pour démarrer serveur + interface.
    echo.
) else (
    echo.
    echo [ERROR] Erreur création raccourci
    echo.
)

REM Clean up
del "%VBS_FILE%" 2>nul

pause

