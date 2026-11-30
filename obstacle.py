# obstacle.py
from entidade import Entidade

class Obstaculo(Entidade):
    def __init__(self, settings):
        super().__init__(
            settings, settings.IMG_INIMIGO, (48, 54), (200, 40, 40),
            midbottom=(settings.LARGURA + 40, settings.CHAO_Y),
        )