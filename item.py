import random
from player import carregar_sprite, encontrar_arquivo_imagem


class EsferaDragao:
    def __init__(self, settings, indice_esfera: int):
        self.settings = settings
        
        # Pega a esfera da vez (índice 0 a 6) com fallback para esfera.png
        if 0 <= indice_esfera < len(settings.IMGS_ESFERAS):
            caminho = settings.IMGS_ESFERAS[indice_esfera]
            if not encontrar_arquivo_imagem(caminho):
                caminho = settings.IMG_ESFERA_FALLBACK
        else:
            caminho = settings.IMG_ESFERA_FALLBACK

        self.image = carregar_sprite(caminho, (34, 34), (255, 190, 0))
        # Chão (correndo), meia altura (pulo curto) ou alta (pulo segurando)
        altura_y = random.choice(
            [settings.CHAO_Y - 36, settings.CHAO_Y - 100, settings.CHAO_Y - 150]
        )
        self.rect = self.image.get_rect(center=(settings.LARGURA + 30, altura_y))

    def update(self):
        self.rect.x -= int(self.settings.velocidade_jogo)

    def fora_da_tela(self):
        return self.rect.right < 0

    def desenhar(self, tela):
        tela.blit(self.image, self.rect)