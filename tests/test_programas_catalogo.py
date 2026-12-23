"""Testes do catálogo de programas por categorias (Etapa 1, v1.0)."""

import unittest

from app.programas_catalogo import (
    CATALOGO,
    categorias,
    plano_revisao,
    programas_da_categoria,
    todos_programas,
)


class TestCatalogoProgramas(unittest.TestCase):
    def test_categorias_decididas_existem(self):
        for categoria in ("Web", "Compactadores", "Games", "Básicos",
                          "Desenvolvedor"):
            self.assertIn(categoria, categorias())

    def test_toda_categoria_tem_itens(self):
        for categoria, itens in CATALOGO.items():
            self.assertTrue(itens, f"categoria vazia: {categoria}")

    def test_itens_tem_nome_e_descricao(self):
        for item in todos_programas():
            self.assertTrue(item.nome.strip())
            self.assertTrue(item.descricao.strip())

    def test_item_com_winget_tem_id_nao_vazio(self):
        for item in todos_programas():
            if item.fonte == "winget":
                self.assertIsNotNone(item.winget_id)
                self.assertTrue(item.winget_id.strip())
                self.assertIn(".", item.winget_id)
                comando = item.comando_winget()
                self.assertIsNotNone(comando)
                self.assertIn(item.winget_id, comando)

    def test_item_sem_id_marcado_site_oficial(self):
        for item in todos_programas():
            if item.winget_id is None:
                self.assertEqual(item.fonte, "site oficial")
                self.assertIsNone(item.comando_winget())

    def test_sem_nomes_duplicados(self):
        nomes = [item.nome for item in todos_programas()]
        self.assertEqual(len(nomes), len(set(nomes)))

    def test_programas_da_categoria_desconhecida(self):
        self.assertEqual(programas_da_categoria("Não existe"), [])

    def test_plano_revisao_mostra_comandos_sem_executar(self):
        selecionados = programas_da_categoria("Web")[:1]
        linhas = plano_revisao(selecionados)
        texto = "\n".join(linhas)
        self.assertIn("winget install --id", texto)
        # Etapa 2: instalar existe, mas só com confirmação na tela.
        self.assertIn("só acontece quando você confirmar", texto)

    def test_comandos_winget_args(self):
        item = programas_da_categoria("Compactadores")[0]  # 7-Zip
        args = item.comando_instalar_args()
        self.assertEqual(
            args,
            ["winget", "install", "--id", "7zip.7zip", "-e",
             "--accept-source-agreements", "--accept-package-agreements"])
        desinstalar = item.comando_desinstalar_args()
        self.assertEqual(desinstalar[:4],
                         ["winget", "uninstall", "--id", "7zip.7zip"])
        self.assertEqual(item.comando_winget(), " ".join(args))

    def test_item_site_oficial_sem_args(self):
        item = [i for i in programas_da_categoria("Compactadores")
                if i.winget_id is None][0]
        self.assertIsNone(item.comando_instalar_args())
        self.assertIsNone(item.comando_desinstalar_args())

    def test_plano_revisao_item_site_oficial(self):
        selecionados = [i for i in programas_da_categoria("Compactadores")
                        if i.winget_id is None]
        self.assertTrue(selecionados)
        texto = "\n".join(plano_revisao(selecionados))
        self.assertIn("site oficial", texto)


if __name__ == "__main__":
    unittest.main()
