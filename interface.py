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
        self.fonte_titulo = pygame.font.SysFont(None, 64)
        self.fonte_hud = pygame.font.SysFont(None, 30)

    def desenhar_hud(self, tela, score, esferas, vidas, ki):
        barra = pygame.Surface((self.settings.LARGURA, 45), pygame.SRCALPHA)
        barra.fill((0, 0, 0, 140))
        tela.blit(barra, (0, 0))

        txt_score = self.fonte_hud.render(f"Score: {score}", True, (255, 255, 255))
        txt_esferas = self.fonte_hud.render(f"Esferas: {esferas}/7", True, (255, 210, 50))
        txt_saga = self.fonte_hud.render(
            self.settings.nome_saga_atual, True, (130, 220, 255)
        )
        txt_vidas = self.fonte_hud.render(f"Vidas: {vidas}", True, (255, 80, 80))

        pygame.draw.rect(tela, (40, 40, 40), (640, 14, 100, 16))
        largura = int(100 * ki / self.settings.KI_MAXIMO)
        pygame.draw.rect(tela, (80, 170, 255), (640, 14, largura, 16))
        pygame.draw.rect(tela, (255, 255, 255), (640, 14, 100, 16), 2)

        tela.blit(txt_score, (20, 12))
        tela.blit(txt_esferas, (190, 12))
        tela.blit(txt_saga, (370, 12))
        tela.blit(txt_vidas, (760, 12))

    def desenhar_menu(self, tela, botao_play):
        overlay = pygame.Surface(
            (self.settings.LARGURA, self.settings.ALTURA), pygame.SRCALPHA
        )
        overlay.fill((0, 0, 0, 150))
        tela.blit(overlay, (0, 0))

        titulo = self.fonte_titulo.render("DRAGON BALL RUNNER", True, (255, 190, 30))
        sub = self.fonte_hud.render(
            "Use ESPAÇO ou SETA CIMA para pular", True, (230, 230, 230)
        )
        sub2 = self.fonte_hud.render("Tecla K lança o Kamehameha (gasta ki)", True, (130, 200, 255))
        tela.blit(sub2, sub2.get_rect(center=(self.settings.LARGURA // 2, 215)))
        tela.blit(titulo, titulo.get_rect(center=(self.settings.LARGURA // 2, 130)))
        tela.blit(sub, sub.get_rect(center=(self.settings.LARGURA // 2, 190)))
        botao_play.desenhar(tela)

    def desenhar_game_over(self, tela, score, botao_restart):
        overlay = pygame.Surface(
            (self.settings.LARGURA, self.settings.ALTURA), pygame.SRCALPHA
        )
        overlay.fill((0, 0, 0, 180))
        tela.blit(overlay, (0, 0))

        titulo = self.fonte_titulo.render("GAME OVER", True, (255, 70, 70))
        pontos = self.fonte_hud.render(
            f"Pontuação Final: {score} | {self.settings.nome_saga_atual}",
            True,
            (255, 255, 255),
        )
        tela.blit(titulo, titulo.get_rect(center=(self.settings.LARGURA // 2, 130)))
        tela.blit(pontos, pontos.get_rect(center=(self.settings.LARGURA // 2, 190)))
        botao_restart.desenhar(tela)