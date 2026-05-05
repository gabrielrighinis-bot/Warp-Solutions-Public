@echo off
REM ===============================================
REM Litos Immobilier - Interface Utilisateur
REM ===============================================

echo.
echo [INFO] Démarrage de l'interface Litos Immobilier...
echo [INFO] Assurez-vous que le serveur est lancé
echo.

cd /d "%~dp0\..\.."
python src\frontend\interface.py

if errorlevel 1 (
    echo.
    echo [ERREUR] L'interface n'a pas pu démarrer
    echo Vérifiez que :
    echo   - Python est installé
    echo   - Le serveur est lancé sur http://localhost:5000
    echo   - CustomTkinter est installé (pip install -r requirements.txt)
    pause
)
