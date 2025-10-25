import pygame

class MusicPlayer:
    def __init__(self):
        pygame.mixer.init()
        self.current_file = None
        self.length = 0

    def play(self, file_path):
        try:
            pygame.mixer.music.load(file_path)
            pygame.mixer.music.play()
            self.current_file = file_path
            self.length = pygame.mixer.Sound(file_path).get_length()
        except Exception as e:
            print(f"Error al reproducir: {e}")
            self.length = 0

    def pause(self):
        pygame.mixer.music.pause()

    def unpause(self):
        pygame.mixer.music.unpause()

    def stop(self):
        pygame.mixer.music.stop()

    def set_volume(self, value):
        pygame.mixer.music.set_volume(value / 100)

    def get_position(self):
        pos_ms = pygame.mixer.music.get_pos()
        return pos_ms / 1000 if pos_ms != -1 else 0