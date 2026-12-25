"""Testes: anonimização, detecção honesta e relatório sem imagens."""

import sys
from pathlib import Path

import cv2
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from gerar_imagem_sintetica import CAIXA_ROSTO_SINTETICO, gerar
from relatorio_llm import gerar_relatorio, gerar_relatorio_demo
from visao import anonimizar, detectar_rostos, processar


@pytest.fixture()
def imagem_sintetica(tmp_path):
    return gerar(tmp_path / "sintetica.png")


def test_imagem_sintetica_e_gerada(imagem_sintetica):
    imagem = cv2.imread(str(imagem_sintetica))
    assert imagem is not None
    assert imagem.shape[:2] == (320, 400)


def test_deteccao_roda_e_retorna_caixas_validas(imagem_sintetica):
    resultado = detectar_rostos(imagem_sintetica)
    assert resultado.metodo == "haar-cascade-opencv"
    # O desenho sintético normalmente não é detectado como rosto;
    # o teste exige só caixas bem-formadas, não uma contagem forçada.
    for x, y, w, h in resultado.caixas:
        assert w > 0 and h > 0 and x >= 0 and y >= 0
    assert resultado.quantidade == len(resultado.caixas)


def test_anonimizar_borra_dentro_da_caixa_e_preserva_fora(imagem_sintetica, tmp_path):
    saida = anonimizar(imagem_sintetica, tmp_path / "anon.png", [CAIXA_ROSTO_SINTETICO])
    original = cv2.imread(str(imagem_sintetica)).astype(int)
    anonimizada = cv2.imread(str(saida)).astype(int)
    x, y, w, h = CAIXA_ROSTO_SINTETICO
    dentro_original = original[y : y + h, x : x + w]
    dentro_anon = anonimizada[y : y + h, x : x + w]
    assert np.abs(dentro_original - dentro_anon).mean() > 1.0  # borrou
    # Fora da caixa (faixa inferior) os pixels são idênticos.
    assert np.array_equal(original[260:300, :], anonimizada[260:300, :])


def test_anonimizar_sem_caixas_mantem_imagem(imagem_sintetica, tmp_path):
    saida = anonimizar(imagem_sintetica, tmp_path / "igual.png", [])
    assert np.array_equal(
        cv2.imread(str(imagem_sintetica)), cv2.imread(str(saida))
    )


def test_processar_salva_saida(imagem_sintetica, tmp_path):
    saida = tmp_path / "processada.png"
    resultado = processar(imagem_sintetica, saida)
    assert saida.exists()
    assert resultado.quantidade >= 0


def test_imagem_inexistente_levanta_erro(tmp_path):
    with pytest.raises(FileNotFoundError):
        detectar_rostos(tmp_path / "nao-existe.png")


def test_relatorio_demo_rotulado_e_so_contagem():
    texto = gerar_relatorio_demo(3, "haar-cascade-opencv")
    assert "demonstração" in texto
    assert "3 rostos" in texto
    assert "não é identificação" in texto


def test_relatorio_demo_zero_rostos():
    assert "Nenhum rosto" in gerar_relatorio(0, "haar-cascade-opencv", "demo")


def test_relatorio_gemini_sem_chave_falha_claro(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="GEMINI_API_KEY"):
        gerar_relatorio(1, "haar-cascade-opencv", "gemini")


def test_relatorio_modo_invalido():
    with pytest.raises(ValueError):
        gerar_relatorio(1, "haar-cascade-opencv", "outro")
