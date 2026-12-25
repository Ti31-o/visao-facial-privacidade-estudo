"""Detecção de rostos e anonimização por borrão — estudo de privacidade.

Escopo deliberado e limitado:
- DETECTA onde há um rosto (caixa delimitadora) e conta quantos são.
- ANONIMIZA borrando essas regiões antes de compartilhar a imagem.
- NÃO identifica quem é a pessoa. Não gera embeddings, templates,
  vetores faciais nem compara rostos entre imagens. Não há banco de
  rostos nem qualquer forma de reconhecimento facial neste projeto.

Método: classificador Haar cascade do OpenCV (técnica clássica de
detecção de objetos, de 2001). Se o OpenCV ou o arquivo do cascade
não estiverem disponíveis, usa um fallback explicitamente rotulado
que não detecta nada e avisa — nunca finge uma detecção.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class ResultadoDeteccao:
    """Caixas (x, y, largura, altura) onde rostos foram detectados."""

    caixas: list[tuple[int, int, int, int]] = field(default_factory=list)
    metodo: str = "haar-cascade-opencv"
    aviso: str | None = None

    @property
    def quantidade(self) -> int:
        return len(self.caixas)


def _carregar_cascade():
    """Retorna o CascadeClassifier ou None se indisponível."""
    try:
        import cv2
    except ImportError:
        return None, "OpenCV não instalado"
    caminho = Path(cv2.data.haarcascades) / "haarcascade_frontalface_default.xml"
    if not caminho.exists():
        return None, f"arquivo do cascade não encontrado: {caminho}"
    classificador = cv2.CascadeClassifier(str(caminho))
    if classificador.empty():
        return None, "cascade carregou vazio"
    return classificador, None


def detectar_rostos(caminho_imagem: str | Path) -> ResultadoDeteccao:
    """Detecta rostos frontais numa imagem. Não identifica ninguém."""
    classificador, erro = _carregar_cascade()
    if classificador is None:
        # Fallback rotulado: sem detector, nenhuma caixa é inventada.
        return ResultadoDeteccao(
            caixas=[], metodo="fallback-sem-detector", aviso=erro
        )

    import cv2

    imagem = cv2.imread(str(caminho_imagem))
    if imagem is None:
        raise FileNotFoundError(f"não foi possível ler a imagem: {caminho_imagem}")
    cinza = cv2.cvtColor(imagem, cv2.COLOR_BGR2GRAY)
    detectados = classificador.detectMultiScale(
        cinza, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30)
    )
    caixas = [(int(x), int(y), int(w), int(h)) for x, y, w, h in detectados]
    return ResultadoDeteccao(caixas=caixas)


def anonimizar(
    caminho_entrada: str | Path,
    caminho_saida: str | Path,
    caixas: list[tuple[int, int, int, int]],
    intensidade: int = 51,
) -> Path:
    """Borra fortemente cada caixa de rosto e salva a imagem anonimizada.

    Só os pixels dentro das caixas mudam; o resto da imagem é preservado.
    O borrão é irreversível na prática para compartilhamento casual,
    mas não é garantia absoluta contra ataques — ver README.
    """
    import cv2

    if intensidade % 2 == 0:
        intensidade += 1  # kernel do GaussianBlur precisa ser ímpar
    imagem = cv2.imread(str(caminho_entrada))
    if imagem is None:
        raise FileNotFoundError(f"não foi possível ler a imagem: {caminho_entrada}")
    altura_img, largura_img = imagem.shape[:2]
    for x, y, w, h in caixas:
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(largura_img, x + w), min(altura_img, y + h)
        if x1 <= x0 or y1 <= y0:
            continue
        regiao = imagem[y0:y1, x0:x1]
        imagem[y0:y1, x0:x1] = cv2.GaussianBlur(
            regiao, (intensidade, intensidade), 0
        )
    saida = Path(caminho_saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(saida), imagem):
        raise OSError(f"não foi possível salvar: {saida}")
    return saida


def processar(caminho_entrada: str | Path, caminho_saida: str | Path) -> ResultadoDeteccao:
    """Fluxo completo: detecta, conta e salva a versão anonimizada."""
    resultado = detectar_rostos(caminho_entrada)
    anonimizar(caminho_entrada, caminho_saida, resultado.caixas)
    return resultado
