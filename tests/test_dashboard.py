"""Testes da lógica pura da dashboard v0.3."""

import unittest
from datetime import date

from app.core import Verificacao
from app.dashboard import (
    INDICACOES,
    arco_nota,
    cor_estado,
    indicacao_do_dia,
    montar_dashboard,
)


def _info():
    return {
        "processador": "CPU de teste",
        "nucleos_logicos": 16,
        "memoria_total_gb": 31.2,
        "disco_total_gb": 1000.0,
        "disco_livre_gb": 250.0,
        "disco_livre_percentual": 25.0,
    }


def _verificacoes():
    return [
        Verificacao("Espaço em disco", "ok", peso=30, detalhe="250 GB livres"),
        Verificacao("Memória RAM", "ok", peso=20, detalhe="31,2 GB"),
        Verificacao("Processador", "ok", peso=20, detalhe="16 núcleos"),
        Verificacao("Inicialização", "atencao", peso=15, detalhe="12 itens",
                    sugestao="Revise o que abre junto."),
        Verificacao("Segurança do sistema", "desconhecido", peso=15),
    ]


class TestDashboard(unittest.TestCase):
    def test_arco_nota_limites(self):
        self.assertEqual(arco_nota(0), 0.0)
        self.assertEqual(arco_nota(50), 135.0)
        self.assertEqual(arco_nota(100), 270.0)
        self.assertEqual(arco_nota(150), 270.0)
        self.assertEqual(arco_nota(-10), 0.0)

    def test_indicacao_do_dia_rotaciona_e_e_estavel(self):
        hoje = date(2026, 12, 17)
        self.assertEqual(indicacao_do_dia(hoje), indicacao_do_dia(hoje))
        self.assertIn(indicacao_do_dia(hoje), INDICACOES)
        semana = {indicacao_do_dia(date(2026, 12, dia)) for dia in range(14, 21)}
        self.assertGreater(len(semana), 1)

    def test_montar_dashboard_cartoes_e_atencao(self):
        dados = montar_dashboard(_info(), _verificacoes(), 12, hoje=date(2026, 12, 17))
        self.assertEqual([c.titulo for c in dados.cartoes],
                         ["Processador", "Memória RAM", "Disco", "Inicialização"])
        self.assertTrue(all(0.0 <= c.fracao <= 1.0 for c in dados.cartoes))
        disco = dados.cartoes[2]
        self.assertAlmostEqual(disco.fracao, 0.75)
        self.assertEqual([v.nome for v in dados.atencao],
                         ["Inicialização", "Segurança do sistema"])
        self.assertEqual(dados.arco_graus, arco_nota(dados.nota))
        self.assertTrue(dados.indicacao)

    def test_montar_dashboard_sem_dados_nao_quebra(self):
        dados = montar_dashboard({}, [], 0, hoje=date(2026, 12, 17))
        self.assertEqual(dados.nota, 0)
        self.assertEqual(len(dados.cartoes), 4)
        self.assertEqual(dados.atencao, [])

    def test_cor_estado_conhecidos_e_padrao(self):
        self.assertEqual(cor_estado("ok"), "#2f7df6")
        self.assertEqual(cor_estado("problema"), "#ff5a6e")
        self.assertEqual(cor_estado("qualquer"), "#b8a9d9")


if __name__ == "__main__":
    unittest.main()


class TestVisualV04(unittest.TestCase):
    def test_medidor_png_valido_e_suave(self):
        import base64

        from app.gui import medidor_png_b64

        png = base64.b64decode(medidor_png_b64(96, "#2563eb", "#38bdf8"))
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertGreater(len(png), 1000)

    def test_asset_teczinho_png(self):
        import base64

        from app.assets import TECZINHO_PNG_B64

        png = base64.b64decode(TECZINHO_PNG_B64)
        self.assertTrue(png.startswith(b"\x89PNG"))

    def test_temas_claro_e_escuro_completos(self):
        from app.gui import TEMAS

        self.assertEqual(set(TEMAS), {"claro", "escuro"})
        self.assertEqual(set(TEMAS["claro"]), set(TEMAS["escuro"]))
        self.assertEqual(TEMAS["claro"]["CABECALHO"], "#ffffff")


class TestIconesV05(unittest.TestCase):
    def test_todas_secoes_tem_icone_png_transparente(self):
        import base64

        from app.gui import SECOES
        from app.icons import SECOES_COM_ICONE, icone_png_b64

        self.assertEqual(tuple(SECOES), SECOES_COM_ICONE)
        for secao in SECOES:
            for cor in ("#c9b8f5", "#7dd3fc"):
                png = base64.b64decode(icone_png_b64(secao, cor))
                self.assertTrue(png.startswith(b"\x89PNG"), secao)
                # IHDR: largura/altura 44 e tipo de cor 6 (RGBA, com alfa)
                self.assertEqual(png[16:24], (44).to_bytes(4, "big") + (44).to_bytes(4, "big"))
                self.assertEqual(png[25], 6)

    def test_icone_secao_desconhecida_falha(self):
        from app.icons import icone_png_b64

        with self.assertRaises(ValueError):
            icone_png_b64("Inexistente", "#ffd21f")


class TestVisualV06(unittest.TestCase):
    def test_azul_e_cor_de_acao_e_ok(self):
        from app.gui import AZUL, AZUL_ATIVO, AZUL_CLARO

        self.assertEqual(cor_estado("ok"), "#2f7df6")
        self.assertEqual(cor_estado("Seguro"), "#2f7df6")
        # amarelo não é mais cor de botão/ativo, só selo de atenção
        self.assertNotEqual(AZUL_ATIVO, "#ffd21f")
        # Etapa 2: azul de ação mais saturado/definido (feedback do
        # Marcos: a v1.0 ficou "lavada") — #1d4ed8 -> #0284c7.
        self.assertEqual(AZUL, "#1d4ed8")
        self.assertEqual(AZUL_CLARO, "#0284c7")

    def test_medidor_degrade_difere_do_solido(self):
        from app.gui import medidor_png_b64

        degrade = medidor_png_b64(96, "#2563eb", "#38bdf8")
        solido = medidor_png_b64(96, "#2563eb")
        self.assertNotEqual(degrade, solido)

    def test_versao_12(self):
        from app import __version__

        self.assertEqual(__version__, "1.2.0")

    def test_botao_degrade_png_transparente(self):
        import base64

        from app.gui import botao_png_b64

        png = base64.b64decode(botao_png_b64(140, 36, "#2563eb", "#38bdf8"))
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(png[25], 6)  # RGBA


class TestMeuPcDetalhado(unittest.TestCase):
    def test_ram_smbios_ddr5_dois_pentes(self):
        from app.system_info import _ram_smbios
        def pente():
            dados = bytearray(0x20)
            dados[0], dados[1] = 17, 0x20
            dados[0x0C:0x0E] = (16384).to_bytes(2, "little")
            dados[0x12] = 0x22  # DDR5
            return bytes(dados) + b"DIMM\x00\x00"
        self.assertEqual(_ram_smbios(pente() + pente()),
                         {"ram_pentes": 2, "ram_tipo": "DDR5"})
        self.assertEqual(_ram_smbios(b""), {})

    def test_resumo_detalhado_sem_dados_pessoais(self):
        from app.system_info import resumo_meu_pc
        texto = resumo_meu_pc({
            "sistema": "Windows 11 Pro", "arquitetura": "AMD64",
            "processador": "AMD Ryzen 7", "nucleos_logicos": 16,
            "memoria_total_gb": 31.2, "ram_tipo": "DDR5", "ram_pentes": 2,
            "gpu": "NVIDIA GeForce RTX 4070", "gpu_memoria_gb": 12.0,
            "placa_mae": "ASUS TUF", "disco_livre_gb": 220.9,
            "disco_total_gb": 952.8, "disco_livre_percentual": 23.2,
        })
        for trecho in ("DDR5", "2 pentes", "RTX 4070", "ASUS TUF",
                       "sem nome"):
            self.assertIn(trecho, texto)


class TestVisualV08(unittest.TestCase):
    def test_teczinho_tamanho_exato_sem_subsample(self):
        import base64

        from app.assets import TECZINHO_PNG_B64, TECZINHO_TAMANHO

        png = base64.b64decode(TECZINHO_PNG_B64)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(TECZINHO_TAMANHO, 124)
        # IHDR: 124x124 RGBA; exibido 1:1, sem redução no Tkinter
        self.assertEqual(png[16:24], (124).to_bytes(4, "big") + (124).to_bytes(4, "big"))
        self.assertEqual(png[25], 6)

    def test_sem_arco_em_volta_do_mascote(self):
        from pathlib import Path

        gui = Path("app/gui.py").read_text(encoding="utf-8")
        self.assertNotIn("arco_mascote", gui)
        self.assertNotIn("subsample(3, 3)", gui)


class TestVisualEtapa3(unittest.TestCase):
    """Etapa 3 (v1.2): menu roxo profundo, sombra em camadas, definição."""

    def test_menu_claro_roxo_profundo_e_pill_branca(self):
        from app.gui import TEMAS

        claro = TEMAS["claro"]
        # menu escuro saturado, texto branco e item ativo em pill
        # branca — é o contraste que a v1.1 não tinha
        self.assertEqual(claro["MENU"], "#4c1d95")
        self.assertEqual(claro["MENU_TOPO"], "#6d28d9")
        self.assertEqual(claro["TEXTO_MENU"], "#ffffff")
        self.assertEqual(claro["MENU_ATIVO"], "#ffffff")
        self.assertEqual(claro["MENU_HOVER"], "#5b21b6")

    def test_fundo_quase_branco_e_sombra_em_duas_camadas(self):
        from app.gui import TEMAS

        claro = TEMAS["claro"]
        self.assertEqual(claro["FUNDO"], "#f6f4fc")
        # camada firme mais presente que a suave: é o que separa o
        # cartão branco do fundo quase branco
        self.assertEqual(claro["SOMBRA"], "#c3b2e8")
        self.assertEqual(claro["SOMBRA_SUAVE"], "#e0d7f7")
        self.assertNotEqual(claro["SOMBRA"], claro["SOMBRA_SUAVE"])

    def test_novas_chaves_nos_dois_temas(self):
        from app.gui import TEMAS

        for chave in ("MENU_TOPO", "MENU_MUTED", "SOMBRA_SUAVE"):
            self.assertIn(chave, TEMAS["claro"])
            self.assertIn(chave, TEMAS["escuro"])

    def test_degrade_vertical_png_valido(self):
        import base64

        from app.gui import degrade_vertical_png_b64

        png = base64.b64decode(degrade_vertical_png_b64(216, 198, "#6d28d9", "#4c1d95"))
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(png[16:24], (216).to_bytes(4, "big") + (198).to_bytes(4, "big"))
        self.assertEqual(png[25], 2)  # RGB opaco

    def test_selo_desconhecido_legivel(self):
        # Etapa 3: selo "desconhecido" com texto branco precisa de
        # fundo mais fechado que o lilás lavado #b8a9d9
        self.assertEqual(cor_estado("desconhecido"), "#8a74c4")
