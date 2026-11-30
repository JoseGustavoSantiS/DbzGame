# item.py
import random
from entidade import Entidade

class EsferaDragao(Entidade):
    def __init__(self, settings):
        altura_y = random.choice([settings.CHAO_Y - 25, settings.CHAO_Y - 125])
        super().__init__(
            settings, settings.IMG_ESFERA, (34, 34), (255, 190, 0),
            midbottom=(settings.LARGURA + 40, altura_y),
        )