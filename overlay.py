import getpass
import queue
import threading
import time
import sys
import base64
from pathlib import Path
from datetime import datetime

import grpc
from PySide6.QtCore import Qt, QTimer, QRect
from PySide6.QtGui import QColor, QFont, QPainter, QFontMetricsF
from PySide6.QtWidgets import QApplication, QWidget

from sc.game.telemetry.v1 import api_pb2
from sc.game.telemetry.v1 import api_pb2_grpc

ADDRESS = "127.0.0.1:2942"
DISPLAY_SECONDS = 18.0
FADE_SECONDS = 2.0

events = queue.Queue()


def telemetry_worker(passphrase):
    """Se reconnecte tant que le jeu est lancé et que le service n'est pas prêt."""
    previous_location = None
    while True:
        channel = grpc.insecure_channel(ADDRESS)
        stub = api_pb2_grpc.GameTelemetryServiceStub(channel)
        try:
            stream = stub.TelemetryStream(
                api_pb2.TelemetryStreamRequest(),
                metadata=(("authorization", f"Bearer {passphrase}"),),
            )
            for response in stream:
                if not response.HasField("actor"):
                    continue
                if not response.actor.HasField("state"):
                    continue
                state = response.actor.state
                if not state.HasField("location"):
                    continue
                hierarchy = [
                    item.display_name
                    for item in state.location.hierarchy
                    if item.display_name
                ]
                if not hierarchy:
                    continue
                current = tuple(hierarchy)
                if current != previous_location:
                    events.put(("location", hierarchy))
                    previous_location = current
        except grpc.RpcError as error:
            events.put(("error", f"{error.code().name}: {error.details()}"))
        except Exception as error:
            events.put(("error", str(error)))
        finally:
            channel.close()
        time.sleep(3)


def create_tick_sound():
    """Extrait sonore réel du MP3 fourni, intégré au script et atténué."""
    import base64
    sound_path = Path(__file__).with_name(".overlay_typing_reference.wav")
    if not sound_path.exists():
        audio_data = (
        'UklGRrQbAABXQVZFZm10IBAAAAABAAEARKwAAIhYAQACABAAZGF0YZAbAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
        'AAAAAAAAAAAAAAAAAAAA/////wAAAAD/////////////AAAAAAAA//8AAP////8AAAAA//////////8AAAAA////////////////'
        'AAAAAAAAAAD///7///8BAAAAAAAAAAAA//8AAAEAAAD//wAAAAD//wAAAgABAP7///8BAAAAAAACAAIA/v/+/wEA/v/9/wMABAD/'
        '/////v/7//3/BQAFAP///v8AAPv/+f8DAAkAAAD9/wEA+v/1/wQADgABAPv/AgD6//L/BwAUAAQA+v/7//L/9f8NABYAAwD6////'
        '7//m/wsAJgAIAPX////t/9v/BwAsABAA9//7/+T/1v8KAC0ADAD6////3v/S/xIANQAHAPL/BQDn/8//DwA/ABEA9f8HAOf/yP8M'
        'AEkAHQDy//7/4/+//wMAUAAgAN3/8P/o/7X/8f9YACcAzf/o/+3/tP/3/2UAKADT//z/6v+g/wQAgAAtANj/CwDo/5D/+f+IAEEA'
        '2//+/+r/jP/f/4IATwDR/+v/6f+A/8r/jQBbALz/5v/3/2v/r/+cAHoAy//l/+3/av+4/5sAdwDk/woA6v9I/7X/vACDAND/CAAG'
        'AEf/lP/JAKwAtv/W/xAAUv9u/7cAwAC2/7//+v80/1r/vQC6AJ//xP8MACb/PP+5AOQA2//W//7/MP9Z/8gA4gDe//j/HQAT/y7/'
        '5gASAbb/wf9GACT/3v7fAGQBrv90/zEANf/T/rAARgHK/5D/CwDn/qf+yABcAbD/jv9EACr/uf6mAH0BMADL/ykALf/h/tEAfQH0'
        '/8P/VgD6/oH+3wC2Aaz/N/9WADL/Gf53AAgCCQAV/wwAK/9Z/m8AnwHx/2f/RwAJ/+39XAAjAkEATv9kAHP/Nf5OACQCqgCh/1YA'
        'Wv8w/m4AOwJIAEb/awAT/3r9OgB/Ah4Ak/4hAIn/nf2t/18CyQAm//3/Ff+m/QEAMgJaADb/kQBw/zP9nf/iAiABFv9yAOz/oP2M'
        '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'
        )
        sound_path.write_bytes(base64.b64decode(audio_data))
    return sound_path


def play_tick(sound_path):
    try:
        import winsound
        winsound.PlaySound(
            str(sound_path),
            winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT,
        )
    except Exception:
        pass


class LocationOverlay(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Star Citizen Location Overlay")
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowTransparentForInput
        )
        # Native Qt per-pixel alpha surface: no color-key background and no panel.
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)

        screen = QApplication.primaryScreen().geometry()
        # Position du début de la zone du titre : 175 px depuis la gauche et 310 px depuis le bas.
        self.setGeometry(
            screen.x() + 175 - 30,
            screen.y() + screen.height() - 310 - 34,
            1920,
            220,
        )

        self.title = ""
        self.subtitle_parts = []
        self.visible_since = None
        self.tick_sound = create_tick_sound()
        self.last_sound_character_count = 0

        self.timer = QTimer(self)
        self.timer.setInterval(16)
        self.timer.timeout.connect(self.tick)
        self.timer.start()

        self.show()

    def set_location(self, hierarchy):
        # Ne rien afficher lorsque le lieu principal est un système stellaire.
        if hierarchy and hierarchy[-1].strip().casefold().endswith(" system"):
            self.title = ""
            self.subtitle_parts = []
            self.visible_since = None
            self.last_sound_character_count = 0
            self.update()
            return

        self.title = hierarchy[-1].upper()

        # Retirer le nom de l'étoile lorsqu'il est déjà représenté
        # par le nom du système (ex. « Stanton » avec « Stanton System »).
        system_star_names = {
            part.strip()[:-7].strip().casefold()
            for part in hierarchy
            if part.strip().casefold().endswith(" system")
        }
        subtitle_hierarchy = [
            part for part in reversed(hierarchy[:-1])
            if part.strip().casefold() not in system_star_names
        ]
        self.subtitle_parts = [
            part.upper() for part in (subtitle_hierarchy or ["Star Citizen"])
        ]
        self.visible_since = time.monotonic()
        self.last_sound_character_count = 0
        self.update()

    def tick(self):
        try:
            while True:
                kind, payload = events.get_nowait()
                if kind == "location":
                    print("Location received:", " > ".join(payload), flush=True)
                    self.set_location(payload)
                elif kind == "error":
                    print("Telemetry error:", payload, flush=True)
        except queue.Empty:
            pass

        if self.visible_since is not None:
            elapsed = time.monotonic() - self.visible_since
            if elapsed >= DISPLAY_SECONDS:
                self.visible_since = None
                self.title = ""
                self.subtitle_parts = []
                self.last_sound_character_count = 0
            self.update()

    def paintEvent(self, event):
        if not self.title or self.visible_since is None:
            return

        elapsed = time.monotonic() - self.visible_since
        fade_out_start = DISPLAY_SECONDS - FADE_SECONDS
        if elapsed > fade_out_start:
            fade_progress = max(
                0.0, min(1.0, (DISPLAY_SECONDS - elapsed) / FADE_SECONDS)
            )
            overall_alpha = fade_progress * fade_progress * (3.0 - 2.0 * fade_progress)
        else:
            overall_alpha = 1.0

        # Même intervalle entre la fin du titre et le sous-titre,
        # puis entre chaque élément du sous-titre.
        character_delay = 0.0675
        separator_delay = 0.80

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)

        title_font = QFont("Bahnschrift")
        title_font.setPointSize(72)
        title_font.setWeight(QFont.Weight.Light)
        title_font.setStretch(75)

        subtitle_font = QFont("Bahnschrift")
        subtitle_font.setPointSize(24)
        subtitle_font.setWeight(QFont.Weight.Light)
        subtitle_font.setStretch(78)

        text_color = QColor(200, 200, 200, int(255 * overall_alpha))

        # Titre révélé caractère par caractère.
        painter.setFont(title_font)
        title_metrics = QFontMetricsF(title_font)
        title_elapsed = max(0.0, elapsed - 3.0)
        title_count = min(len(self.title), max(0, int(title_elapsed / character_delay)))
        title_prefix = self.title[:title_count]
        revealed_character_count = title_count
        painter.setPen(text_color)
        painter.drawText(
            QRect(30, 34, 1050, 105),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop,
            title_prefix,
        )

        # Le premier élément du sous-titre commence après le titre
        # et le délai commun. Chaque élément suivant attend le même délai.
        painter.setFont(subtitle_font)
        subtitle_metrics = QFontMetricsF(subtitle_font)
        x = 31.0
        y = 146.0
        next_start = 3.0 + len(self.title) * character_delay + separator_delay

        for index, part in enumerate(self.subtitle_parts):
            if elapsed >= next_start:
                visible_count = min(
                    len(part),
                    max(0, int((elapsed - next_start) / character_delay))
                )
                visible_part = part[:visible_count]
                revealed_character_count += visible_count
                painter.setPen(text_color)
                painter.drawText(
                    int(x), int(y + subtitle_metrics.ascent()), visible_part
                )
            else:
                visible_count = 0

            x += subtitle_metrics.horizontalAdvance(part)
            next_start += len(part) * character_delay

            if index < len(self.subtitle_parts) - 1:
                separator = "  |  "
                if elapsed >= next_start:
                    painter.setPen(text_color)
                    painter.drawText(
                        int(x), int(y + subtitle_metrics.ascent()), separator
                    )
                x += subtitle_metrics.horizontalAdvance(separator)
                next_start += separator_delay

        # Date du lore : date réelle + 930 ans. Elle n'est affichée que
        # pendant le carton de localisation, jamais en permanence.
        now = datetime.now()
        lore_year = now.year + 930
        try:
            lore_date = now.replace(year=lore_year)
        except ValueError:  # 29 février : repli sur le 28 février
            lore_date = now.replace(year=lore_year, day=28)
        months_en = [
            "JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE",
            "JULY", "AUGUST", "SEPTEMBER", "OCTOBER", "NOVEMBER", "DECEMBER",
        ]
        date_line = f"{lore_date.day:02d} {months_en[lore_date.month - 1]} {lore_year}  |  {now:%H:%M:%S}"
        date_font = QFont("Bahnschrift")
        date_font.setPointSize(16)
        date_font.setWeight(QFont.Weight.Light)
        date_font.setStretch(78)
        painter.setFont(date_font)
        date_metrics = QFontMetricsF(date_font)
        date_start = next_start + separator_delay
        date_count = min(
            len(date_line),
            max(0, int((elapsed - date_start) / character_delay)),
        )
        painter.setPen(text_color)
        painter.drawText(
            31, 194, date_line[:date_count]
        )
        revealed_character_count += date_count

        painter.end()

        # Un très léger clic sonore à chaque nouveau caractère révélé.
        if revealed_character_count > self.last_sound_character_count:
            new_characters = revealed_character_count - self.last_sound_character_count
            for _ in range(min(new_characters, 3)):
                play_tick(self.tick_sound)
            self.last_sound_character_count = revealed_character_count



def load_or_create_passphrase():
    """Stocke la passphrase chiffrée avec Windows DPAPI (liée au compte Windows)."""
    import ctypes
    from ctypes import wintypes

    class DATA_BLOB(ctypes.Structure):
        _fields_ = [
            ("cbData", wintypes.DWORD),
            ("pbData", ctypes.POINTER(ctypes.c_byte)),
        ]

    crypt32 = ctypes.windll.crypt32
    kernel32 = ctypes.windll.kernel32
    passfile = Path(__file__).with_name(".telemetry_passphrase")

    def make_blob(data):
        buffer = ctypes.create_string_buffer(data)
        blob = DATA_BLOB(len(data), ctypes.cast(buffer, ctypes.POINTER(ctypes.c_byte)))
        return blob, buffer

    def protect(data):
        source, source_buffer = make_blob(data)
        result = DATA_BLOB()
        if not crypt32.CryptProtectData(
            ctypes.byref(source), "Star Citizen Telemetry",
            None, None, None, 0, ctypes.byref(result)
        ):
            raise ctypes.WinError()
        try:
            return ctypes.string_at(result.pbData, result.cbData)
        finally:
            kernel32.LocalFree(result.pbData)

    def unprotect(data):
        source, source_buffer = make_blob(data)
        result = DATA_BLOB()
        if not crypt32.CryptUnprotectData(
            ctypes.byref(source), None, None, None, None, 0, ctypes.byref(result)
        ):
            raise ctypes.WinError()
        try:
            return ctypes.string_at(result.pbData, result.cbData).decode("utf-8")
        finally:
            kernel32.LocalFree(result.pbData)

    if passfile.exists():
        try:
            return unprotect(passfile.read_bytes()).strip()
        except Exception as error:
            print(f"Impossible de déchiffrer la passphrase enregistrée : {error}")
            print("Le fichier chiffré devra être recréé.")

    passphrase = getpass.getpass("Passphrase télémétrie (saisie une seule fois) : ").strip()
    if not passphrase:
        return ""

    passfile.write_bytes(protect(passphrase.encode("utf-8")))
    print("Passphrase enregistrée de façon chiffrée pour ce compte Windows.")
    return passphrase


def main():
    print("=== STAR CITIZEN LOCATION OVERLAY (QT TRANSPARENT) ===")
    passphrase = load_or_create_passphrase()
    if not passphrase:
        print("No passphrase entered. Exiting.")
        return

    threading.Thread(
        target=telemetry_worker, args=(passphrase,), daemon=True
    ).start()

    app = QApplication(sys.argv)
    overlay = LocationOverlay()
    print("Overlay running. Keep Star Citizen in Borderless mode.", flush=True)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
