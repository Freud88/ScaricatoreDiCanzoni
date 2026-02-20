import os
import subprocess

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QProgressBar, QFrame, QApplication
)
from PyQt6.QtCore import Qt, QTimer, pyqtSlot
from PyQt6.QtGui import QFont, QIcon

from utils import is_valid_youtube_url, get_output_folder

# --- Stati dell'applicazione ---
STATE_INITIAL = "initial"
STATE_LINK_PASTED = "link_pasted"
STATE_DOWNLOADING = "downloading"
STATE_COMPLETED = "completed"


class GuidePanel(QFrame):
    """
    Pannello guida sempre visibile con 5 passi numerati.
    Si aggiorna visivamente in base allo stato dell'app.
    """

    STEPS = [
        "Vai su YouTube e cerca la canzone che vuoi",
        'Copia il link: clicca sulla barra in alto\n   poi tasto destro → "Copia"',
        'Torna qui e incolla il link nel campo\n   (tasto destro → "Incolla")',
        'Clicca il bottone blu "Scarica MP3"',
        'Il file MP3 è nella cartella\n   "MusicDown" sul Desktop!',
    ]

    # Per ogni stato: lista di status per ciascun passo
    # "active" = evidenziato, "done" = completato con ✅, "progress" = in corso, "pending" = grigio
    STATE_STEP_CONFIG = {
        STATE_INITIAL:     ["active",   "active",   "active",   "pending",  "pending"],
        STATE_LINK_PASTED: ["done",     "done",     "done",     "active",   "pending"],
        STATE_DOWNLOADING: ["done",     "done",     "done",     "progress", "pending"],
        STATE_COMPLETED:   ["done",     "done",     "done",     "done",     "done"],
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("GuidePanel")
        self._build_ui()
        self.set_state(STATE_INITIAL)

    def _build_ui(self):
        self.setStyleSheet("""
            QFrame#GuidePanel {
                background-color: #E3F2FD;
                border: 2px solid #90CAF9;
                border-radius: 10px;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setSpacing(5)
        layout.setContentsMargins(16, 10, 16, 10)

        header = QLabel("📋  COSA FARE:")
        header.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        header.setStyleSheet("color: #1565C0; background: transparent;")
        layout.addWidget(header)

        self._step_labels = []
        circles = ["①", "②", "③", "④", "⑤"]
        for i in range(len(self.STEPS)):
            lbl = QLabel()
            lbl.setFont(QFont("Segoe UI", 12))
            lbl.setWordWrap(True)
            lbl.setTextFormat(Qt.TextFormat.RichText)
            lbl.setStyleSheet("background: transparent;")
            lbl.setMinimumHeight(36)
            self._step_labels.append(lbl)
            layout.addWidget(lbl)

    def set_state(self, state: str):
        config = self.STATE_STEP_CONFIG.get(state, self.STATE_STEP_CONFIG[STATE_INITIAL])
        circles = ["①", "②", "③", "④", "⑤"]

        for i, (status, lbl) in enumerate(zip(config, self._step_labels)):
            c = circles[i]
            text = self.STEPS[i].replace("\n", "<br>")

            if status == "done":
                lbl.setText(
                    f'<span style="color:#388E3C; font-size:13pt;">✅ {c}</span>'
                    f'<span style="color:#9E9E9E; font-size:12pt;"> {text}</span>'
                )
            elif status == "active":
                lbl.setText(
                    f'<span style="color:#1565C0; font-size:13pt; font-weight:bold;">👉 {c}</span>'
                    f'<span style="color:#1565C0; font-size:12pt; font-weight:bold;"> {text}</span>'
                )
            elif status == "progress":
                lbl.setText(
                    f'<span style="color:#E65100; font-size:13pt; font-weight:bold;">⏳ {c}</span>'
                    f'<span style="color:#E65100; font-size:12pt; font-weight:bold;"> Sto scaricando...</span>'
                )
            else:  # pending
                lbl.setText(
                    f'<span style="color:#BDBDBD; font-size:13pt;">{c}</span>'
                    f'<span style="color:#BDBDBD; font-size:12pt;"> {text}</span>'
                )


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self._state = STATE_INITIAL
        self._download_thread = None
        self._last_saved_path = None
        self._build_ui()
        self._apply_styles()
        self._setup_window()
        # Controlla appunti dopo che il loop eventi è avviato
        QTimer.singleShot(150, self._check_clipboard_on_start)

    def _setup_window(self):
        self.setWindowTitle("MusicDown")
        self.setFixedSize(560, 620)
        self.setWindowFlags(
            Qt.WindowType.Window |
            Qt.WindowType.WindowCloseButtonHint |
            Qt.WindowType.WindowMinimizeButtonHint
        )

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 14, 20, 14)
        root.setSpacing(10)

        # --- Titolo ---
        title = QLabel("🎵  MusicDown")
        title.setFont(QFont("Segoe UI", 24, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("color: #1565C0;")
        root.addWidget(title)

        subtitle = QLabel("Scarica musica da YouTube")
        subtitle.setFont(QFont("Segoe UI", 13))
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: #757575;")
        root.addWidget(subtitle)

        # --- Pannello guida ---
        self.guide = GuidePanel()
        root.addWidget(self.guide)

        # --- Campo URL ---
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("Incolla qui il link di YouTube...")
        self.url_input.setFont(QFont("Segoe UI", 14))
        self.url_input.setMinimumHeight(50)
        self.url_input.textChanged.connect(self._on_url_changed)
        root.addWidget(self.url_input)

        # --- Bottone Scarica ---
        self.download_btn = QPushButton("📥  Scarica MP3")
        self.download_btn.setObjectName("DownloadBtn")
        self.download_btn.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        self.download_btn.setMinimumSize(220, 64)
        self.download_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.download_btn.clicked.connect(self._on_download_clicked)
        root.addWidget(self.download_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        # --- Barra di progresso ---
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setMinimumHeight(24)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat("%p%")
        root.addWidget(self.progress_bar)

        # --- Etichetta stato ---
        self.status_label = QLabel("Pronto")
        self.status_label.setFont(QFont("Segoe UI", 13))
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setWordWrap(True)
        self.status_label.setMinimumHeight(44)
        root.addWidget(self.status_label)

        # --- Bottoni post-download (nascosti finché non completato) ---
        self.post_buttons_widget = QWidget()
        hbox = QHBoxLayout(self.post_buttons_widget)
        hbox.setSpacing(10)
        hbox.setContentsMargins(0, 0, 0, 0)

        self.open_folder_btn = QPushButton("📂  Apri cartella")
        self.open_folder_btn.setObjectName("OpenFolderBtn")
        self.open_folder_btn.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        self.open_folder_btn.setMinimumHeight(54)
        self.open_folder_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.open_folder_btn.clicked.connect(self._on_open_folder)

        self.reset_btn = QPushButton("🔄  Scarica un'altra canzone")
        self.reset_btn.setObjectName("ResetBtn")
        self.reset_btn.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        self.reset_btn.setMinimumHeight(54)
        self.reset_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.reset_btn.clicked.connect(self._on_reset)

        hbox.addWidget(self.open_folder_btn)
        hbox.addWidget(self.reset_btn)
        self.post_buttons_widget.setVisible(False)
        root.addWidget(self.post_buttons_widget)

        root.addStretch()

    def _apply_styles(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #F5F5F5;
                color: #333333;
                font-family: "Segoe UI";
            }
            QLineEdit {
                border: 2px solid #BDBDBD;
                border-radius: 8px;
                padding: 8px 12px;
                background: white;
                color: #333;
                font-size: 14pt;
            }
            QLineEdit:focus {
                border-color: #2196F3;
            }
            QPushButton#DownloadBtn {
                background-color: #2196F3;
                color: white;
                border-radius: 12px;
                border: none;
                padding: 12px 36px;
            }
            QPushButton#DownloadBtn:hover {
                background-color: #1976D2;
            }
            QPushButton#DownloadBtn:pressed {
                background-color: #1565C0;
            }
            QPushButton#DownloadBtn:disabled {
                background-color: #BDBDBD;
                color: #757575;
            }
            QPushButton#OpenFolderBtn {
                background-color: #4CAF50;
                color: white;
                border-radius: 8px;
                border: none;
                padding: 8px 16px;
            }
            QPushButton#OpenFolderBtn:hover {
                background-color: #388E3C;
            }
            QPushButton#ResetBtn {
                background-color: #FF9800;
                color: white;
                border-radius: 8px;
                border: none;
                padding: 8px 16px;
            }
            QPushButton#ResetBtn:hover {
                background-color: #F57C00;
            }
            QProgressBar {
                border: 1px solid #BDBDBD;
                border-radius: 8px;
                text-align: center;
                background: #E0E0E0;
                font-size: 12pt;
                font-weight: bold;
                color: #333;
            }
            QProgressBar::chunk {
                background-color: #2196F3;
                border-radius: 8px;
            }
        """)

    # --- Transizioni di stato ---

    def _set_state(self, state: str):
        self._state = state
        self.guide.set_state(state)

        if state == STATE_INITIAL:
            self.download_btn.setEnabled(True)
            self.download_btn.setVisible(True)
            self.url_input.setEnabled(True)
            self.progress_bar.setValue(0)
            self.status_label.setText("Pronto")
            self.post_buttons_widget.setVisible(False)

        elif state == STATE_LINK_PASTED:
            self.download_btn.setEnabled(True)
            self.download_btn.setVisible(True)
            self.url_input.setEnabled(True)
            self.progress_bar.setValue(0)
            self.status_label.setText("✅ Link pronto! Clicca \"Scarica MP3\" per continuare.")
            self.post_buttons_widget.setVisible(False)

        elif state == STATE_DOWNLOADING:
            self.download_btn.setEnabled(False)
            self.download_btn.setVisible(False)
            self.url_input.setEnabled(False)
            self.progress_bar.setValue(0)
            self.status_label.setText("Sto scaricando... attendere")
            self.post_buttons_widget.setVisible(False)

        elif state == STATE_COMPLETED:
            self.download_btn.setEnabled(True)
            self.download_btn.setVisible(False)
            self.url_input.setEnabled(True)
            self.progress_bar.setValue(100)
            self.status_label.setText(
                "✅ Fatto! Il file è stato salvato nella cartella\n"
                "\"MusicDown\" sul Desktop."
            )
            self.post_buttons_widget.setVisible(True)

    # --- Slot / gestori segnali ---

    @pyqtSlot(str)
    def _on_url_changed(self, text: str):
        # Non cambiare stato se stiamo scaricando o abbiamo appena finito
        if self._state in (STATE_DOWNLOADING, STATE_COMPLETED):
            return
        if is_valid_youtube_url(text):
            self._set_state(STATE_LINK_PASTED)
        else:
            self._set_state(STATE_INITIAL)

    @pyqtSlot()
    def _on_download_clicked(self):
        url = self.url_input.text().strip()
        if not is_valid_youtube_url(url):
            self.status_label.setText(
                "⚠️  Questo non sembra un link di YouTube.\n"
                "Prova a copiare il link dalla barra degli indirizzi del browser."
            )
            self.url_input.setFocus()
            return
        self._start_download(url)

    def _start_download(self, url: str):
        from downloader import DownloadThread
        self._set_state(STATE_DOWNLOADING)
        self._download_thread = DownloadThread(url, parent=self)
        self._download_thread.progress_updated.connect(self._on_progress)
        self._download_thread.status_changed.connect(self._on_status)
        self._download_thread.download_finished.connect(self._on_finished)
        self._download_thread.download_error.connect(self._on_error)
        self._download_thread.start()

    @pyqtSlot(int)
    def _on_progress(self, value: int):
        self.progress_bar.setValue(value)

    @pyqtSlot(str)
    def _on_status(self, msg: str):
        self.status_label.setText(msg)

    @pyqtSlot(str)
    def _on_finished(self, filepath: str):
        self._last_saved_path = filepath
        self._set_state(STATE_COMPLETED)

    @pyqtSlot(str)
    def _on_error(self, msg: str):
        self._set_state(STATE_INITIAL)
        self.status_label.setText(f"❕  {msg}")
        self.progress_bar.setValue(0)

    @pyqtSlot()
    def _on_open_folder(self):
        if self._last_saved_path and os.path.exists(self._last_saved_path):
            subprocess.Popen(["explorer", "/select,", self._last_saved_path])
        else:
            folder = get_output_folder()
            subprocess.Popen(["explorer", folder])

    @pyqtSlot()
    def _on_reset(self):
        self._last_saved_path = None
        self._state = STATE_INITIAL  # Setta stato prima di pulire il testo
        self.url_input.clear()       # Questo triggera _on_url_changed
        self._set_state(STATE_INITIAL)
        self.url_input.setFocus()

    def _check_clipboard_on_start(self):
        """Controlla se negli appunti c'è un URL YouTube all'avvio."""
        try:
            clipboard = QApplication.clipboard()
            text = clipboard.text().strip()
            if is_valid_youtube_url(text):
                self.url_input.setText(text)
                self.status_label.setText(
                    "Ho trovato un link di YouTube! Clicca \"Scarica MP3\" per continuare."
                )
                # _on_url_changed si occupa della transizione di stato
        except Exception:
            pass

    def closeEvent(self, event):
        """Termina il thread di download se la finestra viene chiusa durante il download."""
        if self._download_thread and self._download_thread.isRunning():
            self._download_thread.terminate()
            self._download_thread.wait(3000)
        event.accept()
