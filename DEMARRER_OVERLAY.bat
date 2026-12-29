@echo off
setlocal
cd /d "%~dp0"
title Star Citizen - Overlay de localisation

if not exist ".venv\Scripts\python.exe" (
  echo Installation Python manquante.
  echo Lancez d'abord installer.bat.
  pause
  exit /b 1
)

if not exist "star_citizen_auto_overlay.pyw" (
  echo Fichier star_citizen_auto_overlay.pyw introuvable.
  pause
  exit /b 1
)

echo ================================================
echo   STAR CITIZEN - OVERLAY DE LOCALISATION
echo ================================================
echo.
echo Le surveillant est actif.
echo Lancez Star Citizen normalement.
echo L'overlay demarrera lorsque le jeu sera detecte.
echo.
echo Laissez cette fenetre ouverte pendant le jeu.
echo Pour arreter le surveillant, fermez cette fenetre
echo ou appuyez sur CTRL+C.
echo.

".venv\Scripts\python.exe" "star_citizen_auto_overlay.pyw"
echo.
echo Le surveillant est arrete.
pause
