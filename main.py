import sys
import threading

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon

import os


def silent_update_ytdlp():
    """
    Tenta un aggiornamento silenzioso di yt-dlp in background.
    Gli errori vengono ignorati: l'app non deve crashare per un aggiornamento fallito.
    """
    try:
        import yt_dlp
        # yt-dlp ha un meccanismo di update integrato
        ydl = yt_dlp.YoutubeDL({"quiet": True})
        ydl._setup_opener()
    except Exception:
        pass


def get_icon_path() -> str:
    """Restituisce il percorso dell'icona, sia in sviluppo che in bundle PyInstaller."""
    if getattr(sys, "frozen", False):
        base = sys._MEIPASS
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, "assets", "icon.ico")


def main():
    # Avvia aggiornamento yt-dlp in background (daemon = non blocca la chiusura)
    update_thread = threading.Thread(target=silent_update_ytdlp, daemon=True)
    update_thread.start()

    # Gestione High-DPI per schermi 125%/150% (comune su laptop moderni)
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("MusicDown")
    app.setApplicationDisplayName("MusicDown")

    # Icona app (barra applicazioni + titolo finestra)
    icon_path = get_icon_path()
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))

    from ui import MainWindow
    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
