@echo off
chcp 65001 >nul
color 0A
echo ========================================================
echo       GESTION DES CLUBS ETUDIANTS
echo ========================================================
echo.

echo [1] Preparation de la base de donnees...
.\.venv\Scripts\python.exe manage.py makemigrations core --no-input 2>nul
.\.venv\Scripts\python.exe manage.py migrate --no-input
echo.

echo ========================================================
echo   LANCEMENT DU MENU...
echo ========================================================
echo.
.\.venv\Scripts\python.exe -X utf8 manage.py lancer_app

pause
