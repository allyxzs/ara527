import json
import os
import sys
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from viagens.cli import main
from viagens.core import analisar, checklist, demo_roteiro, grafico_svg, haversine_km, mala
from viagens.server import Manipulador


class TestNucleo(unittest.TestCase):
    def test_demo_valores(self):
        a = analisar(demo_roteiro())
        self.assertEqual((a["dias"], a["noites"]), (10, 9))
        self.assertEqual(a["categorias"], {"transporte": 5570.0, "hospedagem": 1820.0,
                                           "atividades": 425.0, "alimentacao": 550.0})
        self.assertEqual(a["total"], 8365.0)
        self.assertEqual(a["por_dia"], 836.5)
        self.assertEqual(a["saldo_teto"], -1865.0)
        self.assertEqual(a["lacunas"], [])
        self.assertEqual(a["distancia_km"], 16417)

    def test_aviso_passaporte(self):
        a = analisar(demo_roteiro())
        self.assertEqual(len(a["avisos"]), 1)
        self.assertIn("135 dias", a["avisos"][0])

    def test_haversine(self):
        self.assertAlmostEqual(haversine_km("Lisboa", "Porto"), 274, delta=5)
        self.assertEqual(haversine_km("Lisboa", "Lisboa"), 0.0)
        with self.assertRaises(ValueError):
            haversine_km("Lisboa", "Atlântida")

    def test_lacuna_e_conflito(self):
        r = demo_roteiro()
        r["hospedagens"] = r["hospedagens"][:1]
        r["atividades"].append({"data": "2027-03-11", "hora": "10:00",
                                 "nome": "Outra coisa", "custo": 10})
        a = analisar(r)
        self.assertEqual(len(a["lacunas"]), 4)
        self.assertTrue(any("conflito" in x for x in a["avisos"]))

    def test_periodo_invalido(self):
        r = demo_roteiro(); r["fim"] = "2027-03-01"
        with self.assertRaises(ValueError):
            analisar(r)

    def test_mala(self):
        itens = {i["item"]: i["quantidade"] for i in mala(10, "frio")}
        self.assertEqual(itens["camisetas/blusas"], 7)   # teto de 7 (lavar roupa)
        self.assertEqual(itens["roupa íntima"], 8)
        self.assertIn("casaco pesado", itens)
        self.assertEqual({i["item"] for i in mala(3, "quente")} >= {"protetor solar"}, True)
        with self.assertRaises(ValueError):
            mala(0, "ameno")

    def test_checklist(self):
        self.assertEqual(len(checklist(False)), 5)
        self.assertEqual(len(checklist(True)), 9)

    def test_grafico_deterministico(self):
        g1 = grafico_svg(analisar(demo_roteiro()))
        self.assertEqual(g1, grafico_svg(analisar(demo_roteiro())))
        self.assertIn("R$ 8365.00", g1)
        caminho = os.path.join(os.path.dirname(__file__), "..", "assets", "grafico.svg")
        with open(caminho, encoding="utf-8") as f:
            self.assertEqual(f.read(), g1)

    def test_exemplo_igual_demo(self):
        caminho = os.path.join(os.path.dirname(__file__), "..", "exemplo", "roteiro.json")
        with open(caminho, encoding="utf-8") as f:
            self.assertEqual(json.load(f), demo_roteiro())

    def test_cli_demo(self):
        self.assertEqual(main(["demo"]), 0)
        self.assertEqual(main(["mala", "--dias", "5", "--clima", "quente"]), 0)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), Manipulador)
        cls.porta = cls.servidor.server_address[1]
        threading.Thread(target=cls.servidor.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, rota):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{rota}") as r:
            return r.status, r.read().decode()

    def test_health_e_ui(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertTrue(json.loads(corpo)["ok"])
        status, corpo = self._get("/")
        self.assertIn("PASSAPORTE", corpo)

    def test_api_demo_e_analisar(self):
        _, corpo = self._get("/api/demo")
        self.assertEqual(json.loads(corpo)["total"], 8365.0)
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/analisar",
            data=json.dumps(demo_roteiro()).encode(),
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req) as r:
            self.assertEqual(json.loads(r.read())["dias"], 10)


if __name__ == "__main__":
    unittest.main()
