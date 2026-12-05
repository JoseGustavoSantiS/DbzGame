import os
import pygame


def encontrar_arquivo_imagem(caminho: str) -> str | None:
    base, _ = os.path.splitext(caminho)
    for ext in (".png", ".jpg", ".jpeg"):
        arquivo = base + ext
        if os.path.exists(arquivo):
            return arquivo
    return None


def carregar_sprite(
    caminho: str, tamanho: tuple[int, int], cor_fallback: tuple[int, int, int]
) -> pygame.Surface:
    arquivo = encontrar_arquivo_imagem(caminho)
    if arquivo:
        img = pygame.image.load(arquivo).convert_alpha()
        return pygame.transform.scale(img, tamanho)

    print(f"[AVISO] Imagem não encontrada: {caminho}")
    surf = pygame.Surface(tamanho, pygame.SRCALPHA)
    surf.fill(cor_fallback)
    return surf


def carregar_sprite_proporcional(
    caminho: str, altura_alvo: int, cor_fallback: tuple[int, int, int]
) -> pygame.Surface:
    arquivo = encontrar_arquivo_imagem(caminho)
    if arquivo:
        img = pygame.image.load(arquivo).convert_alpha()
        bbox = img.get_bounding_rect()
        if bbox.width > 0 and bbox.height > 0:
            img = img.subsurface(bbox).copy()

        # Mantém a proporção baseada na altura
        proporcao = altura_alvo / img.get_height()
        largura_alvo = max(1, int(img.get_width() * proporcao))
        img_redimensionada = pygame.transform.scale(img, (largura_alvo, altura_alvo))

        # Garante largura mínima sem cortar sprites mais largos (aura / Kamehameha)
        tamanho_caixa = max(largura_alvo, int(altura_alvo * 0.9))
        superficie_padrao = pygame.Surface((tamanho_caixa, altura_alvo), pygame.SRCALPHA)

        offset_x = (tamanho_caixa - largura_alvo) // 2
        superficie_padrao.blit(img_redimensionada, (offset_x, 0))
        return superficie_padrao

    print(f"[AVISO] Imagem não encontrada: {caminho}")
    surf = pygame.Surface((int(altura_alvo * 0.85), altura_alvo), pygame.SRCALPHA)
    surf.fill(cor_fallback)
    return surf


class Goku:
    def __init__(self, settings):
        self.settings = settings
        self.pos_x = 120

        altura_inicial = settings.ALTURAS_GOKU_POR_FASE[0]
        placeholder = pygame.Surface((altura_inicial, altura_inicial), pygame.SRCALPHA)
        self.frames_walk: list[pygame.Surface] = []
        self.frame_jump: pygame.Surface = placeholder
        self.frame_parado: pygame.Surface = placeholder
        self.frame_kamehameha: pygame.Surface = placeholder
        self.image: pygame.Surface = placeholder

        self.frame_index = 0
        self.proximo_frame_ms = 0
        self.modo = "parado"  # "parado", "correndo", "kamehameha"

        self.carregar_fase(0)
        self.image = self.frame_parado
        self.rect = self.image.get_rect(midbottom=(self.pos_x, settings.CHAO_Y))

        self.vel_y = 0.0
        self.no_chao = True
        self._vidas = settings.VIDAS_INICIAIS
        self.invencivel_ate = 0

    @property
    def vidas(self):
        return self._vidas

    @vidas.setter
    def vidas(self, valor):
        self._vidas = max(0, valor)

    def _tem_sprite_fase(self, cfg):
        return bool(
            encontrar_arquivo_imagem(cfg["parado"])
            or encontrar_arquivo_imagem(cfg["walk"][0])
        )

    def carregar_fase(self, indice_fase: int):
        cfg = self.settings.IMGS_GOKU_POR_FASE[indice_fase]
        if not self._tem_sprite_fase(cfg):
            cfg = self.settings.IMGS_GOKU_POR_FASE[0]
        if not self._tem_sprite_fase(cfg):
            cfg = self.settings.IMG_GOKU_FALLBACK

        altura = self.settings.ALTURAS_GOKU_POR_FASE[indice_fase]

        self.frames_walk = [
            carregar_sprite_proporcional(c, altura, (255, 140, 0))
            for c in cfg["walk"]
            if encontrar_arquivo_imagem(c)
        ]
        if not self.frames_walk:
            self.frames_walk = [
                carregar_sprite_proporcional(cfg["walk"][0], altura, (255, 140, 0))
            ]

        self.frame_jump = carregar_sprite_proporcional(
            cfg["jump"], altura, (255, 200, 0)
        )
        self.frame_parado = carregar_sprite_proporcional(
            cfg["parado"], altura, (255, 165, 0)
        )
        self.frame_kamehameha = carregar_sprite_proporcional(
            cfg["kamehameha"], altura, (80, 190, 255)
        )
        self.frame_index = 0

        if hasattr(self, "rect"):
            if self.modo == "parado":
                self.image = self.frame_parado
            elif self.modo == "kamehameha":
                self.image = self.frame_kamehameha
            else:
                self.image = self.frames_walk[0]
            self.rect = self.image.get_rect(
                midbottom=(self.pos_x, self.settings.CHAO_Y)
            )

    def definir_modo(self, modo: str):
        self.modo = modo
        if modo == "parado":
            self.vel_y = 0.0
            self.no_chao = True
            self.image = self.frame_parado
            self.image.set_alpha(255)
            self.rect = self.image.get_rect(
                midbottom=(self.pos_x, self.settings.CHAO_Y)
            )
        elif modo == "kamehameha":
            self.vel_y = 0.0
            self.no_chao = True
            self.image = self.frame_kamehameha
            self.image.set_alpha(255)
            self.rect = self.image.get_rect(
                midbottom=(self.pos_x, self.settings.CHAO_Y)
            )

    def pular(self):
        if self.no_chao and self.modo == "correndo":
            self.vel_y = self.settings.FORCA_PULO
            self.no_chao = False
            return True
        return False

    def levar_dano(self):
        agora = pygame.time.get_ticks()
        if agora >= self.invencivel_ate:
            self.vidas -= 1
            self.invencivel_ate = agora + self.settings.TEMPO_INVENCIVEL_MS
            return True
        return False

    def resetar(self):
        self.vidas = self.settings.VIDAS_INICIAIS
        self.invencivel_ate = 0
        self.carregar_fase(0)
        self.definir_modo("parado")

    def _animar(self):
        bottom_atual = self.rect.bottom

        if self.modo == "parado":
            self.image = self.frame_parado
            self.rect = self.image.get_rect(midbottom=(self.pos_x, bottom_atual))
            return
        if self.modo == "kamehameha":
            self.image = self.frame_kamehameha
            self.rect = self.image.get_rect(midbottom=(self.pos_x, bottom_atual))
            return

        agora = pygame.time.get_ticks()
        if not self.no_chao:
            nova_img = self.frame_jump
        else:
            if agora >= self.proximo_frame_ms:
                self.frame_index = (self.frame_index + 1) % len(self.frames_walk)
                self.proximo_frame_ms = agora + 100
            nova_img = self.frames_walk[self.frame_index]

        if agora < self.invencivel_ate and (agora // 100) % 2 == 0:
            self.image = nova_img.copy()
            self.image.set_alpha(120)
        else:
            self.image = nova_img
            self.image.set_alpha(255)

        self.rect = self.image.get_rect(midbottom=(self.pos_x, bottom_atual))

    def update(self, segurando_pulo: bool = False):
        if self.modo == "correndo":
            if self.vel_y < 0:
                gravidade = (
                    self.settings.GRAVIDADE
                    if segurando_pulo
                    else self.settings.GRAVIDADE_PULO_CURTO
                )
            else:
                gravidade = self.settings.GRAVIDADE_QUEDA

            self.vel_y += gravidade
            self.rect.y += int(self.vel_y)

            if self.rect.bottom >= self.settings.CHAO_Y:
                self.rect.bottom = self.settings.CHAO_Y
                self.vel_y = 0.0
                self.no_chao = True

        self._animar()

    def desenhar(self, tela):
        tela.blit(self.image, self.rect)