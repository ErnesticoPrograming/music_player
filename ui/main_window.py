import os
import random
import pygame
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QSlider, QListWidget, QFileDialog, QSizePolicy
)
from PyQt6.QtGui import QIcon, QFont, QPixmap, QFontMetrics
from PyQt6.QtCore import Qt, QSize, QTimer, QPropertyAnimation, QEasingCurve
from core.player import MusicPlayer
from ui.equalizer_widget import EqualizerWidget

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Neon Music Player")
        self.setFixedSize(800, 600)

        self.player = MusicPlayer()
        self.current_path = None
        self.repeat_mode = False
        self.shuffle_mode = False

        # === Arte del álbum ===
        self.album_art = QLabel()
        self.album_art.setPixmap(QPixmap("assets/cover.png").scaled(120, 120, Qt.AspectRatioMode.KeepAspectRatio))
        self.album_art.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # === Info de pista ===
        self.track_info = QLabel("Sin pista seleccionada")
        self.track_info.setFont(QFont("Montserrat", 11))
        self.track_info.setFixedWidth(540)
        self.track_info.setWordWrap(False)
        self.track_info.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Preferred)

        # === Tiempo ===
        self.time_label = QLabel("00:00 / 00:00")
        self.time_label.setFont(QFont("Montserrat", 10))
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # === Sliders ===
        self.progress_slider = QSlider(Qt.Orientation.Horizontal)
        self.progress_slider.setRange(0, 100)
        self.progress_slider.setValue(0)
        self.progress_slider.sliderReleased.connect(self.seek_position)

        self.volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(70)
        self.volume_slider.valueChanged.connect(self.change_volume)

        self.volume_label = QLabel("Volumen: 70%")
        self.volume_label.setFont(QFont("Montserrat", 10))

        # === Botones ===
        self.play_button = self.create_icon_button("assets/play.svg", self.play_music)
        self.pause_button = self.create_icon_button("assets/pause.svg", self.pause_music)
        self.stop_button = self.create_icon_button("assets/stop.svg", self.stop_music)
        self.next_button = self.create_icon_button("assets/next.svg", self.play_next)
        self.prev_button = self.create_icon_button("assets/prev.svg", self.play_previous)
        self.repeat_button = QPushButton("🔁")
        self.repeat_button.clicked.connect(self.toggle_repeat)
        self.shuffle_button = QPushButton("🔀")
        self.shuffle_button.clicked.connect(self.toggle_shuffle)
        self.load_button = QPushButton("📂 Cargar carpeta")
        self.load_button.clicked.connect(self.load_music_folder)

        control_layout = QHBoxLayout()
        control_layout.addWidget(self.prev_button)
        control_layout.addWidget(self.play_button)
        control_layout.addWidget(self.pause_button)
        control_layout.addWidget(self.stop_button)
        control_layout.addWidget(self.next_button)
        control_layout.addWidget(self.repeat_button)
        control_layout.addWidget(self.shuffle_button)
        control_layout.addWidget(self.load_button)

        # === Lista de reproducción ===
        self.playlist = QListWidget()
        self.playlist.itemClicked.connect(self.select_song)

        # === Layout principal ===
        layout = QVBoxLayout()
        layout.addWidget(self.album_art)
        layout.addWidget(self.track_info)
        layout.addLayout(control_layout)
        layout.addWidget(self.progress_slider)
        layout.addWidget(self.time_label)
        layout.addWidget(self.volume_label)
        layout.addWidget(self.volume_slider)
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
        try:
            if not folder:
                folder = QFileDialog.getExistingDirectory(self, "Seleccionar carpeta")
            if not folder or not os.path.exists(folder):
                return

            self.playlist.clear()
            for file in os.listdir(folder):
                full_path = os.path.join(folder, file)
                if os.path.isfile(full_path) and file.lower().endswith((".mp3", ".ogg", ".wav")):
                    self.playlist.addItem(full_path)
        except Exception as e:
            print(f"[ERROR] No se pudo cargar la carpeta:\n{e}")

    def play_music(self):
        item = self.playlist.currentItem()
        if item:
            path = item.text()
            self.player.play(path)
            self.current_path = path
            self.set_track_text(f"🎵 {os.path.basename(path)}")
            self.animate_play_button()

    def pause_music(self):
        self.player.pause()

    def stop_music(self):
        self.player.stop()
        self.progress_slider.setValue(0)
        self.time_label.setText("00:00 / 00:00")

    def play_next(self):
        if self.shuffle_mode:
            row = random.randint(0, self.playlist.count() - 1)
        else:
            row = self.playlist.currentRow() + 1
        if row < self.playlist.count():
            self.playlist.setCurrentRow(row)
            self.play_music()

    def play_previous(self):
        row = self.playlist.currentRow() - 1
        if row >= 0:
            self.playlist.setCurrentRow(row)
            self.play_music()

    def toggle_repeat(self):
        self.repeat_mode = not self.repeat_mode
        self.repeat_button.setText("🔁 ON" if self.repeat_mode else "🔁")

    def toggle_shuffle(self):
        self.shuffle_mode = not self.shuffle_mode
        self.shuffle_button.setText("🔀 ON" if self.shuffle_mode else "🔀")

    def select_song(self, item):
        self.play_music()

    def change_volume(self, value):
        self.player.set_volume(value)
        self.volume_label.setText(f"Volumen: {value}%")

    def seek_position(self):
        if self.player.length > 0 and self.current_path:
           percent = self.progress_slider.value()
           new_time = (percent / 100) * self.player.length

        if self.current_path.lower().endswith((".ogg", ".wav")):
            try:
                self.player.play(self.current_path, start_time=new_time)
            except Exception as e:
                print(f"[ERROR] No se pudo avanzar la canción:\n{e}")
        else:
            print("[INFO] Avance no disponible para este formato.")

    def update_progress(self):
        if self.player.length > 0:
            pos = self.player.get_position()
            percent = int((pos / self.player.length) * 100)
            self.progress_slider.setValue(percent)

            elapsed = self.format_time(pos)
            total = self.format_time(self.player.length)
            self.time_label.setText(f"{elapsed} / {total}")

            if percent >= 99:
                if self.repeat_mode:
                    self.play_music()
                else:
                    self.play_next()

    def format_time(self, seconds):
        mins = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{mins:02}:{secs:02}"

    def animate_play_button(self):
        if hasattr(self, "anim") and self.anim.state() == QPropertyAnimation.State.Running:
            return
        self.anim = QPropertyAnimation(self.play_button, b"iconSize")
        self.anim.setDuration(300)
        self.anim.setStartValue(QSize(48, 48))
        self.anim.setEndValue(QSize(64, 64))
        self.anim.setEasingCurve(QEasingCurve.Type.OutBounce)
        self.anim.start()

    def set_track_text(self, text):
        metrics = QFontMetrics(self.track_info.font())
        elided = metrics.elidedText(text, Qt.TextElideMode.ElideRight, self.track_info.width())
        self.track_info.setText(elided)