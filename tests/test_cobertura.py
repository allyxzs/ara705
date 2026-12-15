import json
import os
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from cobertura_viva.core import LCOV_DEMO, analisar_lcov, faixas, grafico_svg, relatorio_demo
from cobertura_viva.server import criar_servidor

RAIZ = os.path.join(os.path.dirname(__file__), "..")


class TestCobertura(unittest.TestCase):
    def test_demo_totais(self):
        t = relatorio_demo()["totais"]
        self.assertEqual((t["linhas_cobertas"], t["linhas_total"], t["linhas_pct"]), (14, 23, 60.9))
        self.assertEqual((t["ramos_cobertos"], t["ramos_total"], t["ramos_pct"]), (5, 6, 83.3))
        self.assertEqual((t["funcoes_cobertas"], t["funcoes_total"], t["funcoes_pct"]), (4, 5, 80.0))
        self.assertEqual(t["veredito"], "trechos inteiros no escuro")

    def test_ordem_por_risco_e_faixas(self):
        arquivos = relatorio_demo()["arquivos"]
        self.assertEqual([a["arquivo"] for a in arquivos],
                         ["src/pagamento.py", "src/relatorio.py", "src/util.py"])
        self.assertEqual(arquivos[0]["faixas_descobertas"], ["7-9", "12-14"])
        self.assertEqual(arquivos[1]["faixas_descobertas"], ["4", "22-23"])
        self.assertEqual(arquivos[2]["linhas_pct"], 100.0)

    def test_funcao_nunca_chamada(self):
        pagamento = relatorio_demo()["arquivos"][0]
        mortas = [f["nome"] for f in pagamento["funcoes"] if f["chamadas"] == 0]
        self.assertEqual(mortas, ["reembolsar"])

    def test_demo_igual_exemplo(self):
        with open(os.path.join(RAIZ, "exemplo", "cobertura.lcov"), encoding="utf-8") as f:
            self.assertEqual(f.read(), LCOV_DEMO)

    def test_faixas(self):
        self.assertEqual(faixas([]), [])
        self.assertEqual(faixas([3, 1, 2, 7, 9, 8]), ["1-3", "7-9"])

    def test_lcov_vazio_e_ramo_sem_hits(self):
        self.assertEqual(analisar_lcov("")["totais"]["arquivos"], 0)
        rel = analisar_lcov("SF:a.py\nDA:1,1\nBRDA:1,0,0,-\nend_of_record\n")
        self.assertEqual(rel["arquivos"][0]["ramos_pct"], 0.0)
        self.assertEqual(rel["arquivos"][0]["linhas_pct"], 100.0)

    def test_grafico_deterministico_e_asset(self):
        self.assertEqual(grafico_svg(), grafico_svg())
        with open(os.path.join(RAIZ, "assets", "grafico.svg"), encoding="utf-8") as f:
            self.assertEqual(f.read(), grafico_svg())


class TestServidor(unittest.TestCase):
    def test_health_demo_analisar(self):
        srv = criar_servidor(0)
        porta = srv.server_address[1]
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{porta}/api/health") as r:
                health = json.load(r)
            self.assertEqual((health["agente"], health["porta"]), ("ara705", 7050))
            with urllib.request.urlopen(f"http://127.0.0.1:{porta}/api/demo") as r:
                self.assertEqual(json.load(r)["totais"]["linhas_pct"], 60.9)
            req = urllib.request.Request(
                f"http://127.0.0.1:{porta}/api/analisar",
                data=json.dumps({"lcov": "SF:x.py\nDA:1,0\nDA:2,5\nend_of_record\n"}).encode(),
                headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req) as r:
                self.assertEqual(json.load(r)["totais"]["linhas_pct"], 50.0)
            with urllib.request.urlopen(f"http://127.0.0.1:{porta}/") as r:
                self.assertIn("Cobertura Viva", r.read().decode())
        finally:
            srv.shutdown()


if __name__ == "__main__":
    unittest.main()
