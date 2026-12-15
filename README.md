# ARA 705 — Cobertura Viva

![demo](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="logo ARA 705">

**Onde os testes realmente chegam — o mapa de metrô da sua cobertura: estação acesa é linha executada, apagada é trecho no escuro.**

O ARA 705 é um parser LCOV completo (só stdlib do Python): lê os registros `SF/DA/BRDA/FN/FNDA`, **recalcula** cobertura de linhas, ramos e funções a partir dos dados crus (sem confiar nos totais do arquivo), comprime as linhas descobertas em faixas (`7-9, 12-14`), destaca funções nunca chamadas e ordena os arquivos por risco (mais linhas descobertas primeiro). Funciona com LCOV de coverage.py, lcov, istanbul/nyc e afins. Determinístico e 100% local.

![print do mapa de metrô](assets/print.png)

## Exemplo real (demo)

`./bin/ara705 demo` analisa `exemplo/cobertura.lcov` (3 arquivos):

```text
Cobertura: linhas 14/23 (60.9%) · ramos 5/6 (83.3%) · funções 4/5 (80.0%)
Veredito: trechos inteiros no escuro · 3 arquivo(s), ordenados por risco
  src/pagamento.py: 40.0% linhas (4/10), ramos 75.0%, funções 50.0% · descobertas: 7-9, 12-14
    função nunca chamada: reembolsar (linha 12)
  src/relatorio.py: 62.5% linhas (5/8), ramos 100.0%, funções 100.0% · descobertas: 4, 22-23
  src/util.py: 100.0% linhas (5/5), ramos 100.0%, funções 100.0% · descobertas: nenhuma
```

Veredito pelas linhas: ≥90% "rede bem tecida", ≥70% "estações apagadas pedem atenção", abaixo disso "trechos inteiros no escuro".

![gráfico do mapa de cobertura](assets/grafico.svg)

## Como rodar (CLI)

Requer Python 3.10+ (só biblioteca padrão).

```bash
./bin/ara705 demo                            # mapa determinístico de exemplo
./bin/ara705 analisar cobertura.lcov         # analisa um LCOV
cat cobertura.lcov | ./bin/ara705 analisar   # ou pelo stdin
./bin/ara705 analisar --json cobertura.lcov  # relatório em JSON (CI/scripts)
./bin/ara705 grafico assets/grafico.svg      # regenera o mapa SVG (determinístico)
./bin/ara705 serve                           # interface web local
./bin/ara705 --version
```

Gerando o LCOV, por exemplo: `coverage lcov -o cobertura.lcov` (coverage.py) ou `nyc report --reporter=lcov` (JS/TS).

## Interface web

`./bin/ara705 serve` abre o **mapa de metrô** em <http://127.0.0.1:7050>: cada arquivo é uma linha colorida, cada linha de código uma estação acesa/apagada (passe o mouse para ver execuções), com placar de linhas/ramos/funções e um campo para colar outro LCOV.

API JSON (só localhost):

- `GET /api/health` → `{"ok":true,"agente":"ara705","versao":"1.0.0","porta":7050}`
- `GET /api/demo` → relatório da demo
- `POST /api/analisar` com `{"lcov":"..."}` → relatório completo

## Testes

```bash
make test    # python3 -m unittest discover -s tests -v
make check   # testes + gráfico byte a byte + demo
```

## Privacidade

Tudo roda localmente: sem rede externa, sem CDN, sem telemetria e sem dependências. O servidor escuta só em `127.0.0.1:7050` e o seu relatório de cobertura nunca sai da máquina.

## Licença

MIT © 2026 allyxzs. Família ARA 7xx — Engenharia & Qualidade.
