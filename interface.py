import pygame


class Botao:
    def __init__(self, texto, centro, largura=220, altura=55, cor=(230, 110, 20)):
        self.rect = pygame.Rect(0, 0, largura, altura)
        self.rect.center = centro
        self.cor = cor
        self.fonte = pygame.font.SysFont(None, 36)
        self.texto_surf = self.fonte.render(texto, True, (255, 255, 255))
        self.texto_rect = self.texto_surf.get_rect(center=self.rect.center)

    def desenhar(self, tela):
        pygame.draw.rect(tela, self.cor, self.rect, border_radius=10)
        pygame.draw.rect(tela, (255, 255, 255), self.rect, 2, border_radius=10)
        tela.blit(self.texto_surf, self.texto_rect)

    def foi_clicado(self, pos_mouse):
        return self.rect.collidepoint(pos_mouse)


class HUD:
    def __init__(self, settings):
        self.settings = settings
        self.fonte_gigante = pygame.font.SysFont(None, 110)
        self.fonte_titulo = pygame.font.SysFont(None, 62)
        self.fonte_sub = pygame.font.SysFont(None, 36)
        self.fonte_hud = pygame.font.SysFont(None, 28)

    def desenhar_hud(self, tela, score, esferas, vidas):
        barra = pygame.Surface((self.settings.LARGURA, 45), pygame.SRCALPHA)
        barra.fill((0, 0, 0, 150))
        tela.blit(barra, (0, 0))

        txt_score = self.fonte_hud.render(f"Score: {score}", True, (255, 255, 255))
        txt_esferas = self.fonte_hud.render(
            f"Esferas: {esferas}/{self.settings.ESFERAS_POR_FASE}",
            True,
            (255, 210, 50),
        )
        txt_saga = self.fonte_hud.render(
            self.settings.nome_saga_atual, True, (130, 220, 255)
        )
        txt_vidas = self.fonte_hud.render(f"Vidas: {vidas}", True, (255, 90, 90))

        tela.blit(txt_score, (20, 12))
        tela.blit(txt_esferas, (185, 12))
        tela.blit(txt_saga, (370, 12))
        tela.blit(txt_vidas, (780, 12))

    def desenhar_menu(self, tela, botao_play):
        overlay = pygame.Surface(
            (self.settings.LARGURA, self.settings.ALTURA), pygame.SRCALPHA
        )
        overlay.fill((0, 0, 0, 150))
        tela.blit(overlay, (0, 0))

        titulo = self.fonte_titulo.render("DRAGON BALL RUNNER", True, (255, 190, 30))
        sub = self.fonte_hud.render(
            "Colete as 7 Esferas do Dragão e avance pelas sagas!",
            True,
            (235, 235, 235),
        )
        tela.blit(titulo, titulo.get_rect(center=(self.settings.LARGURA // 2, 130)))
        tela.blit(sub, sub.get_rect(center=(self.settings.LARGURA // 2, 185)))
        botao_play.desenhar(tela)

    def desenhar_instrucoes(self, tela):
        overlay = pygame.Surface(
            (self.settings.LARGURA, self.settings.ALTURA), pygame.SRCALPHA
        )
        overlay.fill((0, 0, 0, 185))
        tela.blit(overlay, (0, 0))

        cx = self.settings.LARGURA // 2
        caixa = pygame.Rect(0, 0, 680, 310)
        caixa.center = (cx, self.settings.ALTURA // 2)
        pygame.draw.rect(tela, (25, 30, 55), caixa, border_radius=14)
        pygame.draw.rect(tela, (255, 180, 30), caixa, 3, border_radius=14)

        titulo = self.fonte_titulo.render("COMO JOGAR", True, (255, 195, 40))
        tela.blit(titulo, titulo.get_rect(center=(cx, caixa.top + 48)))

        linhas = [
            "• Pular: pressione ESPAÇO ou SETA PARA CIMA",
            "• Objetivo: desvie dos inimigos e colete 7 Esferas do Dragão",
            "• Ao pegar as 7 esferas, Goku derrota o Boss com um Kamehameha!",
            "• Você tem 3 vidas para completar todas as 3 fases.",
        ]
        for i, linha in enumerate(linhas):
            txt = self.fonte_hud.render(linha, True, (240, 240, 240))
            tela.blit(txt, (caixa.left + 40, caixa.top + 100 + i * 36))

        # Texto piscando de ENTER
        if (pygame.time.get_ticks() // 450) % 2 == 0:
            enter = self.fonte_sub.render(
                "Pressione ENTER para começar!", True, (255, 220, 70)
            )
            tela.blit(enter, enter.get_rect(center=(cx, caixa.bottom - 35)))

    def desenhar_contagem(self, tela, etapa):
        """
        etapa: 3, 2, 1 ou 0 ("VAI!")
        Estilo semáforo Mario Kart com 3 Esferas de Ki estilo Dragon Ball.
        """
        cx = self.settings.LARGURA // 2

        # Nome da fase no topo
        faixa = pygame.Surface((self.settings.LARGURA, 52), pygame.SRCALPHA)
        faixa.fill((0, 0, 0, 140))
        tela.blit(faixa, (0, 0))
        nome = self.fonte_sub.render(
            self.settings.nome_saga_atual.upper(), True, (255, 210, 60)
        )
        tela.blit(nome, nome.get_rect(center=(cx, 26)))

        # Semáforo de 3 Esferas do Dragão
        acesas = 4 - etapa if etapa > 0 else 3
        posicoes_x = [cx - 70, cx, cx + 70]
        for i, x in enumerate(posicoes_x):
            if etapa == 0:
                cor_aura = (80, 220, 255)
                cor_miolo = (220, 250, 255)
            elif i < acesas:
                cor_aura = (255, 140, 0)
                cor_miolo = (255, 215, 40)
            else:
                cor_aura = (70, 70, 80)
                cor_miolo = (40, 40, 48)

            pygame.draw.circle(tela, cor_aura, (x, 110), 24)
            pygame.draw.circle(tela, cor_miolo, (x, 110), 18)
            pygame.draw.circle(tela, (255, 255, 255), (x, 110), 24, 2)

        # Número gigante com contorno preto
        texto = "VAI!" if etapa == 0 else str(etapa)
        cor_texto = (80, 230, 255) if etapa == 0 else (255, 200, 30)

        sombra = self.fonte_gigante.render(texto, True, (0, 0, 0))
        principal = self.fonte_gigante.render(texto, True, cor_texto)
        pos_centro = (cx, 210)
        tela.blit(sombra, sombra.get_rect(center=(pos_centro[0] + 4, pos_centro[1] + 4)))
        tela.blit(principal, principal.get_rect(center=pos_centro))

    def desenhar_transicao_fase(self, tela, numero_fase, nome_saga):
        overlay = pygame.Surface(
            (self.settings.LARGURA, self.settings.ALTURA), pygame.SRCALPHA
        )
        overlay.fill((0, 0, 0, 200))
        tela.blit(overlay, (0, 0))

        cx = self.settings.LARGURA // 2
        cy = self.settings.ALTURA // 2

        txt_ok = self.fonte_sub.render("BOSS DERROTADO!", True, (100, 230, 255))
        txt_fase = self.fonte_titulo.render(f"FASE {numero_fase}", True, (255, 200, 40))
        txt_saga = self.fonte_sub.render(nome_saga, True, (240, 240, 240))

        tela.blit(txt_ok, txt_ok.get_rect(center=(cx, cy - 65)))
        tela.blit(txt_fase, txt_fase.get_rect(center=(cx, cy)))
        tela.blit(txt_saga, txt_saga.get_rect(center=(cx, cy + 55)))

    def desenhar_vitoria(self, tela, score, botao_restart):
        overlay = pygame.Surface(
            (self.settings.LARGURA, self.settings.ALTURA), pygame.SRCALPHA
        )
        overlay.fill((0, 0, 0, 195))
        tela.blit(overlay, (0, 0))

        cx = self.settings.LARGURA // 2
        titulo = self.fonte_titulo.render("PARABÉNS!", True, (255, 215, 50))
        sub = self.fonte_sub.render(
            "Você completou todas as sagas de Dragon Ball!", True, (130, 230, 255)
        )
        pontos = self.fonte_sub.render(
            f"Seu Score Final: {score}", True, (255, 255, 255)
        )

        tela.blit(titulo, titulo.get_rect(center=(cx, 110)))
        tela.blit(sub, sub.get_rect(center=(cx, 165)))
        tela.blit(pontos, pontos.get_rect(center=(cx, 215)))
        botao_restart.desenhar(tela)

    def desenhar_game_over(self, tela, score, botao_restart):
        overlay = pygame.Surface(
            (self.settings.LARGURA, self.settings.ALTURA), pygame.SRCALPHA
        )
        overlay.fill((0, 0, 0, 180))
        tela.blit(overlay, (0, 0))

        cx = self.settings.LARGURA // 2
        titulo = self.fonte_titulo.render("GAME OVER", True, (255, 70, 70))
        pontos = self.fonte_hud.render(
            f"Pontuação Final: {score} | {self.settings.nome_saga_atual}",
            True,
            (255, 255, 255),
        )
        tela.blit(titulo, titulo.get_rect(center=(cx, 130)))
        tela.blit(pontos, pontos.get_rect(center=(cx, 190)))
        botao_restart.desenhar(tela)