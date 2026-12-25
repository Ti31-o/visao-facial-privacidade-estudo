"""Relatório textual com LLM/IA generativa — só a partir de contagens.

A camada de IA generativa deste projeto recebe APENAS números
(quantos rostos detectados, tamanho da imagem, método usado).
Nenhuma imagem, nenhum recorte de rosto e nenhum dado de pessoa
é enviado para um modelo de linguagem. O LLM só transforma a
contagem num texto legível — ele não vê rostos e não identifica
ninguém.

Modos:
- "demo" (padrão, sem chave de API): relatório gerado localmente
  por template, rotulado como demonstração. Não é saída de LLM.
- "gemini": chama a API do Gemini com o prompt de contagens, se a
  variável GEMINI_API_KEY estiver definida. Modo NÃO testado neste
  projeto de estudo (sem chave durante o desenvolvimento).
"""

from __future__ import annotations

import json
import os
import urllib.request


def _prompt(quantidade: int, metodo: str) -> str:
    return (
        "Escreva um relatório curto, em português, sobre uma etapa de "
        "anonimização de imagem para privacidade. Dados disponíveis "
        f"(somente contagens, nenhuma imagem): {quantidade} rosto(s) "
        f"detectado(s) pelo método {metodo}, todos borrados antes do "
        "compartilhamento. Não tente identificar pessoas. Termine "
        "lembrando que detecção não é identificação."
    )


def gerar_relatorio_demo(quantidade: int, metodo: str) -> str:
    """Relatório local por template — demonstração, não é LLM."""
    if quantidade == 0:
        corpo = "Nenhum rosto foi detectado; a imagem saiu sem borrões."
    elif quantidade == 1:
        corpo = "1 rosto foi detectado e borrado antes do compartilhamento."
    else:
        corpo = (
            f"{quantidade} rostos foram detectados e borrados antes "
            "do compartilhamento."
        )
    return (
        "[relatório em modo demonstração — gerado localmente por "
        "template, sem chamar nenhum LLM]\n"
        f"Método de detecção: {metodo}. {corpo} "
        "Detecção não é identificação: o sistema não sabe quem são "
        "as pessoas, só onde os rostos estavam."
    )


def gerar_relatorio_gemini(quantidade: int, metodo: str) -> str:
    """Chama o Gemini só com contagens. Não testado (sem chave no estudo)."""
    chave = os.environ.get("GEMINI_API_KEY")
    if not chave:
        raise RuntimeError(
            "GEMINI_API_KEY não definida; use o modo demo ou defina a chave"
        )
    corpo = json.dumps(
        {"contents": [{"parts": [{"text": _prompt(quantidade, metodo)}]}]}
    ).encode("utf-8")
    requisicao = urllib.request.Request(
        "https://generativelanguage.googleapis.com/v1beta/models/"
        "gemini-2.0-flash:generateContent",
        data=corpo,
        headers={"Content-Type": "application/json", "x-goog-api-key": chave},
        method="POST",
    )
    with urllib.request.urlopen(requisicao, timeout=30) as resposta:
        dados = json.loads(resposta.read().decode("utf-8"))
    return dados["candidates"][0]["content"]["parts"][0]["text"]


def gerar_relatorio(quantidade: int, metodo: str, modo: str = "demo") -> str:
    if modo == "demo":
        return gerar_relatorio_demo(quantidade, metodo)
    if modo == "gemini":
        return gerar_relatorio_gemini(quantidade, metodo)
    raise ValueError(f"modo desconhecido: {modo!r} (use 'demo' ou 'gemini')")
