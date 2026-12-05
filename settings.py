import os


class Settings:
    def __init__(self):
        self.BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        self.IMG_DIR = os.path.join(self.BASE_DIR, "assets", "imagens")
        self.SONS_DIR = os.path.join(self.BASE_DIR, "assets", "sons")

        # Resolução lógica fixa (o Pygame escala para tela cheia com pygame.SCALED)
        self.LARGURA = 900
        self.ALTURA = 450
        self.FPS = 60
        self.TITULO = "Dragon Ball: Pixel Runner"

        # Altura do chão (eixo Y) para cada fase:
        # [Fase 1: Terra, Fase 2: Caminho da Serpente, Fase 3: Namekusei]
        self.CHAOS_POR_FASE = [380, 350, 380]

        # Altura do Goku em pixels por fase:
        # [Fase 1: Criança, Fase 2: Saiyajin, Fase 3: Super Saiyajin]
        self.ALTURAS_GOKU_POR_FASE = [84, 94, 94]

        # Física de pulo variável (toque rápido = pulo curto, segurar = pulo alto)
        self.GRAVIDADE = 0.85
        self.GRAVIDADE_PULO_CURTO = 2.6
        self.GRAVIDADE_QUEDA = 1.05
        self.FORCA_PULO = -18.5
        self.BUFFER_PULO_MS = 120
        self.VIDAS_INICIAIS = 3
        self.TEMPO_INVENCIVEL_MS = 1200
        self.ESFERAS_POR_FASE = 7

        # Distância horizontal mínima (em px) entre Esfera do Dragão e Obstáculo
        self.DISTANCIA_SEGURA_ESFERA = 190

        # Redução proporcional das hitboxes (largura, altura) para colisões justas
        self.HITBOX_GOKU_REDUCAO = (0.32, 0.14)
        self.HITBOX_OBS_REDUCAO = (0.30, 0.18)
        self.MOSTRAR_HITBOX = False  # Mude para True para visualizar as hitboxes no teste

        # Fundos (1 por fase)
        self.IMGS_FUNDO = [
            os.path.join(self.IMG_DIR, "bg_nivel1.jpg"),
            os.path.join(self.IMG_DIR, "bg_nivel2.jpg"),
            os.path.join(self.IMG_DIR, "bg_nivel3.jpg"),
        ]

        # Sprites do Goku por fase
        self.IMGS_GOKU_POR_FASE = [
            # Fase 1 - Saga Clássica (Goku Criança)
            {
                "parado": os.path.join(self.IMG_DIR, "goku1_parado.png"),
                "walk": [
                    os.path.join(self.IMG_DIR, f"goku1_walk{i}.png")
                    for i in range(1, 5)
                ],
                "jump": os.path.join(self.IMG_DIR, "goku1_jump.png"),
                "kamehameha": os.path.join(self.IMG_DIR, "goku1_kamehameha.png"),
            },
            # Fase 2 - Saga Saiyajin (Goku Kaioken)
            {
                "parado": os.path.join(self.IMG_DIR, "goku2_parado.png"),
                "walk": [
                    os.path.join(self.IMG_DIR, f"goku2_walk{i}.png")
                    for i in range(1, 5)
                ],
                "jump": os.path.join(self.IMG_DIR, "goku2_jump.png"),
                "kamehameha": os.path.join(self.IMG_DIR, "goku2_kamehameha.png"),
            },
            # Fase 3 - Saga Freeza (Goku Super Saiyajin)
            {
                "parado": os.path.join(self.IMG_DIR, "goku3_parado.png"),
                "walk": [
                    os.path.join(self.IMG_DIR, f"goku3_walk{i}.png")
                    for i in range(1, 5)
                ],
                "jump": os.path.join(self.IMG_DIR, "goku3_jump.png"),
                "kamehameha": os.path.join(self.IMG_DIR, "goku3_kamehameha.png"),
            },
        ]

        # Fallback caso os arquivos da Fase 1 ainda estejam sem número
        self.IMG_GOKU_FALLBACK = {
            "parado": os.path.join(self.IMG_DIR, "goku_parado.png"),
            "walk": [
                os.path.join(self.IMG_DIR, f"goku_walk{i}.png")
                for i in range(1, 5)
            ],
            "jump": os.path.join(self.IMG_DIR, "goku_jump.png"),
            "kamehameha": os.path.join(self.IMG_DIR, "goku_kamehameha.png"),
        }

        # Obstáculos por fase (com fallback para inimigo.png)
        self.IMGS_INIMIGO = [
            os.path.join(self.IMG_DIR, "inimigo_nivel1.png"),
            os.path.join(self.IMG_DIR, "inimigo_nivel2.png"),
            os.path.join(self.IMG_DIR, "inimigo_nivel3.png"),
        ]
        self.IMG_INIMIGO_FALLBACK = os.path.join(self.IMG_DIR, "inimigo.png")

        # Esferas do Dragão (1 a 7 estrelas) e Bosses (1 por fase)
        self.IMGS_ESFERAS = [
            os.path.join(self.IMG_DIR, f"esfera{i}.png") for i in range(1, 8)
        ]
        self.IMG_ESFERA_FALLBACK = os.path.join(self.IMG_DIR, "esfera.png")
        self.IMGS_BOSS = [
            os.path.join(self.IMG_DIR, "boss_nivel1.png"),
            os.path.join(self.IMG_DIR, "boss_nivel2.png"),
            os.path.join(self.IMG_DIR, "boss_nivel3.png"),
        ]

        # Sons
        self.SOM_MUSICA = os.path.join(self.SONS_DIR, "musica.mp3")
        self.SOM_PULO = os.path.join(self.SONS_DIR, "pulo.wav")
        self.SOM_COLETAR = os.path.join(self.SONS_DIR, "coletar.wav")
        self.SOM_DANO = os.path.join(self.SONS_DIR, "dano.wav")
        self.SOM_KAMEHAMEHA = os.path.join(self.SONS_DIR, "kamehameha.wav")

        # Sagas (3 fases)
        self.SAGAS = [
            "Fase 1: Saga Clássica",
            "Fase 2: Saga Saiyajin",
            "Fase 3: Saga Freeza",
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
            self.intervalo_obstaculo_ms = max(900, self.intervalo_obstaculo_ms - 220)
            return True
        return False

    @property
    def CHAO_Y(self):
        return self.CHAOS_POR_FASE[self.saga_atual]

    @property
    def nome_saga_atual(self):
        return self.SAGAS[self.saga_atual]

    @property
    def numero_fase(self):
        return self.saga_atual + 1