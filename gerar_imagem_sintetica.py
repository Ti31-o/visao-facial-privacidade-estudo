"""Gera uma imagem sintética de teste: só formas geométricas.

Nenhuma pessoa real, nenhuma foto. Serve para exercitar o fluxo
(detecção roda, anonimização borra caixas conhecidas) sem usar
imagem de ninguém. O Haar cascade normalmente NÃO detecta estes
desenhos como rosto — e isso é esperado e declarado nos testes.
"""

from pathlib import Path

from PIL import Image, ImageDraw

# Caixa conhecida do "rosto" desenhado, para testar o borrão.
CAIXA_ROSTO_SINTETICO = (110, 60, 180, 180)


def gerar(caminho: str | Path) -> Path:
    imagem = Image.new("RGB", (400, 320), (235, 240, 245))
    desenho = ImageDraw.Draw(imagem)
    x, y, w, h = CAIXA_ROSTO_SINTETICO
    # "Cabeça": círculo; "olhos" e "boca": formas simples.
    desenho.ellipse([x, y, x + w, y + h], fill=(245, 205, 160), outline=(90, 90, 90), width=3)
    desenho.ellipse([x + 45, y + 60, x + 70, y + 85], fill=(40, 40, 40))
    desenho.ellipse([x + 110, y + 60, x + 135, y + 85], fill=(40, 40, 40))
    desenho.arc([x + 50, y + 95, x + 130, y + 155], start=15, end=165, fill=(160, 60, 60), width=4)
    # Fundo com formas para conferir que fora da caixa nada muda.
    desenho.rectangle([20, 260, 380, 300], fill=(180, 200, 220))
    desenho.text((24, 272), "imagem sintetica - nenhuma pessoa real", fill=(30, 30, 30))
    saida = Path(caminho)
    saida.parent.mkdir(parents=True, exist_ok=True)
    imagem.save(saida)
    return saida


if __name__ == "__main__":
    destino = Path(__file__).parent / "exemplos" / "imagem-sintetica.png"
    print(gerar(destino))
