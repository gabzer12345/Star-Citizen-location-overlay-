"""Télécharge les schémas RSI Star Citizen 5.0.4 et génère le client Python gRPC."""
from pathlib import Path
from urllib.request import urlopen
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
PROTO_DIR = ROOT / "sc" / "game" / "telemetry" / "v1"
PROTO_DIR.mkdir(parents=True, exist_ok=True)

BASE = (
    "https://raw.githubusercontent.com/cig-oss/starcitizen-sdk/"
    "sc-5.0.4/crates/sc-telemetry-proto/proto/sc/game/telemetry/v1/"
)

for filename in ("types.proto", "api.proto"):
    target = PROTO_DIR / filename
    print(f"Téléchargement de {filename}...")
    with urlopen(BASE + filename, timeout=30) as response:
        target.write_bytes(response.read())

# Fichiers __init__.py : rendent le dossier importable comme package Python.
for folder in (
    ROOT / "sc",
    ROOT / "sc" / "game",
    ROOT / "sc" / "game" / "telemetry",
    PROTO_DIR,
):
    (folder / "__init__.py").touch(exist_ok=True)

command = [
    sys.executable, "-m", "grpc_tools.protoc",
    f"-I{ROOT}",
    f"--python_out={ROOT}",
    f"--grpc_python_out={ROOT}",
    str(PROTO_DIR / "types.proto"),
    str(PROTO_DIR / "api.proto"),
]
print("Génération des modules Python...")
subprocess.run(command, cwd=ROOT, check=True)
print("Modules de télémétrie préparés.")
