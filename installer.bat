@echo off
setlocal
cd /d "%~dp0"
title Installation - Star Citizen Location Overlay

echo ================================================
echo   STAR CITIZEN LOCATION OVERLAY - INSTALLATION
echo ================================================
echo.

where py >nul 2>nul
if errorlevel 1 (
  echo [ERREUR] Le lanceur Python "py" est introuvable.
  echo Installez Python 3.12 ou plus recent en 64 bits depuis :
  echo https://www.python.org/downloads/
  echo Cochez "Add Python to PATH" et "Python Launcher".
  pause
  exit /b 1
)

echo Versions Python detectees :
py -0p
echo.

if not exist ".venv\Scripts\python.exe" (
  echo Creation de l'environnement avec la version Python par defaut...
  py -m venv .venv
  if errorlevel 1 (
    echo [ERREUR] Impossible de creer l'environnement Python.
    echo Verifiez que Python 3.12 ou plus recent est installe.
    pause
    exit /b 1
  )
)

if not exist ".venv\Scripts\python.exe" (
  echo [ERREUR] Python virtuel introuvable apres creation.
  pause
  exit /b 1
)

echo.
echo Version utilisee :
".venv\Scripts\python.exe" --version
echo.
echo Mise a jour de pip...
".venv\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 goto error

echo.
echo Installation des dependances...
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto error

echo.
echo Preparation des fichiers de telemetrie RSI...
".venv\Scripts\python.exe" preparer_protos.py
if errorlevel 1 goto error

echo.
echo Installation terminee.
echo Etape suivante : lancez configurer_passphrase.bat.
echo Consultez LISEZ-MOI.txt pour la suite.
echo.
pause
exit /b 0

:error
echo.
echo [ERREUR] L'installation a echoue.
echo Verifiez votre connexion Internet et la version de Python,
echo puis relancez installer.bat.
pause
exit /b 1
