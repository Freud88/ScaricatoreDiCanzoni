import os
import sys
from PyQt6.QtCore import QThread, pyqtSignal
import yt_dlp

from utils import sanitize_filename, get_output_folder


def get_ffmpeg_dir() -> str | None:
    """
    Restituisce la directory contenente ffmpeg.exe.
    - In bundle PyInstaller: usa sys._MEIPASS
    - In sviluppo: usa il PATH di sistema (C:\\ffmpeg\\bin è già nel PATH)
    """
    if getattr(sys, "frozen", False):
        return sys._MEIPASS
    # In sviluppo: ritorna None e lascia che yt-dlp trovi ffmpeg dal PATH
    return None


class DownloadThread(QThread):
    """
    Esegue il download yt-dlp in un thread separato.

    Segnali:
        progress_updated(int)  - percentuale 0..100
        status_changed(str)    - messaggio di stato in italiano
        download_finished(str) - percorso del file MP3 salvato
        download_error(str)    - messaggio di errore user-friendly in italiano
    """

    progress_updated = pyqtSignal(int)
    status_changed = pyqtSignal(str)
    download_finished = pyqtSignal(str)
    download_error = pyqtSignal(str)

    def __init__(self, url: str, parent=None):
        super().__init__(parent)
        self.url = url
        self._final_path = None

    def run(self):
        output_folder = get_output_folder()
        ffmpeg_dir = get_ffmpeg_dir()

        # Template temporaneo - yt-dlp gestisce il nome del file
        outtmpl = os.path.join(output_folder, "%(title)s.%(ext)s")

        ydl_opts = {
            "format": "bestaudio/best",
            "postprocessors": [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }
            ],
            "outtmpl": outtmpl,
            "quiet": True,
            "no_warnings": True,
            "progress_hooks": [self._progress_hook],
            # Sanitizzazione nomi file per Windows
            "windowsfilenames": True,
        }

        if ffmpeg_dir:
            ydl_opts["ffmpeg_location"] = ffmpeg_dir

        try:
            self.status_changed.emit("Recupero informazioni video...")
            self.progress_updated.emit(0)

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(self.url, download=True)
                raw_title = info.get("title", "download")

            # Trova il file effettivamente salvato da yt-dlp
            final_path = self._find_downloaded_file(output_folder, raw_title)
            self._final_path = final_path
            self.progress_updated.emit(100)
            self.download_finished.emit(final_path)

        except yt_dlp.utils.DownloadError as e:
            msg = str(e).lower()
            if any(k in msg for k in ("private", "unavailable", "removed", "not available")):
                self.download_error.emit(
                    "Questo video non è disponibile.\n"
                    "Potrebbe essere privato o rimosso."
                )
            elif any(k in msg for k in ("network", "connection", "timeout", "unable to connect")):
                self.download_error.emit(
                    "Sembra che non ci sia connessione a Internet.\n"
                    "Controlla il WiFi e riprova."
                )
            else:
                self.download_error.emit(
                    "Qualcosa è andato storto durante il download.\n"
                    "Riprova tra qualche momento."
                )
        except Exception:
            self.download_error.emit(
                "Qualcosa è andato storto.\nRiprova tra qualche momento."
            )

    def _find_downloaded_file(self, folder: str, raw_title: str) -> str:
        """
        Trova il file MP3 salvato da yt-dlp nella cartella di output.
        Strategia: prima prova col nome pulito, poi cerca il più recente.
        """
        clean_title = sanitize_filename(raw_title)

        # Prova il nome che ci aspettiamo
        expected = os.path.join(folder, clean_title + ".mp3")
        if os.path.exists(expected):
            return expected

        # yt-dlp potrebbe aver usato la propria sanitizzazione
        # Cerca tutti gli mp3 nella cartella e prendi il più recente
        try:
            mp3s = [
                os.path.join(folder, f)
                for f in os.listdir(folder)
                if f.lower().endswith(".mp3")
            ]
            if mp3s:
                return max(mp3s, key=os.path.getmtime)
        except Exception:
            pass

        raise FileNotFoundError(f"File MP3 non trovato nella cartella {folder}")

    def _progress_hook(self, d: dict):
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate", 0)
            downloaded = d.get("downloaded_bytes", 0)
            if total > 0:
                pct = int(downloaded / total * 90)  # max 90% durante download
                self.progress_updated.emit(pct)
            self.status_changed.emit("Sto scaricando... attendere")
        elif d["status"] == "finished":
            self.progress_updated.emit(93)
            self.status_changed.emit("Conversione in MP3... attendere")
