"""Mapa de metrô: cada arquivo é uma linha, cada linha de código uma
estação — acesa se executada, apagada se o teste nunca chegou lá."""
import html

from .core import relatorio_demo

_CORES = ["#e63946", "#2a9d8f", "#4361ee", "#f4a261", "#9b5de5", "#00b4d8"]


def pagina_html() -> str:
    rel = relatorio_demo()
    t = rel["totais"]
    linhas_metro = []
    for i, a in enumerate(rel["arquivos"]):
        cor = _CORES[i % len(_CORES)]
        estacoes = "".join(
            f'<span class="estacao{" acesa" if hits > 0 else ""}" '
            f'style="--cor:{cor}" title="linha {num}: {hits} execução(ões)"></span>'
            for num, hits in a["detalhe_linhas"])
        faixas = ", ".join(a["faixas_descobertas"]) or "nenhuma"
        linhas_metro.append(f"""
<section class="linha-metro">
  <h3><span class="distintivo" style="background:{cor}">{i + 1}</span>
  {html.escape(a['arquivo'])} <small>{a['linhas_pct']}% das estações acesas ·
  ramos {a['ramos_pct']}% · funções {a['funcoes_pct']}%</small></h3>
  <div class="trilho" style="--cor:{cor}">{estacoes}</div>
  <p class="apagadas">Estações apagadas (linhas descobertas): {faixas}</p>
</section>""")
    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ARA 705 — Cobertura Viva</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#0d1b2a;color:#e0e7ff;font-family:Verdana,Geneva,sans-serif}}
.mapa{{max-width:1020px;margin:0 auto;padding:28px 18px 44px}}
h1{{margin:0;font-size:34px;letter-spacing:.5px}}.sub{{color:#8ea6c1}}
.placar{{display:flex;gap:14px;flex-wrap:wrap;margin:20px 0}}
.placar div{{background:#13293f;border:1px solid #1f425f;border-radius:10px;padding:12px 20px}}
.placar b{{font-size:26px;display:block}}
.linha-metro{{background:#102336;border:1px solid #1f425f;border-radius:12px;padding:16px 22px;margin:16px 0}}
.linha-metro h3{{margin:0 0 14px;font-family:monospace}}.linha-metro h3 small{{color:#8ea6c1;font-family:Verdana,sans-serif}}
.distintivo{{display:inline-block;color:#fff;border-radius:50%;width:28px;height:28px;line-height:28px;text-align:center;font-family:Verdana,sans-serif}}
.trilho{{position:relative;display:flex;justify-content:space-between;padding:0 8px}}
.trilho::before{{content:"";position:absolute;left:8px;right:8px;top:50%;height:6px;margin-top:-3px;background:var(--cor);border-radius:3px}}
.estacao{{position:relative;width:20px;height:20px;border-radius:50%;border:3px solid #e0e7ff;background:#0d1b2a;z-index:1}}
.estacao.acesa{{background:var(--cor)}}
.apagadas{{color:#8ea6c1;margin:12px 0 0}}
textarea{{width:100%;min-height:140px;background:#081320;color:#e0e7ff;border:1px solid #1f425f;font-family:monospace;padding:10px;border-radius:8px}}
button{{background:#e63946;color:#fff;border:0;padding:10px 22px;font-size:15px;border-radius:20px;cursor:pointer}}
pre{{background:#081320;padding:14px;border-radius:8px;overflow-x:auto}}
footer{{text-align:center;color:#8ea6c1;font-size:13px;margin-top:18px}}
</style></head><body><div class="mapa">
<h1>ARA 705 · Cobertura Viva</h1>
<p class="sub">Onde os testes realmente chegam — mapa de metrô do seu LCOV, desenhado localmente.</p>
<div class="placar">
<div><b>{t['linhas_pct']}%</b>linhas {t['linhas_cobertas']}/{t['linhas_total']}</div>
<div><b>{t['ramos_pct']}%</b>ramos {t['ramos_cobertos']}/{t['ramos_total']}</div>
<div><b>{t['funcoes_pct']}%</b>funções {t['funcoes_cobertas']}/{t['funcoes_total']}</div>
<div><b>{html.escape(t['veredito'])}</b>veredito da demo</div></div>
{''.join(linhas_metro)}
<section class="linha-metro"><h3>Desenhar outro mapa</h3>
<p class="apagadas">Cole um relatório LCOV (gerado por coverage.py, lcov, istanbul…):</p>
<textarea id="lcov" placeholder="SF:src/arquivo.py&#10;DA:1,3&#10;end_of_record"></textarea>
<p><button id="btn">Acender estações</button></p><pre id="saida">O resumo aparece aqui.</pre></section>
<footer>ARA 705 · porta 7050 · só 127.0.0.1, nenhum dado sai da máquina</footer></div>
<script>
document.getElementById('btn').onclick=async()=>{{
 const r=await fetch('/api/analisar',{{method:'POST',headers:{{'Content-Type':'application/json'}},
  body:JSON.stringify({{lcov:document.getElementById('lcov').value}})}});
 const d=await r.json();const t=d.totais;
 document.getElementById('saida').textContent=
  'linhas '+t.linhas_cobertas+'/'+t.linhas_total+' ('+t.linhas_pct+'%) · ramos '+t.ramos_pct+
  '% · funções '+t.funcoes_pct+'% — '+t.veredito+'\\n'+
  d.arquivos.map(a=>a.arquivo+': '+a.linhas_pct+'% · apagadas: '+(a.faixas_descobertas.join(', ')||'nenhuma')).join('\\n');
}};
</script></body></html>"""
