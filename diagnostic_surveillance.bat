@echo off
setlocal
cd /d "%~dp0"
title Diagnostic - Overlay Star Citizen
if not exist ".venv\Scripts\python.exe" (
  echo Python virtuel introuvable. Lancez d'abord installer.bat.
  pause
  exit /b 1
)
echo Ce diagnostic garde une fenetre ouverte.
echo Laissez-la ouverte, puis lancez Star Citizen.
echo Pour arreter le surveillant : Ctrl+C.
echo.
".venv\Scripts\python.exe" "star_citizen_auto_overlay.pyw"
echo.
echo Le surveillant s'est arrete. Consultez auto_overlay.log et overlay_error.log.
pause
