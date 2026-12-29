"""Lance automatiquement overlay.py quand StarCitizen.exe démarre."""
from pathlib import Path
import subprocess
import time

PROJECT_DIR = Path(__file__).resolve().parent
OVERLAY = PROJECT_DIR / "overlay.py"
PYTHONW = PROJECT_DIR / ".venv" / "Scripts" / "pythonw.exe"
LOG_FILE = PROJECT_DIR / "auto_overlay.log"
POLL_SECONDS = 2
STOP_GRACE_SECONDS = 12


def log(message: str) -> None:
    try:
        with LOG_FILE.open("a", encoding="utf-8") as log_file:
            log_file.write(time.strftime("[%Y-%m-%d %H:%M:%S] ") + message + "\n")
    except OSError:
        pass


def game_is_running() -> bool:
    try:
        result = subprocess.run(
            ["tasklist", "/FI", "IMAGENAME eq StarCitizen.exe", "/NH"],
            capture_output=True,
            text=True,
            errors="replace",
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            timeout=5,
        )
        return "starcitizen.exe" in result.stdout.casefold()
    except Exception as error:
        log(f"Erreur de détection du jeu : {error}")
        return False


def stop_overlay(process: subprocess.Popen) -> None:
    if process.poll() is None:
        log("Fermeture de l'overlay (Star Citizen arrêté).")
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()


def main() -> None:
    if not OVERLAY.is_file() or not PYTHONW.is_file():
        log("Fichier overlay.py ou environnement .venv introuvable. Vérifier le dossier du projet.")
        return

    log("Surveillant démarré.")
    overlay_process = None
    last_game_seen = 0.0

    while True:
        running = game_is_running()
        now = time.monotonic()

        if running:
            last_game_seen = now
            if overlay_process is None or overlay_process.poll() is not None:
                log("StarCitizen.exe détecté : démarrage de l'overlay.")
                try:
                    overlay_process = subprocess.Popen(
                        [str(PYTHONW), str(OVERLAY)],
                        cwd=str(PROJECT_DIR),
                        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                    )
                except Exception as error:
                    log(f"Impossible de démarrer l'overlay : {error}")
                    overlay_process = None
        elif overlay_process is not None and now - last_game_seen >= STOP_GRACE_SECONDS:
            stop_overlay(overlay_process)
            overlay_process = None
            last_game_seen = 0.0

        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    main()
