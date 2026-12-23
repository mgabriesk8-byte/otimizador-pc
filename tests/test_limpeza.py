"""Testes da limpeza real e segura (Etapa 2, v1.1).

Tudo roda em pastas temporárias de teste injetadas — nenhuma pasta
real do sistema é tocada.
"""

import tempfile
import unittest
from pathlib import Path

from app.limpeza import (
    AlvoLimpeza,
    alvos_limpeza_segura,
    executar_limpeza,
    medir_alvos,
    selecionar_arquivos_apagaveis,
    total_medicoes,
)


def _criar_arquivo(pasta: Path, nome: str, tamanho: int) -> Path:
    caminho = pasta / nome
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_bytes(b"x" * tamanho)
    return caminho


class TestMedicao(unittest.TestCase):
    def test_medir_pasta_de_teste(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            _criar_arquivo(pasta, "a.tmp", 100)
            _criar_arquivo(pasta, "sub/b.tmp", 250)
            medicoes = medir_alvos([AlvoLimpeza("Teste", pasta)])
            self.assertEqual(len(medicoes), 1)
            self.assertEqual(medicoes[0].arquivos, 2)
            self.assertEqual(medicoes[0].bytes_estimados, 350)
            self.assertEqual(total_medicoes(medicoes), 350)

    def test_pasta_inexistente_mede_zero(self):
        medicoes = medir_alvos(
            [AlvoLimpeza("Nada", Path("/caminho/que/nao/existe"))])
        self.assertEqual(medicoes[0].arquivos, 0)
        self.assertEqual(medicoes[0].bytes_estimados, 0)


class TestSelecao(unittest.TestCase):
    def test_seleciona_arquivos_recursivo(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            _criar_arquivo(pasta, "a.tmp", 10)
            _criar_arquivo(pasta, "sub/c.tmp", 10)
            selecionados = selecionar_arquivos_apagaveis(pasta)
            self.assertEqual(len(selecionados), 2)
            for arquivo in selecionados:
                self.assertTrue(arquivo.is_file())

    def test_nao_seleciona_link_simbolico(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            alvo = _criar_arquivo(pasta, "real.tmp", 10)
            link = pasta / "link.tmp"
            try:
                link.symlink_to(alvo)
            except OSError:
                self.skipTest("sem permissão para criar link simbólico")
            selecionados = selecionar_arquivos_apagaveis(pasta)
            self.assertIn(alvo, selecionados)
            self.assertNotIn(link, selecionados)


class TestExecutarLimpeza(unittest.TestCase):
    def test_apaga_e_mede_liberado_de_verdade(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            _criar_arquivo(pasta, "a.tmp", 100)
            _criar_arquivo(pasta, "sub/b.tmp", 300)
            resultado = executar_limpeza([AlvoLimpeza("Teste", pasta)])
            self.assertEqual(resultado.bytes_antes, 400)
            self.assertEqual(resultado.bytes_depois, 0)
            self.assertEqual(resultado.bytes_liberados, 400)
            self.assertEqual(resultado.arquivos_apagados, 2)
            self.assertEqual(resultado.arquivos_pulados, 0)
            self.assertEqual(selecionar_arquivos_apagaveis(pasta), [])

    def test_progresso_avisa_cada_alvo(self):
        with tempfile.TemporaryDirectory() as tmp:
            avisos = []
            executar_limpeza([AlvoLimpeza("Teste", Path(tmp))],
                              progresso=avisos.append)
            self.assertEqual(avisos, ["Teste"])

    def test_alvos_padrao_tem_temporarios_do_usuario(self):
        alvos = alvos_limpeza_segura()
        self.assertTrue(alvos)
        self.assertEqual(alvos[0].nome, "Temporários do usuário")
        caminhos = [str(a.caminho).lower() for a in alvos]
        self.assertEqual(len(caminhos), len(set(caminhos)))


if __name__ == "__main__":
    unittest.main()
