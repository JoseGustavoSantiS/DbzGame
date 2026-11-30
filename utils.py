import pygame

def carregar_sprite(caminho, tamanho, cor_fallback):
    try:
        img = pygame.image.load(caminho).convert_alpha()
        return pygame.transform.scale(img, tamanho)
    except (FileNotFoundError, pygame.error):
        surf = pygame.Surface(tamanho, pygame.SRCALPHA)
        surf.fill(cor_fallback)
        return surf