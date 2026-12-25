"""CLI: detecta rostos, borra, salva anonimizada e gera relatório.

Uso:
    python main.py foto.jpg foto-anonimizada.jpg
    python main.py foto.jpg saida.jpg --relatorio demo
    python main.py foto.jpg saida.jpg --relatorio gemini  # exige GEMINI_API_KEY

O relatório (demo ou LLM) recebe só a contagem de rostos.
Nenhuma imagem é enviada para modelo de linguagem algum.
"""

import argparse
import sys

from relatorio_llm import gerar_relatorio
from visao import processar


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Detecta rostos e anonimiza por borrão (sem identificar ninguém)."
    )
    parser.add_argument("entrada", help="imagem de entrada")
    parser.add_argument("saida", help="imagem anonimizada de saída")
    parser.add_argument(
        "--relatorio",
        choices=["demo", "gemini", "nenhum"],
        default="demo",
        help="relatório textual a partir da contagem (padrão: demo)",
    )
    args = parser.parse_args()

    resultado = processar(args.entrada, args.saida)
    print(f"Rostos detectados: {resultado.quantidade} (método: {resultado.metodo})")
    if resultado.aviso:
        print(f"Aviso: {resultado.aviso}", file=sys.stderr)
    print(f"Imagem anonimizada salva em: {args.saida}")
    if args.relatorio != "nenhum":
        print()
        print(gerar_relatorio(resultado.quantidade, resultado.metodo, args.relatorio))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
