import sys
import os
import yt_dlp
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QTextEdit, QLabel, QFileDialog, 
                             QProgressBar, QScrollArea, QFrame, QMessageBox)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QObject, QSettings


def find_ffmpeg_dir():
    """Return the folder holding a bundled ffmpeg, or None to use the system one.

    When frozen by PyInstaller the binary is unpacked next to the executable,
    so a user without ffmpeg installed can still merge video and audio.
    """
    if getattr(sys, 'frozen', False):
        base = sys._MEIPASS
    else:
        base = os.path.dirname(os.path.abspath(__file__))

    name = 'ffmpeg.exe' if os.name == 'nt' else 'ffmpeg'
    bundled = os.path.join(base, 'bin')
    if os.path.exists(os.path.join(bundled, name)):
        return bundled
    return None

class DownloadWorker(QThread):
    progress_signal = pyqtSignal(float)
    status_signal = pyqtSignal(str)
    finished_signal = pyqtSignal()
    error_signal = pyqtSignal(str)

    def __init__(self, url, save_path, options):
        super().__init__()
        self.url = url
        self.save_path = save_path
        self.options = options.copy()
        
        # Configure output template with save path
        self.options['outtmpl'] = os.path.join(save_path, '%(title)s.%(ext)s')
        self.options['progress_hooks'] = [self.progress_hook]

    def progress_hook(self, d):
        if d['status'] == 'downloading':
            try:
                p = d.get('_percent_str', '0%').replace('%', '')
                self.progress_signal.emit(float(p))
                self.status_signal.emit(f"Downloading: {d.get('_percent_str')} - {d.get('_eta_str', 'Unknown ETA')}")
            except ValueError:
                pass
        elif d['status'] == 'finished':
            self.progress_signal.emit(100)
            self.status_signal.emit("Processing completed file...")

    def run(self):
        try:
            with yt_dlp.YoutubeDL(self.options) as ydl:
                ydl.download([self.url])
            self.status_signal.emit("Finished")
            self.finished_signal.emit()
        except Exception as e:
            self.error_signal.emit(str(e))

class ProgressWidget(QFrame):
    def __init__(self, url):
        super().__init__()
        self.setFrameStyle(QFrame.Shape.StyledPanel | QFrame.Shadow.Raised)
        layout = QVBoxLayout()
        
        self.title_label = QLabel(f"URL: {url}")
        self.status_label = QLabel("Waiting...")
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        
        layout.addWidget(self.title_label)
        layout.addWidget(self.status_label)
        layout.addWidget(self.progress_bar)
        self.setLayout(layout)

    def update_progress(self, val):
        self.progress_bar.setValue(int(val))

    def update_status(self, status):
        self.status_label.setText(status)

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("YouTube Downloader")
        self.resize(600, 500)
        self.settings = QSettings("Gemini", "YoutubeDownloader")
        self.init_ui()
        self.download_threads = []

    def init_ui(self):
        main_layout = QVBoxLayout()

        # URL Input
        main_layout.addWidget(QLabel("Enter YouTube URLs (one per line):"))
        self.url_input = QTextEdit()
        main_layout.addWidget(self.url_input)

        # Settings
        settings_layout = QHBoxLayout()
        
        # Load last path
        self.save_path = self.settings.value("save_path", os.getcwd())
        
        self.path_label = QLabel(f"Save to: {self.save_path}")
        self.path_btn = QPushButton("Select Folder")
        self.path_btn.clicked.connect(self.select_folder)
        
        settings_layout.addWidget(self.path_label)
        settings_layout.addWidget(self.path_btn)
        main_layout.addLayout(settings_layout)

        # Start Button
        self.start_btn = QPushButton("Start Download")
        self.start_btn.clicked.connect(self.start_download)
        main_layout.addWidget(self.start_btn)

        # Progress Area
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.progress_container = QWidget()
        self.progress_layout = QVBoxLayout(self.progress_container)
        self.progress_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.scroll_area.setWidget(self.progress_container)
        
        main_layout.addWidget(QLabel("Progress:"))
        main_layout.addWidget(self.scroll_area)

        self.setLayout(main_layout)

    def select_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Download Folder", self.save_path)
        if folder:
            self.save_path = folder
            self.settings.setValue("save_path", folder)
            self.path_label.setText(f"Save to: {folder}")

    def start_download(self):
        urls = self.url_input.toPlainText().strip().split('\n')
        # Filter empty strings and remove duplicates while preserving order
        urls = list(dict.fromkeys([url.strip() for url in urls if url.strip()]))

        if not urls:
            QMessageBox.warning(self, "No URL", "Please enter at least one URL.")
            return

        # Clear previous progress widgets if needed, or append? Let's append for now or clear.
        # For simplicity, let's keep adding.
        
        common_opts = {
            # YouTube no longer serves a combined stream for most videos,
            # so pick the best video and audio separately and let ffmpeg merge them.
            'format': 'bestvideo+bestaudio/best',
            'merge_output_format': 'mp4',
            'extractor_args': {'generic': ['impersonate']},
        }

        # Prefer a bundled ffmpeg so the frozen build works without a system install.
        ffmpeg_dir = find_ffmpeg_dir()
        if ffmpeg_dir:
            common_opts['ffmpeg_location'] = ffmpeg_dir

        for url in urls:
            progress_widget = ProgressWidget(url)
            self.progress_layout.addWidget(progress_widget)
            
            worker = DownloadWorker(url, self.save_path, common_opts)
            worker.progress_signal.connect(progress_widget.update_progress)
            worker.status_signal.connect(progress_widget.update_status)
            worker.error_signal.connect(lambda e, w=progress_widget: w.update_status(f"Error: {e}"))
            
            # Clean up thread reference when done
            worker.finished_signal.connect(lambda w=worker: self.cleanup_thread(w))
            
            self.download_threads.append(worker)
            worker.start()

    def cleanup_thread(self, worker):
        if worker in self.download_threads:
            self.download_threads.remove(worker)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
