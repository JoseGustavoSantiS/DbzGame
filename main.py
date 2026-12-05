import os
import sys
import pygame
from settings import Settings
from player import Goku, encontrar_arquivo_imagem
from obstacle import Obstaculo
from item import EsferaDragao
from boss import Boss
from interface import Botao, HUD
from kamehameha import Kamehameha


class Jogo:
    def __init__(self):
        pygame.init()
        self.settings = Settings()
        self.tela_cheia = True
        self._aplicar_modo_tela()
        pygame.display.set_caption(self.settings.TITULO)
        self.relogio = pygame.time.Clock()

        # Áudio
        pygame.mixer.init()
        self.som_pulo = self._carregar_som(self.settings.SOM_PULO, 0.7)
        self.som_coletar = self._carregar_som(self.settings.SOM_COLETAR, 0.7)
        self.som_dano = self._carregar_som(self.settings.SOM_DANO, 0.7)
        self.som_kamehameha = self._carregar_som(self.settings.SOM_KAMEHAMEHA, 0.75)

        arquivo_musica = self._encontrar_som(self.settings.SOM_MUSICA)
        if arquivo_musica:
            pygame.mixer.music.load(arquivo_musica)
            pygame.mixer.music.set_volume(0.35)
            pygame.mixer.music.play(-1)
        else:
            print(f"[AVISO] Música não encontrada: {self.settings.SOM_MUSICA}")

        # Carrega os 3 planos de fundo em loop espelhado (sem corte seco)
        self.fundos: list[pygame.Surface] = []
        for caminho in self.settings.IMGS_FUNDO:
            arquivo = encontrar_arquivo_imagem(caminho)
            if arquivo:
                img = pygame.image.load(arquivo).convert()
                img = pygame.transform.scale(
                    img, (self.settings.LARGURA, self.settings.ALTURA)
                )
            else:
                print(f"[AVISO] Fundo não encontrado: {caminho}")
                img = pygame.Surface((self.settings.LARGURA, self.settings.ALTURA))
                img.fill((70, 130, 180))

            img_espelhada = pygame.transform.flip(img, True, False)
            fundo_loop = pygame.Surface(
                (self.settings.LARGURA * 2, self.settings.ALTURA)
            )
            fundo_loop.blit(img, (0, 0))
            fundo_loop.blit(img_espelhada, (self.settings.LARGURA, 0))
            self.fundos.append(fundo_loop)
        self.bg_x = 0.0

        # Entidades e efeitos
        self.goku = Goku(self.settings)
        self.obstaculos: list[Obstaculo] = []
        self.esferas: list[EsferaDragao] = []
        self.boss: Boss | None = None
        self.kamehameha = Kamehameha()

        # Interface
        self.hud = HUD(self.settings)
        centro_botao = (self.settings.LARGURA // 2, 295)
        self.botao_play = Botao("INICIAR", centro_botao)
        self.botao_restart = Botao("JOGAR NOVAMENTE", centro_botao, largura=270)

        # Timers personalizados
        self.OBSTACULO_EVENT = pygame.USEREVENT + 1
        self.ESFERA_EVENT = pygame.USEREVENT + 2

        # Máquina de Estados:
        # MENU -> INSTRUCOES -> CONTAGEM -> JOGANDO -> BOSS_ESPERA ->
        # BOSS_CUTSCENE -> TRANSICAO -> CONTAGEM ... -> VITORIA / GAME_OVER
        self.estado = "MENU"
        self.score = 0
        self.tempo_jogado_ms = 0
        self.esferas_coletadas = 0
        self.timer_estado_ms = 0
        self.buffer_pulo_ate = 0
        self.ultimo_obstaculo_ms = 0
        self.esfera_pendente = False

    def _aplicar_modo_tela(self):
        flags = pygame.FULLSCREEN | pygame.SCALED if self.tela_cheia else 0
        self.tela = pygame.display.set_mode(
            (self.settings.LARGURA, self.settings.ALTURA), flags
        )

    def _encontrar_som(self, caminho: str) -> str | None:
        if os.path.exists(caminho):
            return caminho
        base, _ = os.path.splitext(caminho)
        for ext in (".wav", ".mp3", ".ogg"):
            alternativa = base + ext
            if os.path.exists(alternativa):
                return alternativa
        return None

    def _carregar_som(
        self, caminho: str, volume: float = 1.0
    ) -> pygame.mixer.Sound | None:
        arquivo = self._encontrar_som(caminho)
        if arquivo:
            som = pygame.mixer.Sound(arquivo)
            som.set_volume(volume)
            return som
        print(f"[AVISO] Som não encontrado: {caminho}")
        return None

    def _parar_spawns(self):
        pygame.time.set_timer(self.OBSTACULO_EVENT, 0)
        pygame.time.set_timer(self.ESFERA_EVENT, 0)

    def _rolar_fundo(self):
        largura_loop = self.settings.LARGURA * 2
        self.bg_x -= self.settings.velocidade_jogo * 0.4
        if self.bg_x <= -largura_loop:
            self.bg_x += largura_loop

    def _pode_spawnar_esfera(self, agora: int) -> bool:
        intervalo = self.settings.intervalo_obstaculo_ms
        tempo_desde_obs = agora - self.ultimo_obstaculo_ms
        # Só libera a esfera no meio da janela entre dois obstáculos
        if not (intervalo * 0.35 <= tempo_desde_obs <= intervalo * 0.65):
            return False

        spawn_x = self.settings.LARGURA + 30
        for obs in self.obstaculos:
            if (
                abs(obs.rect.centerx - spawn_x)
                < self.settings.DISTANCIA_SEGURA_ESFERA
            ):
                return False
        return True

    def _hitbox_goku(self) -> pygame.Rect:
        rx, ry = self.settings.HITBOX_GOKU_REDUCAO
        hitbox = self.goku.rect.inflate(
            -int(self.goku.rect.width * rx),
            -int(self.goku.rect.height * ry),
        )
        hitbox.bottom = self.goku.rect.bottom - 2
        return hitbox

    def _hitbox_obstaculo(self, obs: Obstaculo) -> pygame.Rect:
        rx, ry = self.settings.HITBOX_OBS_REDUCAO
        hitbox = obs.rect.inflate(
            -int(obs.rect.width * rx),
            -int(obs.rect.height * ry),
        )
        hitbox.bottom = obs.rect.bottom
        return hitbox

    def iniciar_nova_campanha(self):
        if self.som_kamehameha:
            self.som_kamehameha.stop()
        self.settings.resetar_dinamicos()
        self.goku.resetar()
        self.score = 0
        self.tempo_jogado_ms = 0
        self.iniciar_contagem_fase()

    def iniciar_contagem_fase(self):
        self._parar_spawns()
        self.obstaculos.clear()
        self.esferas.clear()
        self.boss = None
        self.esferas_coletadas = 0
        self.buffer_pulo_ate = 0
        self.esfera_pendente = False
        self.bg_x = 0.0
        self.goku.carregar_fase(self.settings.saga_atual)
        self.goku.definir_modo("parado")
        self.estado = "CONTAGEM"
        self.timer_estado_ms = pygame.time.get_ticks()

    def comecar_corrida(self):
        self.goku.definir_modo("correndo")
        self.estado = "JOGANDO"
        self.ultimo_obstaculo_ms = pygame.time.get_ticks()
        self.esfera_pendente = False
        pygame.time.set_timer(
            self.OBSTACULO_EVENT, self.settings.intervalo_obstaculo_ms
        )
        pygame.time.set_timer(self.ESFERA_EVENT, 2500)

    def checar_eventos(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F11:
                    self.tela_cheia = not self.tela_cheia
                    self._aplicar_modo_tela()
                elif event.key == pygame.K_ESCAPE and self.tela_cheia:
                    self.tela_cheia = False
                    self._aplicar_modo_tela()

            if self.estado == "MENU":
                if event.type == pygame.MOUSEBUTTONDOWN and self.botao_play.foi_clicado(
                    event.pos
                ):
                    self.estado = "INSTRUCOES"

            elif self.estado == "INSTRUCOES":
                if event.type == pygame.KEYDOWN and event.key in (
                    pygame.K_RETURN,
                    pygame.K_KP_ENTER,
                ):
                    self.iniciar_nova_campanha()

            elif self.estado in ("GAME_OVER", "VITORIA"):
                if (
                    event.type == pygame.MOUSEBUTTONDOWN
                    and self.botao_restart.foi_clicado(event.pos)
                ):
                    self.iniciar_nova_campanha()

            elif self.estado == "JOGANDO":
                if event.type == pygame.KEYDOWN and event.key in (
                    pygame.K_SPACE,
                    pygame.K_UP,
                ):
                    self.buffer_pulo_ate = (
                        pygame.time.get_ticks() + self.settings.BUFFER_PULO_MS
                    )
                elif event.type == self.OBSTACULO_EVENT:
                    self.obstaculos.append(Obstaculo(self.settings))
                    self.ultimo_obstaculo_ms = pygame.time.get_ticks()
                elif event.type == self.ESFERA_EVENT:
                    self.esfera_pendente = True

    def atualizar(self, dt: int):
        agora = pygame.time.get_ticks()

        if self.estado == "CONTAGEM":
            # 3 (0-1s), 2 (1-2s), 1 (2-3s), VAI! (3-3.6s)
            passado = agora - self.timer_estado_ms
            if passado >= 3600:
                self.comecar_corrida()

        elif self.estado == "JOGANDO":
            self._rolar_fundo()

            teclas = pygame.key.get_pressed()
            segurando_pulo = bool(teclas[pygame.K_SPACE] or teclas[pygame.K_UP])
            self.goku.update(segurando_pulo)

            # Executa pulo imediato ou guardado no buffer ao pousar
            if agora <= self.buffer_pulo_ate and self.goku.pular():
                self.buffer_pulo_ate = 0
                if self.som_pulo:
                    self.som_pulo.play()

            # Spawna a esfera pendente assim que houver espaço seguro longe dos obstáculos
            if self.esfera_pendente and self._pode_spawnar_esfera(agora):
                self.esferas.append(EsferaDragao(self.settings, self.esferas_coletadas))
                self.esfera_pendente = False

            for obs in self.obstaculos:
                obs.update()
            self.obstaculos = [o for o in self.obstaculos if not o.fora_da_tela()]

            for esf in self.esferas:
                esf.update()
            self.esferas = [e for e in self.esferas if not e.fora_da_tela()]

            # Score contínuo por tempo jogado
            self.tempo_jogado_ms += dt
            if self.tempo_jogado_ms >= 100:
                self.score += self.tempo_jogado_ms // 100
                self.tempo_jogado_ms %= 100

            # Colisão com obstáculos (usando hitboxes calibradas)
            hitbox_goku = self._hitbox_goku()
            for obs in self.obstaculos[:]:
                if hitbox_goku.colliderect(self._hitbox_obstaculo(obs)):
                    self.obstaculos.remove(obs)
                    if self.goku.levar_dano() and self.som_dano:
                        self.som_dano.play()
                    if self.goku.vidas <= 0:
                        self._parar_spawns()
                        self.estado = "GAME_OVER"
                        return

            # Colisão com Esferas do Dragão (área generosa para facilitar coleta)
            for esf in self.esferas[:]:
                if self.goku.rect.colliderect(esf.rect.inflate(6, 6)):
                    self.esferas.remove(esf)
                    self.esferas_coletadas += 1
                    self.score += 50
                    if self.som_coletar:
                        self.som_coletar.play()

                    if self.esferas_coletadas >= self.settings.ESFERAS_POR_FASE:
                        self._parar_spawns()
                        self.esferas.clear()
                        self.esfera_pendente = False
                        self.estado = "BOSS_ESPERA"
                        self.timer_estado_ms = agora
                        return

        elif self.estado == "BOSS_ESPERA":
            # 2 segundos sem nascer obstáculos, deixando os da tela saírem
            self._rolar_fundo()
            self.goku.update(False)
            for obs in self.obstaculos:
                obs.update()
            self.obstaculos = [o for o in self.obstaculos if not o.fora_da_tela()]

            if agora - self.timer_estado_ms >= 2000:
                self.obstaculos.clear()
                self.goku.definir_modo("kamehameha")
                self.boss = Boss(self.settings, self.settings.saga_atual)
                self.estado = "BOSS_CUTSCENE"
                self.timer_estado_ms = agora
                if self.som_kamehameha:
                    self.som_kamehameha.play()

        elif self.estado == "BOSS_CUTSCENE":
            passado = agora - self.timer_estado_ms
            if self.boss:
                if passado < 1200:
                    self.boss.atualizar_entrada()
                elif passado < 2700:
                    self.boss.receber_kamehameha()
                elif passado < 3400:
                    self.boss.derrotar()
                else:
                    if self.som_kamehameha:
                        self.som_kamehameha.fadeout(200)
                    self.score += 200
                    if self.settings.avancar_saga():
                        self.goku.definir_modo("parado")
                        self.estado = "TRANSICAO"
                        self.timer_estado_ms = agora
                    else:
                        self.estado = "VITORIA"

        elif self.estado == "TRANSICAO":
            if agora - self.timer_estado_ms >= 2200:
                self.iniciar_contagem_fase()

    def desenhar(self):
        bg_atual = self.fundos[self.settings.saga_atual]
        largura_loop = bg_atual.get_width()
        x = int(self.bg_x)
        self.tela.blit(bg_atual, (x, 0))
        self.tela.blit(bg_atual, (x + largura_loop, 0))

        for obs in self.obstaculos:
            obs.desenhar(self.tela)
        for esf in self.esferas:
            esf.desenhar(self.tela)

        if self.boss and self.estado == "BOSS_CUTSCENE":
            self.boss.desenhar(self.tela)

        if self.estado != "TRANSICAO":
            self.goku.desenhar(self.tela)

        if self.settings.MOSTRAR_HITBOX and self.estado in ("JOGANDO", "BOSS_ESPERA"):
            pygame.draw.rect(self.tela, (0, 255, 0), self._hitbox_goku(), 2)
            for obs in self.obstaculos:
                pygame.draw.rect(
                    self.tela, (255, 60, 60), self._hitbox_obstaculo(obs), 2
                )

        if self.estado == "BOSS_CUTSCENE":
            self.kamehameha.desenhar(
                self.tela,
                self.goku,
                self.boss,
                pygame.time.get_ticks() - self.timer_estado_ms,
            )

        if self.estado in ("JOGANDO", "BOSS_ESPERA", "BOSS_CUTSCENE"):
            self.hud.desenhar_hud(
                self.tela, self.score, self.esferas_coletadas, self.goku.vidas
            )
        elif self.estado == "MENU":
            self.hud.desenhar_menu(self.tela, self.botao_play)
        elif self.estado == "INSTRUCOES":
            self.hud.desenhar_instrucoes(self.tela)
        elif self.estado == "CONTAGEM":
            passado = pygame.time.get_ticks() - self.timer_estado_ms
            if passado < 1000:
                etapa = 3
            elif passado < 2000:
                etapa = 2
            elif passado < 3000:
                etapa = 1
            else:
                etapa = 0
            self.hud.desenhar_contagem(self.tela, etapa)
        elif self.estado == "TRANSICAO":
            self.hud.desenhar_transicao_fase(
                self.tela, self.settings.numero_fase, self.settings.nome_saga_atual
            )
        elif self.estado == "VITORIA":
            self.hud.desenhar_vitoria(self.tela, self.score, self.botao_restart)
        elif self.estado == "GAME_OVER":
            self.hud.desenhar_game_over(self.tela, self.score, self.botao_restart)

        pygame.display.flip()

    def executar(self):
        while True:
            dt = self.relogio.tick(self.settings.FPS)
            self.checar_eventos()
            self.atualizar(dt)
            self.desenhar()


if __name__ == "__main__":
    Jogo().executar()