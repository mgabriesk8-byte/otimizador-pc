import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core import (  # noqa: E402
    CentralDesfazer,
    EstatisticasPing,
    Verificacao,
    itens_atencao,
    melhor_alvo,
    nota_saude,
    rotulo_nota,
)
from app.network import extrair_tempos  # noqa: E402


class TestNotaSaude(unittest.TestCase):
    def test_tudo_ok_nota_100(self):
        verificacoes = [Verificacao("Disco", "ok", 30), Verificacao("RAM", "ok", 20)]
        self.assertEqual(nota_saude(verificacoes), 100)

    def test_problema_derruba_nota(self):
        verificacoes = [Verificacao("Disco", "problema", 50), Verificacao("RAM", "ok", 50)]
        self.assertEqual(nota_saude(verificacoes), 50)

    def test_sem_verificacoes(self):
        self.assertEqual(nota_saude([]), 0)

    def test_itens_atencao_ordem(self):
        verificacoes = [
            Verificacao("RAM", "atencao"),
            Verificacao("Disco", "problema"),
            Verificacao("CPU", "ok"),
        ]
        nomes = [v.nome for v in itens_atencao(verificacoes)]
        self.assertEqual(nomes, ["Disco", "RAM"])

    def test_rotulo(self):
        self.assertEqual(rotulo_nota(95), "Máquina afiada")
        self.assertEqual(rotulo_nota(10), "Precisa de cuidado")


class TestPing(unittest.TestCase):
    def test_estatisticas(self):
        stats = EstatisticasPing("1.1.1.1", enviados=4, recebidos=4,
                                 tempos_ms=[10.0, 12.0, 11.0, 13.0])
        self.assertEqual(stats.media_ms, 11.5)
        self.assertEqual(stats.minimo_ms, 10.0)
        self.assertEqual(stats.maximo_ms, 13.0)
        self.assertEqual(stats.perda_percentual, 0.0)
        self.assertEqual(stats.qualidade(), "excelente")

    def test_perda_total(self):
        stats = EstatisticasPing("x", enviados=4, recebidos=0)
        self.assertEqual(stats.perda_percentual, 100.0)
        self.assertEqual(stats.qualidade(), "sem resposta")
        self.assertIn("sem resposta", stats.resumo())

    def test_jitter(self):
        stats = EstatisticasPing("x", 3, 3, [10.0, 30.0, 10.0])
        self.assertEqual(stats.jitter_ms, 20.0)

    def test_melhor_alvo(self):
        a = EstatisticasPing("a", 4, 4, [50.0] * 4)
        b = EstatisticasPing("b", 4, 4, [20.0] * 4)
        self.assertEqual(melhor_alvo([a, b]).alvo, "b")
        self.assertIsNone(melhor_alvo([EstatisticasPing("c", 4, 0)]))

    def test_extrair_tempos_pt_en(self):
        saida = "Resposta: tempo=12ms\nReply: time=9.5ms tempo<1ms"
        self.assertEqual(extrair_tempos(saida), [12.0, 9.5, 1.0])

    def test_extrair_tempos_regressao_typeerror_beta(self):
        # Beta no Windows: stdout/stderr vazios ou em bytes derrubavam
        # a medição com TypeError. Agora tudo vira lista segura.
        self.assertEqual(extrair_tempos(None), [])
        self.assertEqual(extrair_tempos(b""), [])
        self.assertEqual(
            extrair_tempos("tempo=7ms".encode("cp1252")), [7.0])


class TestCentralDesfazer(unittest.TestCase):
    def test_registro_e_estados(self):
        central = CentralDesfazer()
        registro = central.registrar("Plano de energia", "teste", "Equilibrado", "Alto desempenho")
        self.assertEqual(registro.estado, "planejado")
        central.marcar_aplicado(registro.id)
        self.assertEqual(len(central.pendentes()), 1)
        central.marcar_desfeito(registro.id)
        self.assertEqual(central.pendentes(), [])

    def test_persistencia(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "desfazer.json"
            central = CentralDesfazer(caminho)
            registro = central.registrar("Mouse", "aceleração", "ligada", "desligada")
            central.marcar_aplicado(registro.id)
            recarregada = CentralDesfazer(caminho)
            self.assertEqual(len(recarregada.registros), 1)
            self.assertEqual(recarregada.registros[0].valor_original, "ligada")

    def test_id_inexistente(self):
        with self.assertRaises(KeyError):
            CentralDesfazer().marcar_desfeito("ajuste-9999")


if __name__ == "__main__":
    unittest.main()
