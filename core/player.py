import pygame

class MusicPlayer:
    def __init__(self):
        pygame.mixer.init()
        self.current_file = None
        self.length = 0
        self.paused = False
        self.seek_offset = 0

    def play(self, file_path, start_time=0):
        try:
            pygame.mixer.music.load(file_path)
            pygame.mixer.music.play(start=start_time)
            self.current_file = file_path
            self.length = pygame.mixer.Sound(file_path).get_length()
            self.paused = False
            self.seek_offset = start_time
        except Exception as e:
            print(f"[ERROR] No se pudo reproducir: {file_path}\n{e}")
            self.length = 0
            self.seek_offset = 0
            self.current_file = None
            self.paused = False

    def pause(self):
        try:
            pygame.mixer.music.pause()
            self.paused = True
        except Exception as e:
            print(f"[ERROR] No se pudo pausar:\n{e}")

    def unpause(self):
        try:
            pygame.mixer.music.unpause()
            self.paused = False
        except Exception as e:
            print(f"[ERROR] No se pudo reanudar:\n{e}")

    def stop(self):
        try:
            pygame.mixer.music.stop()
            self.paused = False
            self.seek_offset = 0
        except Exception as e:
            print(f"[ERROR] No se pudo detener:\n{e}")

    def set_volume(self, value):
        try:
            pygame.mixer.music.set_volume(value / 100)
        except Exception as e:
            print(f"[ERROR] No se pudo ajustar el volumen:\n{e}")

    def get_position(self):
        try:
            pos_ms = pygame.mixer.music.get_pos()
            return self.seek_offset + (pos_ms / 1000 if pos_ms != -1 else 0)
        except Exception as e:
            print(f"[ERROR] No se pudo obtener la posición:\n{e}")
            return 0