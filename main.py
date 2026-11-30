import sys
import pygame
from settings import Settings
from player import Goku
from obstacle import Obstaculo
from item import EsferaDragao
from interface import Botao, HUD


class Jogo:
    def __init__(self):
        pygame.init()
        self.settings = Settings()
        self.tela = pygame.display.set_mode(
            (self.settings.LARGURA, self.settings.ALTURA)
        )
        pygame.display.set_caption(self.settings.TITULO)
        self.relogio = pygame.time.Clock()

        # Carrega os 3 planos de fundo (1 por nível)
        self.fundos = []
        for caminho in self.settings.IMGS_FUNDO:
            try:
                img = pygame.image.load(caminho).convert()
                img = pygame.transform.scale(
                    img, (self.settings.LARGURA, self.settings.ALTURA)
                )
            except (FileNotFoundError, pygame.error):
                img = pygame.Surface((self.settings.LARGURA, self.settings.ALTURA))
                img.fill((70, 130, 180))
            self.fundos.append(img)
        self.bg_x = 0.0

        # Entidades
        self.goku = Goku(self.settings)
        self.obstaculos = []
        self.esferas = []
        self.kamehamehas = []

        # Interface
        self.hud = HUD(self.settings)
        centro_botao = (self.settings.LARGURA // 2, 285)
        self.botao_play = Botao("INICIAR", centro_botao)
        self.botao_restart = Botao("JOGAR NOVAMENTE", centro_botao, largura=270)

        # Timers personalizados
        self.OBSTACULO_EVENT = pygame.USEREVENT + 1
        self.ESFERA_EVENT = pygame.USEREVENT + 2

        # Estado inicial
        self.estado = "MENU"  # MENU, JOGANDO, GAME_OVER
        self.score = 0
        self.esferas_coletadas = 0
        self.ultimo_tick_score = 0

    def iniciar_partida(self):
        self.settings.resetar_dinamicos()
        self.goku.resetar()
        self.obstaculos.clear()
        self.esferas.clear()
        self.kamehamehas.clear()
        self.score = 0
        self.esferas_coletadas = 0
        self.ultimo_tick_score = pygame.time.get_ticks()
        self.estado = "JOGANDO"

        pygame.time.set_timer(
            self.OBSTACULO_EVENT, self.settings.intervalo_obstaculo_ms
        )
        pygame.time.set_timer(self.ESFERA_EVENT, 2600)

    def checar_eventos(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if self.estado == "MENU":
                if event.type == pygame.MOUSEBUTTONDOWN and self.botao_play.foi_clicado(
                    event.pos
                ):
                    self.iniciar_partida()

            elif self.estado == "GAME_OVER":
                if (
                    event.type == pygame.MOUSEBUTTONDOWN
                    and self.botao_restart.foi_clicado(event.pos)
                ):
                    self.iniciar_partida()

            elif self.estado == "JOGANDO":
                if event.type == pygame.KEYDOWN and event.key in (
                    pygame.K_SPACE,
                    pygame.K_UP,
                ):
                    self.goku.pular()
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_k:
                    kame = self.goku.atirar()
                    if kame:
                        self.kamehamehas.append(kame)
                elif event.type == self.OBSTACULO_EVENT:
                    self.obstaculos.append(Obstaculo(self.settings))
                elif event.type == self.ESFERA_EVENT:
                    self.esferas.append(EsferaDragao(self.settings))

    def atualizar_jogo(self):
        self.bg_x -= self.settings.velocidade_jogo * 0.4
        if self.bg_x <= -self.settings.LARGURA:
            self.bg_x = 0.0

        self.goku.update()

        for obs in self.obstaculos:
            obs.update()
        self.obstaculos = [obs for obs in self.obstaculos if not obs.fora_da_tela()]

        for esf in self.esferas:
            esf.update()
        self.esferas = [esf for esf in self.esferas if not esf.fora_da_tela()]

        for kame in self.kamehamehas:
            kame.update()
        self.kamehamehas = [k for k in self.kamehamehas if not k.fora_da_tela()]

        agora = pygame.time.get_ticks()
        if agora - self.ultimo_tick_score >= 100:
            self.score += 1
            self.ultimo_tick_score = agora

        # Colisão Kamehameha x obstáculo
        for kame in self.kamehamehas[:]:
            for obs in self.obstaculos[:]:
                if kame.rect.colliderect(obs.rect):
                    self.kamehamehas.remove(kame)
                    self.obstaculos.remove(obs)
                    self.score += self.settings.PONTOS_INIMIGO_KAME
                    break

        # Colisão com obstáculos
        for obs in self.obstaculos[:]:
            if self.goku.rect.colliderect(obs.rect):
                self.obstaculos.remove(obs)
                self.goku.levar_dano()
                if self.goku.vidas <= 0:
                    self.estado = "GAME_OVER"

        # Colisão com Esferas do Dragão
        for esf in self.esferas[:]:
            if self.goku.rect.colliderect(esf.rect):
                self.esferas.remove(esf)
                self.esferas_coletadas += 1
                self.score += 50
                if self.esferas_coletadas >= 7:
                    self.esferas_coletadas = 0
                    self.settings.avancar_saga()
                    pygame.time.set_timer(
                        self.OBSTACULO_EVENT, self.settings.intervalo_obstaculo_ms
                    )

    def desenhar(self):
        bg_atual = self.fundos[self.settings.saga_atual]
        self.tela.blit(bg_atual, (int(self.bg_x), 0))
        self.tela.blit(bg_atual, (int(self.bg_x) + self.settings.LARGURA, 0))

        for obs in self.obstaculos:
            obs.desenhar(self.tela)
        for esf in self.esferas:
            esf.desenhar(self.tela)
        for kame in self.kamehamehas:
            kame.desenhar(self.tela)
        self.goku.desenhar(self.tela)

        if self.estado == "JOGANDO":
            self.hud.desenhar_hud(
                self.tela, self.score, self.esferas_coletadas, self.goku.vidas, self.goku.ki
            )
        elif self.estado == "MENU":
            self.hud.desenhar_menu(self.tela, self.botao_play)
        elif self.estado == "GAME_OVER":
            self.hud.desenhar_game_over(self.tela, self.score, self.botao_restart)

        pygame.display.flip()

    def executar(self):
        while True:
            self.checar_eventos()
            if self.estado == "JOGANDO":
                self.atualizar_jogo()
            self.desenhar()
            self.relogio.tick(self.settings.FPS)


if __name__ == "__main__":
    Jogo().executar()