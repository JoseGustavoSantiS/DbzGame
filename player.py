import pygame
import pygame
from utils import carregar_sprite
from kamehameha import Kamehameha

class Goku:
    def __init__(self, settings):
        self.settings = settings

        self.frames_walk = [
            carregar_sprite(p, (56, 64), (255, 140, 0))
            for p in settings.IMG_GOKU_WALK
        ]
        self.frame_jump = carregar_sprite(
            settings.IMG_GOKU_JUMP, (56, 64), (255, 200, 0)
        )

        self.frame_index = 0
        self.proximo_frame_ms = 0
        self.image = self.frames_walk[0]
        self.rect = self.image.get_rect(midbottom=(120, settings.CHAO_Y))

        self.vel_y = 0.0
        self.no_chao = True
        self._vidas = settings.VIDAS_INICIAIS
        self.invencivel_ate = 0
        self.ki = float(settings.KI_MAXIMO)

    @property
    def vidas(self):
        return self._vidas

    @vidas.setter
    def vidas(self, valor):
        self._vidas = max(0, valor)

    def pular(self):
        if self.no_chao:
            self.vel_y = self.settings.FORCA_PULO
            self.no_chao = False

    def atirar(self):
        if self.ki < self.settings.KI_CUSTO:
            return None
        self.ki -= self.settings.KI_CUSTO
        return Kamehameha(self.settings, self.rect.midright)

    def levar_dano(self):
        agora = pygame.time.get_ticks()
        if agora >= self.invencivel_ate:
            self.vidas -= 1
            self.invencivel_ate = agora + self.settings.TEMPO_INVENCIVEL_MS
            return True
        return False

    def resetar(self):
        self.vidas = self.settings.VIDAS_INICIAIS
        self.vel_y = 0.0
        self.no_chao = True
        self.invencivel_ate = 0
        self.ki = float(self.settings.KI_MAXIMO)
        self.rect.midbottom = (120, self.settings.CHAO_Y)

    def _animar(self):
        agora = pygame.time.get_ticks()
        if not self.no_chao:
            self.image = self.frame_jump
        else:
            if agora >= self.proximo_frame_ms:
                self.frame_index = (self.frame_index + 1) % len(self.frames_walk)
                self.proximo_frame_ms = agora + 120
            self.image = self.frames_walk[self.frame_index]

        if agora < self.invencivel_ate and (agora // 100) % 2 == 0:
            self.image = self.image.copy()
            self.image.set_alpha(120)
        else:
            self.image.set_alpha(255)

    def update(self):
        self.ki = min(self.settings.KI_MAXIMO, self.ki + self.settings.KI_RECARGA)
        self.vel_y += self.settings.GRAVIDADE
        self.rect.y += int(self.vel_y)

        if self.rect.bottom >= self.settings.CHAO_Y:
            self.rect.bottom = self.settings.CHAO_Y
            self.vel_y = 0.0
            self.no_chao = True

        self._animar()

    def desenhar(self, tela):
        tela.blit(self.image, self.rect)