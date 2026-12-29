@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Lancez d'abord installer.bat.
  pause
  exit /b 1
)
echo.
echo Le programme va demander la passphrase de telemetrie Star Citizen.
echo Elle sera chiffree pour le compte Windows actuel.
echo Elle ne doit pas etre communiquee ni distribuee.
echo.
".venv\Scripts\python.exe" overlay.py
echo.
echo Configuration terminee ou programme arrete.
pause
