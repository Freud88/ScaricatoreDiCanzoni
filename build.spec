# build.spec - Configurazione PyInstaller per MusicDown
#
# Prerequisiti:
#   pip install pyinstaller
#   pip install PyQt6 yt-dlp
#
# Comando di build:
#   pyinstaller build.spec --clean
#
# Output: dist\MusicDown.exe

import sys
import os
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

block_cipher = None

# Percorso a ffmpeg sul sistema (già installato in C:\ffmpeg\bin)
FFMPEG_BIN_DIR = r"C:\ffmpeg\bin"

a = Analysis(
    ["main.py"],
    pathex=["."],
    binaries=[
        # Includiamo ffmpeg.exe e ffprobe.exe nell'exe
        # PyInstaller li estrae in sys._MEIPASS a runtime
        (os.path.join(FFMPEG_BIN_DIR, "ffmpeg.exe"), "."),
        (os.path.join(FFMPEG_BIN_DIR, "ffprobe.exe"), "."),
    ],
    datas=[
        # Icona dell'app
        ("assets/icon.ico", "assets"),
        # yt-dlp necessita dei suoi file di dati (estrattori, ecc.)
        *collect_data_files("yt_dlp"),
    ],
    hiddenimports=[
        # yt-dlp usa import dinamici per i suoi 1800+ estrattori
        # collect_submodules è essenziale altrimenti YouTube non funziona nel bundle
        *collect_submodules("yt_dlp"),
        "yt_dlp.extractor._extractors",
        "yt_dlp.extractor.youtube",
        "yt_dlp.extractor.common",
        "yt_dlp.postprocessor",
        "yt_dlp.postprocessor.ffmpeg",
        "yt_dlp.update",
        # PyQt6
        "PyQt6.QtPrintSupport",
        "PyQt6.sip",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # Riduce dimensioni exe escludendo librerie non necessarie
        "matplotlib",
        "numpy",
        "pandas",
        "PIL",
        "tkinter",
        "unittest",
        "xmlrpc",
        "test",
        "distutils",
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="MusicDown",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,        # NON usare strip su Windows: rompe le DLL Qt
    upx=True,           # UPX per ridurre la dimensione
    upx_exclude=[
        "vcruntime140.dll",
        "msvcp140.dll",
        "ucrtbase.dll",
        "api-ms-win-*.dll",
    ],
    runtime_tmpdir=None,
    console=False,      # IMPORTANTE: False = nessuna finestra terminale
    icon="assets/icon.ico",
    uac_admin=False,
    uac_uiaccess=False,
)
