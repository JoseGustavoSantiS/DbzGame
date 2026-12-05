import pygame
from player import encontrar_arquivo_imagem


class Obstaculo:
    def __init__(self, settings):
        self.settings = settings
        caminho = settings.IMGS_INIMIGO[settings.saga_atual]
        if not encontrar_arquivo_imagem(caminho):
            caminho = settings.IMGS_INIMIGO[0]
        if not encontrar_arquivo_imagem(caminho):
            caminho = settings.IMG_INIMIGO_FALLBACK

        altura_alvo = 90  # Aumente (ex: 100) ou diminua (ex: 80) conforme achar melhor
        self.image = self._carregar_proporcional(caminho, altura_alvo)
        self.rect = self.image.get_rect(
            midbottom=(settings.LARGURA + 40, settings.CHAO_Y)
        )

    def _carregar_proporcional(self, caminho: str, altura_alvo: int) -> pygame.Surface:
        arquivo = encontrar_arquivo_imagem(caminho)
        if arquivo:
            img = pygame.image.load(arquivo).convert_alpha()
            bbox = img.get_bounding_rect()
            if bbox.width > 0 and bbox.height > 0:
                img = img.subsurface(bbox).copy()

            proporcao = altura_alvo / img.get_height()
            largura_alvo = max(1, int(img.get_width() * proporcao))
            return pygame.transform.scale(img, (largura_alvo, altura_alvo))

        print(f"[AVISO] Imagem não encontrada: {caminho}")
        surf = pygame.Surface((80, altura_alvo), pygame.SRCALPHA)
        surf.fill((180, 40, 40))
        return surf

    def update(self):
        self.rect.x -= int(self.settings.velocidade_jogo)

    def fora_da_tela(self):
        return self.rect.right < 0

    def desenhar(self, tela):
        tela.blit(self.image, self.rect)