"""ARA 705 — Cobertura Viva: parser LCOV de verdade.

Lê o formato LCOV (SF/DA/BRDA/FN/FNDA/LF/LH/BRF/BRH/FNF/FNH/end_of_record),
recalcula cobertura de linhas, ramos e funções a partir dos registros crus
(sem confiar nos totais do arquivo), comprime linhas descobertas em faixas
e ordena os arquivos por risco (linhas descobertas). Tudo local/offline.
"""
from __future__ import annotations


def _pct(parte: int, total: int) -> float:
    return round(100.0 * parte / total, 1) if total else 100.0


def faixas(linhas: list[int]) -> list[str]:
    """[7,8,9,12] -> ['7-9', '12']"""
    if not linhas:
        return []
    ordenadas = sorted(set(linhas))
    resultado, inicio, anterior = [], ordenadas[0], ordenadas[0]
    for n in ordenadas[1:]:
        if n == anterior + 1:
            anterior = n
        else:
            resultado.append(str(inicio) if inicio == anterior else f"{inicio}-{anterior}")
            inicio = anterior = n
    resultado.append(str(inicio) if inicio == anterior else f"{inicio}-{anterior}")
    return resultado


def analisar_lcov(texto: str) -> dict:
    arquivos: list[dict] = []
    atual: dict | None = None

    def novo() -> dict:
        return {"arquivo": "", "linhas": {}, "ramos": [], "funcoes": {}}

    for bruta in texto.splitlines():
        linha = bruta.strip()
        if not linha or linha.startswith("TN:"):
            continue
        if linha.startswith("SF:"):
            atual = novo()
            atual["arquivo"] = linha[3:]
        elif atual is None:
            continue
        elif linha.startswith("DA:"):
            num, _, hits = linha[3:].partition(",")
            atual["linhas"][int(num)] = int(hits.split(",")[0])
        elif linha.startswith("BRDA:"):
            partes = linha[5:].split(",")
            if len(partes) >= 4:
                atual["ramos"].append(0 if partes[3] == "-" else int(partes[3]))
        elif linha.startswith("FN:"):
            num, _, nome = linha[3:].partition(",")
            atual["funcoes"].setdefault(nome, {"linha": int(num), "chamadas": 0})
        elif linha.startswith("FNDA:"):
            hits, _, nome = linha[5:].partition(",")
            atual["funcoes"].setdefault(nome, {"linha": 0, "chamadas": 0})["chamadas"] = int(hits)
        elif linha == "end_of_record":
            if atual["arquivo"]:
                arquivos.append(atual)
            atual = None
    if atual is not None and atual["arquivo"]:
        arquivos.append(atual)

    relatorio_arquivos = []
    for a in arquivos:
        total_linhas = len(a["linhas"])
        cobertas = sum(1 for h in a["linhas"].values() if h > 0)
        descobertas = sorted(n for n, h in a["linhas"].items() if h == 0)
        total_ramos = len(a["ramos"])
        ramos_cobertos = sum(1 for h in a["ramos"] if h > 0)
        funcoes = [{"nome": nome, **dados} for nome, dados in sorted(a["funcoes"].items())]
        funcoes_cobertas = sum(1 for f in funcoes if f["chamadas"] > 0)
        relatorio_arquivos.append({
            "arquivo": a["arquivo"],
            "linhas_total": total_linhas, "linhas_cobertas": cobertas,
            "linhas_pct": _pct(cobertas, total_linhas),
            "descobertas": descobertas, "faixas_descobertas": faixas(descobertas),
            "ramos_total": total_ramos, "ramos_cobertos": ramos_cobertos,
            "ramos_pct": _pct(ramos_cobertos, total_ramos),
            "funcoes": funcoes,
            "funcoes_total": len(funcoes), "funcoes_cobertas": funcoes_cobertas,
            "funcoes_pct": _pct(funcoes_cobertas, len(funcoes)),
            "risco": len(descobertas),
            "detalhe_linhas": [[n, a["linhas"][n]] for n in sorted(a["linhas"])],
        })
    relatorio_arquivos.sort(key=lambda a: (-a["risco"], a["arquivo"]))

    def soma(chave: str) -> int:
        return sum(a[chave] for a in relatorio_arquivos)

    totais = {
        "arquivos": len(relatorio_arquivos),
        "linhas_total": soma("linhas_total"), "linhas_cobertas": soma("linhas_cobertas"),
        "ramos_total": soma("ramos_total"), "ramos_cobertos": soma("ramos_cobertos"),
        "funcoes_total": soma("funcoes_total"), "funcoes_cobertas": soma("funcoes_cobertas"),
    }
    totais["linhas_pct"] = _pct(totais["linhas_cobertas"], totais["linhas_total"])
    totais["ramos_pct"] = _pct(totais["ramos_cobertos"], totais["ramos_total"])
    totais["funcoes_pct"] = _pct(totais["funcoes_cobertas"], totais["funcoes_total"])
    if totais["linhas_pct"] >= 90:
        totais["veredito"] = "rede bem tecida"
    elif totais["linhas_pct"] >= 70:
        totais["veredito"] = "estações apagadas pedem atenção"
    else:
        totais["veredito"] = "trechos inteiros no escuro"
    return {"arquivos": relatorio_arquivos, "totais": totais}


LCOV_DEMO = """TN:
SF:src/pagamento.py
FN:3,cobrar
FN:12,reembolsar
FNDA:14,cobrar
FNDA:0,reembolsar
FNF:2
FNH:1
DA:3,14
DA:4,14
DA:5,9
DA:6,5
DA:7,0
DA:8,0
DA:9,0
DA:12,0
DA:13,0
DA:14,0
LF:10
LH:4
BRDA:5,0,0,9
BRDA:5,0,1,5
BRDA:6,0,0,0
BRDA:6,0,1,5
BRF:4
BRH:3
end_of_record
TN:
SF:src/util.py
FN:1,slug
FNDA:22,slug
FNF:1
FNH:1
DA:1,22
DA:2,22
DA:3,18
DA:4,4
DA:5,22
LF:5
LH:5
BRDA:3,0,0,18
BRDA:3,0,1,4
BRF:2
BRH:2
end_of_record
TN:
SF:src/relatorio.py
FN:2,gerar
FN:20,exportar_csv
FNDA:3,gerar
FNDA:3,exportar_csv
FNF:2
FNH:2
DA:2,3
DA:3,3
DA:4,0
DA:5,3
DA:20,3
DA:21,3
DA:22,0
DA:23,0
LF:8
LH:5
BRF:0
BRH:0
end_of_record
"""


def relatorio_demo() -> dict:
    return analisar_lcov(LCOV_DEMO)


def resumo_texto(rel: dict) -> str:
    t = rel["totais"]
    linhas = [
        f"Cobertura: linhas {t['linhas_cobertas']}/{t['linhas_total']} ({t['linhas_pct']}%) · "
        f"ramos {t['ramos_cobertos']}/{t['ramos_total']} ({t['ramos_pct']}%) · "
        f"funções {t['funcoes_cobertas']}/{t['funcoes_total']} ({t['funcoes_pct']}%)",
        f"Veredito: {t['veredito']} · {t['arquivos']} arquivo(s), ordenados por risco",
    ]
    for a in rel["arquivos"]:
        faixas_txt = ", ".join(a["faixas_descobertas"]) or "nenhuma"
        linhas.append(
            f"  {a['arquivo']}: {a['linhas_pct']}% linhas "
            f"({a['linhas_cobertas']}/{a['linhas_total']}), ramos {a['ramos_pct']}%, "
            f"funções {a['funcoes_pct']}% · descobertas: {faixas_txt}")
        for f in a["funcoes"]:
            if f["chamadas"] == 0:
                linhas.append(f"    função nunca chamada: {f['nome']} (linha {f['linha']})")
    return "\n".join(linhas) + "\n"


_CORES_LINHA = ["#e63946", "#2a9d8f", "#4361ee", "#f4a261", "#9b5de5", "#00b4d8"]


def grafico_svg() -> str:
    """Mapa de metrô determinístico: uma linha por arquivo da demo,
    estações acesas = trechos cobertos, apagadas = descobertos."""
    rel = relatorio_demo()
    partes = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="820" height="340" viewBox="0 0 820 340">',
        '<rect width="820" height="340" fill="#0d1b2a"/>',
        '<text x="28" y="40" font-family="Verdana,sans-serif" font-size="20" fill="#e0e7ff">'
        'ARA 705 — mapa de cobertura (demo LCOV)</text>',
        f'<text x="28" y="64" font-family="Verdana,sans-serif" font-size="13" fill="#8ea6c1">'
        f'linhas {rel["totais"]["linhas_pct"]}% · ramos {rel["totais"]["ramos_pct"]}% · '
        f'funções {rel["totais"]["funcoes_pct"]}% — estação apagada = linha nunca executada</text>',
    ]
    for i, a in enumerate(rel["arquivos"]):
        y = 120 + i * 74
        cor = _CORES_LINHA[i % len(_CORES_LINHA)]
        partes.append(f'<text x="28" y="{y - 16}" font-family="monospace" font-size="14" fill="#e0e7ff">'
                      f'{a["arquivo"]} — {a["linhas_pct"]}%</text>')
        partes.append(f'<line x1="40" y1="{y}" x2="780" y2="{y}" stroke="{cor}" stroke-width="6" stroke-linecap="round"/>')
        total = max(a["linhas_total"], 1)
        for j, (_num, hits) in enumerate(a["detalhe_linhas"]):
            x = 60 + round(j * 700 / max(total - 1, 1)) if total > 1 else 60
            preenchimento = cor if hits > 0 else "#0d1b2a"
            partes.append(f'<circle cx="{x}" cy="{y}" r="10" fill="{preenchimento}" stroke="#e0e7ff" stroke-width="3"/>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"
