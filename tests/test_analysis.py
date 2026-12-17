import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.analysis import (  # noqa: E402
    HistoricoBenchmark,
    ProgramaInstalado,
    ResultadoBenchmark,
    analisar_limpeza,
    analisar_modo_jogo,
    formatar_bytes,
    inicializacao_com_selos,
    organizar_programas,
    pontos_benchmark,
    selo_inicializacao,
    total_limpeza,
)


class TestLimpeza(unittest.TestCase):
    def test_formatar_bytes(self):
        self.assertEqual(formatar_bytes(512), "512 B")
        self.assertEqual(formatar_bytes(1536), "1,5 KB")
        self.assertEqual(formatar_bytes(10 * 1024 * 1024), "10,0 MB")

    def test_analise_somente_leitura(self):
        with tempfile.TemporaryDirectory() as pasta:
            raiz = Path(pasta)
            (raiz / "a.tmp").write_bytes(b"x" * 100)
            (raiz / "sub").mkdir()
            (raiz / "sub" / "b.tmp").write_bytes(b"y" * 50)
            categorias = analisar_limpeza([("Teste", raiz), ("Teste duplicado", raiz)])
            self.assertEqual(len(categorias), 1)
            self.assertEqual(categorias[0].arquivos, 2)
            self.assertEqual(total_limpeza(categorias), 150)
            self.assertTrue((raiz / "a.tmp").exists())


class TestInicializacaoEProgramas(unittest.TestCase):
    def test_selos(self):
        self.assertEqual(selo_inicializacao("Windows Security"), "Manter")
        self.assertEqual(selo_inicializacao("Spotify"), "Opcional")
        self.assertEqual(selo_inicializacao("Programa Misterioso"), "Revisar")
        itens = inicializacao_com_selos([{"nome": "Steam"}])
        self.assertEqual(itens[0]["selo"], "Opcional")

    def test_programas_deduplica_e_ordena(self):
        programas = organizar_programas([
            ProgramaInstalado("Zeta", "", "Editor"),
            ProgramaInstalado("alfa", "1.0"),
            ProgramaInstalado("Zeta", "2.0", "Editor"),
            ProgramaInstalado(""),
        ])
        self.assertEqual([p.nome for p in programas], ["alfa", "Zeta"])
        self.assertEqual(programas[1].versao, "2.0")


class TestModoJogoEBenchmark(unittest.TestCase):
    def test_modo_jogo_analise(self):
        itens = analisar_modo_jogo()
        self.assertGreaterEqual(len(itens), 4)
        self.assertTrue(any("energia" in item.nome.lower() for item in itens))

    def test_pontos_benchmark_limitados(self):
        self.assertEqual(pontos_benchmark(0, 0), 0)
        self.assertGreater(pontos_benchmark(500, 1000), pontos_benchmark(100, 200))
        self.assertEqual(pontos_benchmark(99999, 99999), 1500)

    def test_historico_benchmark(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "historico.json"
            historico = HistoricoBenchmark(caminho)
            historico.adicionar(ResultadoBenchmark(100, 200, 75, "2026-12-17T00:00:00+00:00"))
            historico.adicionar(ResultadoBenchmark(120, 220, 88, "2026-12-17T01:00:00+00:00"))
            recarregado = HistoricoBenchmark(caminho)
            self.assertEqual(len(recarregado.resultados), 2)
            self.assertIn("+13", recarregado.comparacao())


if __name__ == "__main__":
    unittest.main()
