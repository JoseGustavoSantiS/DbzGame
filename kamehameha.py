from entidade import Entidade

class Kamehameha(Entidade):
    def __init__(self, settings, posicao_saida):
        super().__init__(
            settings, settings.IMG_KAME, (64, 28), (80, 170, 255),
            midleft=posicao_saida,
        )

    def update(self):
        self.rect.x += self.settings.VELOCIDADE_KAME

    def fora_da_tela(self):
        return self.rect.left > self.settings.LARGURA