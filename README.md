# Star Citizen Location Overlay

A transparent, cinematic location overlay for **Star Citizen**. It reads the
game's local telemetry stream and displays the current location hierarchy.

> Unofficial community project. Not affiliated with or endorsed by Cloud Imperium Games.

## Features
- Transparent, click-through overlay designed for Borderless mode.
- Animated location title and hierarchy.
- Subtle typing sound embedded in the Python source.
- Local telemetry connection (`127.0.0.1:2942`).
- Per-user telemetry passphrase encrypted with Windows DPAPI.
- Manual launch through `DEMARRER_OVERLAY.bat`.

## Requirements
- 64-bit Windows 10/11.
- Python 3.12 or newer, with the Python Launcher (`py`).
- Star Citizen with Game Telemetry enabled.
- Internet access during installation.

## Installation
1. Download this repository (**Code → Download ZIP**) and extract it to a permanent folder, e.g. `C:\StarCitizenLocationOverlay`.
2. Install 64-bit Python 3.12 or newer from https://www.python.org/downloads/. Ensure the Python Launcher is installed.
3. Double-click `installer.bat`. It creates a virtual environment, installs dependencies, downloads the required telemetry `.proto` files from the official SDK repository, and generates the Python gRPC modules.
4. In Star Citizen, enable **Game Telemetry** in `Options → Comms, FOIP, VR & Head Tracking`.
5. Run `configurer_passphrase.bat` and enter your own Game Telemetry Passphrase. Input is hidden. The passphrase is encrypted for the current Windows account using DPAPI.
6. Set Star Citizen to **Borderless** window mode.
7. Double-click `DEMARRER_OVERLAY.bat` and leave its console window open. The monitor detects Star Citizen and starts the overlay while the game runs.

## Security and privacy
- Never publish or share `.telemetry_passphrase`.
- The passphrase file is created locally after setup and protected using Windows DPAPI. It is not included in this repository.
- Do not upload `.venv`, log files, local configuration, or telemetry captures.
- Each user must configure their own passphrase on their own computer.

## Troubleshooting

### No location appears
- Verify that Game Telemetry is enabled in Star Citizen.
- Check that the passphrase entered during setup is the correct Game Telemetry Passphrase.
- Make sure Star Citizen is running in **Borderless** mode.

### The wrong passphrase was entered
If when entering your passphrase, "Telemetry error: UNAUTHENTICATED: Missing or wrong telemetry passphrase. Send 'authorization: Bearer <passphrase>'." appears, it means
you accidentally entered an incorrect passphrase, the overlay may fail to authenticate with the telemetry service.

1. Close the overlay monitor window (or press `Ctrl+C` in its console).
2. Open the project folder and enable **View → Show → Hidden items** in Windows File Explorer.
3. Delete the hidden file named `.telemetry_passphrase`.
4. Double-click `configurer_passphrase.bat`.
5. Enter the correct Game Telemetry Passphrase. The input is hidden while typing.
6. Start the project again with `DEMARRER_OVERLAY.bat`.

The passphrase is stored locally and encrypted for the current Windows account using Windows DPAPI. Do not send it to anyone or publish it.

### The overlay does not appear over the game
- Use **Borderless** window mode.

### The monitor reports an error
- Run `diagnostic_surveillance.bat` to inspect monitor output.
- If dependencies or generated telemetry modules are damaged, close the monitor, delete `.venv`, and run `installer.bat` again.

## Third-party components
Telemetry protocol definitions are downloaded during installation from:
https://github.com/cig-oss/starcitizen-sdk

Python dependencies include gRPC, Protocol Buffers, and PySide6. See their respective project pages and licenses.

See `LICENSE-NOTICE.txt` for distribution and trademark notes.

---

**Made by Gabi with ChatGPT**
