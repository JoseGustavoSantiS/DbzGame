from utils import carregar_sprite

class Entidade:
    def __init__(self, settings, caminho_img, tamanho, cor_fallback, **posicao):
        self.settings = settings
        self.image = carregar_sprite(caminho_img, tamanho, cor_fallback)
        self.rect = self.image.get_rect(**posicao)

    def update(self):
        self.rect.x -= int(self.settings.velocidade_jogo)

    def fora_da_tela(self):
        return self.rect.right < 0

    def desenhar(self, tela):
        tela.blit(self.image, self.rect)