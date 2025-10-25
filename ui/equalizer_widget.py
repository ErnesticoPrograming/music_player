from PyQt6.QtWidgets import QWidget, QHBoxLayout, QFrame
from PyQt6.QtCore import QTimer
import random

class EqualizerWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedSize(120, 80)
        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.bars = []

        for _ in range(12):
            bar = QFrame()
            bar.setFixedWidth(8)
            bar.setStyleSheet("background-color: #FF00AA; border-radius: 4px;")
            self.layout.addWidget(bar)
            self.bars.append(bar)

        self.timer = QTimer()
        self.timer.timeout.connect(self.animate_bars)
        self.timer.start(100)

    def animate_bars(self):
        for bar in self.bars:
            height = random.randint(10, 80)
            bar.setFixedHeight(height)