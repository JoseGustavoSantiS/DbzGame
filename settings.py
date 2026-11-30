import os


class Settings:
    def __init__(self):
        # Pasta base do projeto (evita erro de caminho ao rodar pelo VS Code)
        self.BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        self.IMG_DIR = os.path.join(self.BASE_DIR, "assets", "imagens")
        self.IMG_KAME = os.path.join(self.IMG_DIR, "kamehameha.png")

        # Tela e FPS
        self.LARGURA = 900
        self.ALTURA = 450
        self.FPS = 60
        self.TITULO = "Dragon Ball: Pixel Runner"
        self.CHAO_Y = 380

        # Física do jogador
        self.GRAVIDADE = 0.8
        self.FORCA_PULO = -16.0
        self.VIDAS_INICIAIS = 3
        self.TEMPO_INVENCIVEL_MS = 1200

        # Kamehameha e ki
        self.KI_MAXIMO = 100
        self.KI_CUSTO = 40
        self.KI_RECARGA = 0.25      # por frame: ~15 de ki por segundo a 60 FPS
        self.VELOCIDADE_KAME = 14
        self.PONTOS_INIMIGO_KAME = 20

        # Caminhos relativos dos assets
        self.IMGS_FUNDO = [
            os.path.join(self.IMG_DIR, "bg_nivel1.jpg"),
            os.path.join(self.IMG_DIR, "bg_nivel2.jpg"),
            os.path.join(self.IMG_DIR, "bg_nivel3.jpg"),
        ]
        self.IMG_GOKU_WALK = [
            os.path.join(self.IMG_DIR, "goku_walk1.png"),
            os.path.join(self.IMG_DIR, "goku_walk2.png"),
        ]
        self.IMG_GOKU_JUMP = os.path.join(self.IMG_DIR, "goku_jump.png")
        self.IMG_INIMIGO = os.path.join(self.IMG_DIR, "inimigo.png")
        self.IMG_ESFERA = os.path.join(self.IMG_DIR, "esfera.png")

        # Sagas e dificuldade dinâmica
        self.SAGAS = [
            "Nível 1: Saga Clássica",
            "Nível 2: Saga Red Ribbon",
            "Nível 3: Saga Saiyajin",
        ]
        self.resetar_dinamicos()

    def resetar_dinamicos(self):
        self.velocidade_jogo = 6.0
        self.saga_atual = 0
        self.intervalo_obstaculo_ms = 1600

    def avancar_saga(self):
        if self.saga_atual < len(self.SAGAS) - 1:
            self.saga_atual += 1
        self.velocidade_jogo += 1.5
        self.intervalo_obstaculo_ms = max(800, self.intervalo_obstaculo_ms - 180)

    @property
    def nome_saga_atual(self):
        return self.SAGAS[self.saga_atual]