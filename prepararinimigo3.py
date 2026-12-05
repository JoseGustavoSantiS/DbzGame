import os
from collections import deque
from PIL import Image

DIRETORIO_BASE = os.path.dirname(os.path.abspath(__file__))
PASTA_SAIDA = os.path.join(DIRETORIO_BASE, "assets", "imagens")
os.makedirs(PASTA_SAIDA, exist_ok=True)


def localizar_arquivo(nome_base: str) -> str | None:
    pastas = [
        DIRETORIO_BASE,
        PASTA_SAIDA,
        os.path.dirname(DIRETORIO_BASE),
        os.path.join(os.path.expanduser("~"), "Downloads"),
    ]
    for pasta in pastas:
        if not os.path.isdir(pasta):
            continue
        for arquivo in os.listdir(pasta):
            nome, ext = os.path.splitext(arquivo)
            if nome.lower() == nome_base.lower() and ext.lower() in (
                ".png",
                ".jpg",
                ".jpeg",
                ".webp",
            ):
                return os.path.join(pasta, arquivo)
    return None


def eh_fundo_quadriculado(r: int, g: int, b: int, a: int) -> bool:
    if a < 20:
        return True
    saturacao = max(r, g, b) - min(r, g, b)
    brilho = (r + g + b) // 3
    # Remove os quadriculados cinza e branco sem atravessar o contorno preto
    return saturacao <= 25 and brilho >= 150


def limpar_e_virar(caminho: str, destino: str) -> None:
    img = Image.open(caminho).convert("RGBA")
    largura, altura = img.size
    dados = bytearray(img.tobytes())
    visitado = [[False] * largura for _ in range(altura)]
    fila: deque[tuple[int, int]] = deque()

    for x in range(largura):
        fila.append((x, 0))
        fila.append((x, altura - 1))
    for y in range(altura):
        fila.append((0, y))
        fila.append((largura - 1, y))

    while fila:
        x, y = fila.popleft()
        if x < 0 or x >= largura or y < 0 or y >= altura or visitado[y][x]:
            continue
        visitado[y][x] = True

        idx = (y * largura + x) * 4
        r, g, b, a = dados[idx], dados[idx + 1], dados[idx + 2], dados[idx + 3]
        if eh_fundo_quadriculado(r, g, b, a):
            dados[idx : idx + 4] = b"\x00\x00\x00\x00"
            fila.append((x + 1, y))
            fila.append((x - 1, y))
            fila.append((x, y + 1))
            fila.append((x, y - 1))

    limpa = Image.frombytes("RGBA", (largura, altura), bytes(dados))
    # Remove eventual marca pequena no canto inferior direito antes do recorte
    bbox = limpa.crop((0, 0, largura, int(altura * 0.99))).getbbox()
    if bbox:
        limpa = limpa.crop(bbox)

    # Espelha para ficar virado para a esquerda (de frente para o Goku)
    limpa = limpa.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    limpa.save(destino)
    print("Salvo com sucesso:", destino)


origem = localizar_arquivo("inimigo3_bruto")
if not origem:
    print("[ERRO] Salve a imagem como inimigo3_bruto.(png/jpg) em dbz_pixel_runner/ ou Downloads.")
else:
    limpar_e_virar(origem, os.path.join(PASTA_SAIDA, "inimigo_nivel3.png"))