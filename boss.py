import random
import pygame
from player import carregar_sprite


class Boss:
    def __init__(self, settings, indice_fase):
        self.settings = settings
        caminho = settings.IMGS_BOSS[indice_fase]
        self.image = carregar_sprite(caminho, (115, 125), (150, 30, 180))
        # Espelha horizontalmente para o boss encarar o Goku (remova se já salvou virado pra esquerda)
        self.image = pygame.transform.flip(self.image, True, False)

        self.rect = self.image.get_rect(
            midbottom=(settings.LARGURA + 120, settings.CHAO_Y)
        )
        self.alvo_x = settings.LARGURA - 170
        self.derrotado = False
        self.tremendo = False
        self.alpha = 255

    def atualizar_entrada(self):
        if self.rect.centerx > self.alvo_x:
            self.rect.x -= 8
            return False
        return True

    def receber_kamehameha(self):
        self.tremendo = True

    def derrotar(self):
        self.derrotado = True
        self.tremendo = True
        self.alpha = max(0, self.alpha - 15)

    def desenhar(self, tela):
        if self.alpha <= 0:
            return
        img = self.image.copy()
        img.set_alpha(self.alpha)

        offset_x = random.randint(-6, 6) if self.tremendo else 0
        offset_y = random.randint(-4, 4) if self.tremendo else 0
        tela.blit(img, (self.rect.x + offset_x, self.rect.y + offset_y))