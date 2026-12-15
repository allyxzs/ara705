import json
import sys

from .core import analisar_lcov, grafico_svg, relatorio_demo, resumo_texto
from .server import PORTA, servir

VERSAO = "1.0.0"
USO = f"""ARA 705 — Cobertura Viva (mapa de metrô)
Onde os testes realmente chegam, a partir do seu LCOV. Nada sai da máquina.

Uso:
  ara705 demo                    mapa determinístico de exemplo
  ara705 analisar [arquivo.lcov] analisa um LCOV (sem arquivo: stdin)
  ara705 analisar --json arq     relatório em JSON
  ara705 grafico [arquivo]       gera o SVG do mapa (ou stdout)
  ara705 serve                   interface web em http://127.0.0.1:{PORTA}
  ara705 --version | --help
"""


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("--help", "-h", "ajuda"):
        print(USO)
        return 0
    comando, resto = args[0], args[1:]
    if comando in ("--version", "-v"):
        print("ara705", VERSAO)
    elif comando == "demo":
        print(resumo_texto(relatorio_demo()), end="")
    elif comando == "grafico":
        if resto:
            with open(resto[0], "w", encoding="utf-8") as f:
                f.write(grafico_svg())
        else:
            print(grafico_svg(), end="")
    elif comando == "serve":
        servir()
    elif comando == "analisar":
        json_out = "--json" in resto
        resto = [a for a in resto if a != "--json"]
        texto = open(resto[0], encoding="utf-8").read() if resto and resto[0] != "-" else sys.stdin.read()
        rel = analisar_lcov(texto)
        if json_out:
            print(json.dumps(rel, ensure_ascii=False, indent=2))
        else:
            print(resumo_texto(rel), end="")
    else:
        print("comando desconhecido:", comando, file=sys.stderr)
        print(USO)
        return 1
    return 0
