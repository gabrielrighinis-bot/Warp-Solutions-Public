@echo off
REM ===============================================
REM Litos Immobilier - Démarrage du Serveur Backend
REM ===============================================

echo.
echo [INFO] Démarrage du serveur Litos Immobilier...
echo [INFO] Assurez-vous qu'Ollama est en cours d'exécution
echo.

cd /d "%~dp0\..\.."
python src\backend\serveur.py

if errorlevel 1 (
    echo.
    echo [ERREUR] Le serveur n'a pas pu démarrer
    echo Vérifiez que :
    echo   - Python est installé
    echo   - Ollama est lancé (ollama serve)
    echo   - wkhtmltopdf est installé
    pause
)
