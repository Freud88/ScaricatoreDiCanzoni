import re
import os
from urllib.parse import urlparse, parse_qs

# --- Validazione URL YouTube ---

YOUTUBE_DOMAINS = {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"}


def is_valid_youtube_url(url: str) -> bool:
    """
    Restituisce True se l'URL è un link YouTube valido.
    Supporta:
      https://www.youtube.com/watch?v=XXXXX
      https://youtu.be/XXXXX
      https://m.youtube.com/watch?v=XXXXX
    """
    try:
        url = url.strip()
        if not url:
            return False
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https"):
            return False

        domain = parsed.netloc.lower()
        if domain not in YOUTUBE_DOMAINS:
            return False

        if domain == "youtu.be":
            return bool(parsed.path.strip("/"))

        if domain in ("youtube.com", "www.youtube.com", "m.youtube.com"):
            qs = parse_qs(parsed.query)
            return "v" in qs and bool(qs["v"][0])

        return False
    except Exception:
        return False


# --- Pulizia nome file ---

INVALID_WIN_CHARS = r'\/:*?"<>|'


def sanitize_filename(title: str) -> str:
    """
    Rimuove i caratteri non validi per i nomi file Windows.
    Limita a 200 caratteri per evitare problemi con PATH troppo lunghi.
    """
    for ch in INVALID_WIN_CHARS:
        title = title.replace(ch, "")
    title = re.sub(r"\s+", " ", title).strip()
    title = title[:200]
    return title or "download"


def unique_filepath(folder: str, base_name: str, ext: str = ".mp3") -> str:
    """
    Restituisce un percorso file garantito non-esistente.
    Se 'canzone.mp3' esiste già, prova 'canzone (2).mp3', ecc.
    """
    candidate = os.path.join(folder, base_name + ext)
    if not os.path.exists(candidate):
        return candidate
    counter = 2
    while True:
        candidate = os.path.join(folder, f"{base_name} ({counter}){ext}")
        if not os.path.exists(candidate):
            return candidate
        counter += 1


# --- Cartella di output ---

def get_output_folder() -> str:
    """
    Restituisce il percorso Desktop/MusicDown, creandolo se non esiste.
    """
    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    folder = os.path.join(desktop, "MusicDown")
    os.makedirs(folder, exist_ok=True)
    return folder
