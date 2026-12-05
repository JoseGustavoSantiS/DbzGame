import math
import random
import pygame


class Kamehameha:
    def __init__(self):
        self.fonte = pygame.font.SysFont(None, 44, bold=True)
        self._camada: pygame.Surface | None = None

    def _obter_camada(self, tamanho: tuple[int, int]) -> pygame.Surface:
        if self._camada is None or self._camada.get_size() != tamanho:
            self._camada = pygame.Surface(tamanho, pygame.SRCALPHA)
        self._camada.fill((0, 0, 0, 0))
        return self._camada

    def _desenhar_texto_contornado(
        self,
        tela: pygame.Surface,
        texto: str,
        cor: tuple[int, int, int],
        pos: tuple[int, int],
    ) -> None:
        contorno = self.fonte.render(texto, True, (15, 20, 35))
        principal = self.fonte.render(texto, True, cor)
        x, y = pos
        for dx, dy in (
            (-2, 0),
            (2, 0),
            (0, -2),
            (0, 2),
            (-2, -2),
            (2, -2),
            (-2, 2),
            (2, 2),
        ):
            tela.blit(contorno, (x + dx, y + dy))
        tela.blit(principal, (x, y))

    def _pontos_estrela(
        self,
        cx: int,
        cy: int,
        pontas: int,
        raio_ext: float,
        raio_int: float,
        rotacao: float,
    ) -> list[tuple[int, int]]:
        pontos: list[tuple[int, int]] = []
        total = pontas * 2
        for i in range(total):
            ang = rotacao + (math.pi * 2 * i) / total
            r = raio_ext if i % 2 == 0 else raio_int
            pontos.append((int(cx + math.cos(ang) * r), int(cy + math.sin(ang) * r)))
        return pontos

    def _desenhar_carregamento(
        self,
        efeito: pygame.Surface,
        tela: pygame.Surface,
        mao_x: int,
        mao_y: int,
        goku_rect: pygame.Rect,
        passado: int,
    ) -> None:
        progresso = min(1.0, passado / 1200)
        pulso = math.sin(passado * 0.03) * 2.0
        cx = mao_x + 8
        cy = mao_y

        # Partículas de Ki sendo puxadas para as mãos do Goku
        for i in range(10):
            fase = ((passado * 0.0022) + i * 0.1) % 1.0
            dist = (1.0 - fase) * 44
            ang = i * (math.pi * 2 / 10) + passado * 0.004
            px = int(cx + math.cos(ang) * dist)
            py = int(cy + math.sin(ang) * dist)
            tam = 2 if fase < 0.6 else 3
            alpha = int(220 * fase)
            pygame.draw.circle(efeito, (150, 235, 255, alpha), (px, py), tam)

        # Esfera de energia concentrada na frente das palmas (sem cobrir o Goku)
        r_aura = max(4, int(10 + progresso * 14 + pulso))
        r_mid = max(3, int(6 + progresso * 10 + pulso * 0.6))
        r_core = max(2, int(3 + progresso * 7))

        pygame.draw.circle(efeito, (30, 140, 255, 75), (cx, cy), r_aura)
        pygame.draw.circle(efeito, (95, 215, 255, 185), (cx, cy), r_mid)
        pygame.draw.circle(efeito, (240, 252, 255, 255), (cx, cy), r_core)

        # Pequenos raios elétricos estalando na bola de energia
        rng = random.Random(passado // 55)
        for _ in range(3):
            ang = rng.uniform(0, math.pi * 2)
            x1 = cx + int(math.cos(ang) * r_core)
            y1 = cy + int(math.sin(ang) * r_core)
            x2 = cx + int(math.cos(ang + 0.25) * (r_aura + 5))
            y2 = cy + int(math.sin(ang + 0.25) * (r_aura + 5))
            pygame.draw.line(efeito, (200, 245, 255, 210), (x1, y1), (x2, y2), 2)

        tela.blit(efeito, (0, 0))
        self._desenhar_texto_contornado(
            tela,
            "KAME... HAME...",
            (130, 235, 255),
            (max(12, goku_rect.x - 10), goku_rect.top - 44),
        )

    def _desenhar_disparo(
        self,
        efeito: pygame.Surface,
        tela: pygame.Surface,
        mao_x: int,
        mao_y: int,
        goku_rect: pygame.Rect,
        boss_rect: pygame.Rect,
        passado: int,
    ) -> None:
        tempo_disparo = passado - 1200
        progresso = min(1.0, tempo_disparo / 220)

        # Dissipação suave no final da cutscene (entre 2850ms e 3300ms)
        if passado > 2850:
            escala = max(0.0, 1.0 - (passado - 2850) / 450)
        else:
            escala = 1.0
        if escala <= 0.02:
            return

        inicio_x = mao_x + 8
        alvo_x = boss_rect.centerx - 8
        fim_x = int(inicio_x + (alvo_x - inicio_x) * progresso)
        comprimento = max(1, fim_x - inicio_x)

        pulso = math.sin(passado * 0.045) * 2.5
        h_aura = max(2, int((44 + pulso * 1.4) * escala))
        h_mid = max(2, int((30 + pulso) * escala))
        h_in = max(2, int((18 + pulso * 0.6) * escala))
        h_core = max(1, int((9 + pulso * 0.3) * escala))

        # 1. Camadas translúcidas do feixe (começando à frente das mãos)
        pygame.draw.rect(
            efeito,
            (25, 130, 255, int(80 * escala)),
            (inicio_x, mao_y - h_aura // 2, comprimento, h_aura),
        )
        pygame.draw.rect(
            efeito,
            (55, 195, 255, int(175 * escala)),
            (inicio_x, mao_y - h_mid // 2, comprimento, h_mid),
        )
        pygame.draw.rect(
            efeito,
            (165, 240, 255, int(230 * escala)),
            (inicio_x, mao_y - h_in // 2, comprimento, h_in),
        )
        pygame.draw.rect(
            efeito,
            (255, 255, 255, int(255 * escala)),
            (inicio_x, mao_y - h_core // 2, comprimento, h_core),
        )

        # 2. Clarão de saída encostado nas palmas (cresce para a direita, sem cobrir o Goku)
        pygame.draw.ellipse(
            efeito,
            (40, 160, 255, int(95 * escala)),
            pygame.Rect(mao_x - 2, mao_y - h_aura // 2 - 4, 24, h_aura + 8),
        )
        pygame.draw.ellipse(
            efeito,
            (130, 230, 255, int(205 * escala)),
            pygame.Rect(mao_x + 1, mao_y - h_mid // 2 - 2, 18, h_mid + 4),
        )
        pygame.draw.ellipse(
            efeito,
            (255, 255, 255, int(255 * escala)),
            pygame.Rect(mao_x + 4, mao_y - h_in // 2, 12, h_in),
        )

        # 3. Anéis de energia viajando em alta velocidade pelo feixe
        espacamento = 90
        deslocamento = int((tempo_disparo * 0.65) % espacamento)
        for rx in range(inicio_x + 16 + deslocamento, fim_x - 16, espacamento):
            anel_h = h_mid + 12
            pygame.draw.ellipse(
                efeito,
                (195, 245, 255, int(165 * escala)),
                pygame.Rect(rx - 7, mao_y - anel_h // 2, 14, anel_h),
                2,
            )

        # 4. Linhas de velocidade e faíscas elétricas nas bordas do raio
        rng = random.Random(passado // 45)
        if comprimento > 40:
            for _ in range(5):
                sx = rng.randint(inicio_x + 10, max(inicio_x + 11, fim_x - 35))
                sy = mao_y + rng.randint(-h_in // 2, h_in // 2)
                slen = rng.randint(24, 60)
                pygame.draw.line(
                    efeito,
                    (255, 255, 255, int(190 * escala)),
                    (sx, sy),
                    (min(fim_x, sx + slen), sy),
                    2,
                )

            for lado in (-1, 1):
                pts_raio: list[tuple[int, int]] = []
                passo = 32
                for x in range(inicio_x + 10, fim_x, passo):
                    jitter = rng.randint(-6, 6)
                    y = mao_y + lado * (h_mid // 2 + 3) + jitter
                    pts_raio.append((x, y))
                if len(pts_raio) >= 2:
                    pygame.draw.lines(
                        efeito,
                        (185, 240, 255, int(180 * escala)),
                        False,
                        pts_raio,
                        2,
                    )

        # 5. Explosão de impacto em estrela no boss
        if progresso >= 0.85:
            rot = passado * 0.008
            pygame.draw.circle(
                efeito,
                (40, 160, 255, int(85 * escala)),
                (fim_x, mao_y),
                max(4, int((46 + pulso) * escala)),
            )
            estrela_ext = self._pontos_estrela(
                fim_x, mao_y, 10, (38 + pulso) * escala, 18 * escala, rot
            )
            estrela_int = self._pontos_estrela(
                fim_x, mao_y, 8, (25 + pulso * 0.5) * escala, 11 * escala, -rot * 1.4
            )
            pygame.draw.polygon(
                efeito, (115, 225, 255, int(215 * escala)), estrela_ext
            )
            pygame.draw.polygon(
                efeito, (255, 255, 255, int(255 * escala)), estrela_int
            )

            # Faíscas saltando do impacto
            for _ in range(7):
                ang = rng.uniform(0, math.pi * 2)
                dist = rng.uniform(22, 54) * escala
                fx = int(fim_x + math.cos(ang) * dist)
                fy = int(mao_y + math.sin(ang) * dist)
                pygame.draw.rect(
                    efeito, (220, 250, 255, int(220 * escala)), (fx, fy, 4, 4)
                )

        tela.blit(efeito, (0, 0))
        self._desenhar_texto_contornado(
            tela,
            "HAAAA!!!",
            (255, 235, 85),
            (max(12, goku_rect.x), goku_rect.top - 44),
        )

    def desenhar(
        self,
        tela: pygame.Surface,
        goku,
        boss,
        passado_ms: int,
    ) -> None:
        if not boss:
            return

        efeito = self._obter_camada(tela.get_size())

        # Ponto exato das mãos estendidas do Goku (borda direita, altura do peito)
        mao_x = goku.rect.right - 2
        mao_y = goku.rect.top + int(goku.rect.height * 0.50)

        if passado_ms < 1200:
            self._desenhar_carregamento(
                efeito, tela, mao_x, mao_y, goku.rect, passado_ms
            )
        elif passado_ms < 3300:
            self._desenhar_disparo(
                efeito, tela, mao_x, mao_y, goku.rect, boss.rect, passado_ms
            )