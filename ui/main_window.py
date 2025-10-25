import os
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QSlider, QListWidget, QFileDialog
)
from PyQt6.QtGui import QIcon, QFont, QPixmap
from PyQt6.QtCore import Qt, QSize, QTimer
from core.player import MusicPlayer
from ui.equalizer_widget import EqualizerWidget

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AIMP3 Style Player")
        self.setFixedSize(800, 600)

        self.player = MusicPlayer()

        # === Info técnica ===
        self.tech_info = QLabel("@newsticky | MP3 | 44 kHz | 136 kbps | 3.97 MB")
        self.tech_info.setFont(QFont("Montserrat", 10))
        self.tech_info.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # === Arte del álbum + info de pista ===
        self.album_art = QLabel()
        self.album_art.setPixmap(QPixmap("assets/cover.png").scaled(100, 100, Qt.AspectRatioMode.KeepAspectRatio))
        self.track_info = QLabel("Sin pista seleccionada")
        self.track_info.setFont(QFont("Montserrat", 11))

        track_layout = QHBoxLayout()
        track_layout.addWidget(self.album_art)
        track_layout.addWidget(self.track_info)

        # === Sliders ===
        self.volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(70)
        self.volume_slider.valueChanged.connect(self.change_volume)

        self.progress_slider = QSlider(Qt.Orientation.Horizontal)
        self.progress_slider.setRange(0, 100)
        self.progress_slider.setValue(0)

        # === Botones ===
        self.play_button = self.create_icon_button("assets/play.svg", self.play_music)
        self.pause_button = self.create_icon_button("assets/pause.svg", self.pause_music)
        self.next_button = self.create_icon_button("assets/next.svg", self.play_next)
        self.prev_button = self.create_icon_button("assets/prev.svg", self.play_previous)
        self.load_button = QPushButton("📂 Cargar carpeta")
        self.load_button.clicked.connect(self.load_music_folder)

        control_layout = QHBoxLayout()
        control_layout.addWidget(self.prev_button)
        control_layout.addWidget(self.play_button)
        control_layout.addWidget(self.pause_button)
        control_layout.addWidget(self.next_button)
        control_layout.addWidget(self.load_button)

        # === Lista de reproducción ===
        self.playlist = QListWidget()
        self.playlist.itemClicked.connect(self.select_song)

        # === Layout principal ===
        layout = QVBoxLayout()
        layout.addWidget(self.tech_info)
        layout.addLayout(track_layout)
        layout.addLayout(control_layout)
        layout.addWidget(QLabel("Volumen"))
        layout.addWidget(self.volume_slider)
        layout.addWidget(QLabel("Progreso"))
        layout.addWidget(self.progress_slider)
        layout.addWidget(QLabel("Lista de reproducción"))
        layout.addWidget(self.playlist)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        # === Ecualizador flotante ===
        self.equalizer = EqualizerWidget()
        self.equalizer.setParent(self)
        self.equalizer.move(660, 20)

        # === Temporizador ===
        self.timer = QTimer()
        self.timer.setInterval(500)
        self.timer.timeout.connect(self.update_progress)
        self.timer.start()

        self.load_music_folder("assets")

    def create_icon_button(self, icon_path, callback):
        btn = QPushButton()
        btn.setIcon(QIcon(icon_path))
        btn.setIconSize(QSize(48, 48))
        btn.setStyleSheet("border: none;")
        btn.clicked.connect(callback)
        return btn

    def load_music_folder(self, folder=None):
        if not folder:
            folder = QFileDialog.getExistingDirectory(self, "Seleccionar carpeta")
        if folder:
            self.playlist.clear()
            for file in os.listdir(folder):
                if file.endswith(".mp3"):
                    self.playlist.addItem(os.path.join(folder, file))

    def play_music(self):
        item = self.playlist.currentItem()
        if item:
            path = item.text()
            self.player.play(path)
            self.track_info.setText(f"Reproduciendo: {os.path.basename(path)}")

    def pause_music(self):
        self.player.pause()

    def play_next(self):
        row = self.playlist.currentRow()
        if row < self.playlist.count() - 1:
            self.playlist.setCurrentRow(row + 1)
            self.play_music()

    def play_previous(self):
        row = self.playlist.currentRow()
        if row > 0:
            self.playlist.setCurrentRow(row - 1)
            self.play_music()

    def select_song(self, item):
        self.play_music()

    def change_volume(self, value):
        self.player.set_volume(value)

    def update_progress(self):
        if self.player.length > 0:
            pos = self.player.get_position()
            percent = int((pos / self.player.length) * 100)
            self.progress_slider.setValue(percent)