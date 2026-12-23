"""Testes da instalação via winget (Etapa 2, v1.1).

Nenhum winget de verdade roda: o executor é injetado (fake) e só
conferimos os argumentos montados e o tratamento dos resultados.
"""

import unittest
from types import SimpleNamespace

from app.instalacao import (
    desinstalar_por_id,
    extrair_id_winget,
    instalar_programas,
)
from app.programas_catalogo import programas_da_categoria


def _executor_falso(codigos):
    """Devolve (função, chamadas) com códigos de saída em sequência."""
    chamadas = []

    def executar(argumentos):
        chamadas.append(list(argumentos))
        codigo = codigos[len(chamadas) - 1]
        return SimpleNamespace(returncode=codigo,
                               stdout="ok" if codigo == 0 else "falhou",
                               stderr="")

    return executar, chamadas


class TestInstalar(unittest.TestCase):
    def test_monta_comando_e_instala_um_por_vez(self):
        itens = programas_da_categoria("Web")[:2]
        executar, chamadas = _executor_falso([0, 0])
        resultados = instalar_programas(itens, executar=executar)
        self.assertEqual(len(chamadas), 2)
        self.assertEqual(
            chamadas[0],
            ["winget", "install", "--id", "Mozilla.Firefox", "-e",
             "--accept-source-agreements", "--accept-package-agreements"])
        self.assertTrue(all(r.sucesso for r in resultados))

    def test_falha_de_um_nao_para_os_outros(self):
        itens = programas_da_categoria("Web")[:2]
        executar, _ = _executor_falso([1, 0])
        progresso = []
        resultados = instalar_programas(
            itens, progresso=progresso.append, executar=executar)
        self.assertFalse(resultados[0].sucesso)
        self.assertEqual(resultados[0].codigo, 1)
        self.assertTrue(resultados[1].sucesso)
        self.assertEqual(len(progresso), 2)

    def test_item_site_oficial_nao_executa(self):
        item = [i for i in programas_da_categoria("Compactadores")
                if i.winget_id is None][0]
        executar, chamadas = _executor_falso([0])
        resultados = instalar_programas([item], executar=executar)
        self.assertEqual(chamadas, [])
        self.assertFalse(resultados[0].sucesso)

    def test_executor_com_erro_de_sistema(self):
        def executar(_argumentos):
            raise OSError("winget não encontrado")

        item = programas_da_categoria("Web")[0]
        resultados = instalar_programas([item], executar=executar)
        self.assertFalse(resultados[0].sucesso)
        self.assertIsNone(resultados[0].codigo)


class TestDesinstalar(unittest.TestCase):
    def test_extrair_id_do_comando_salvo(self):
        comando = ("winget uninstall --id 7zip.7zip -e "
                   "--accept-source-agreements")
        self.assertEqual(extrair_id_winget(comando), "7zip.7zip")
        self.assertIsNone(extrair_id_winget("winget uninstall"))
        self.assertIsNone(extrair_id_winget(""))

    def test_desinstalar_por_id_monta_comando(self):
        executar, chamadas = _executor_falso([0])
        resultado = desinstalar_por_id("7zip.7zip", nome="7-Zip",
                                       executar=executar)
        self.assertTrue(resultado.sucesso)
        self.assertEqual(
            chamadas[0],
            ["winget", "uninstall", "--id", "7zip.7zip", "-e",
             "--accept-source-agreements"])


if __name__ == "__main__":
    unittest.main()
