import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from app import updater
from app.updater import (
    ErroAtualizacao,
    Manifesto,
    baixar_atualizacao,
    parse_versao,
    sha256_bytes,
    verificar_atualizacao,
    versao_mais_nova,
)


def manifesto_dict(versao="0.9.0", conteudo=b"exe-fake"):
    return {
        "version": versao,
        "download_url": "https://exemplo.invalid/MiraCertaHub.exe",
        "sha256": hashlib.sha256(conteudo).hexdigest(),
        "notes": "Novidades",
        "published_at": "2026-12-17",
    }


class TestVersao(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(parse_versao("v1.2.3"), (1, 2, 3))
        self.assertEqual(parse_versao("0.9"), (0, 9))
        self.assertIsNone(parse_versao("beta"))
        self.assertIsNone(parse_versao("1..2"))

    def test_mais_nova(self):
        self.assertTrue(versao_mais_nova("0.9.0", "0.8.0"))
        self.assertTrue(versao_mais_nova("1.0", "0.9.9"))
        self.assertFalse(versao_mais_nova("0.8.0", "0.8.0"))
        self.assertFalse(versao_mais_nova("0.7.9", "0.8.0"))
        self.assertFalse(versao_mais_nova("lixo", "0.8.0"))


class TestManifesto(unittest.TestCase):
    def test_valido(self):
        m = Manifesto.de_dict(manifesto_dict())
        self.assertEqual(m.versao, "0.9.0")
        self.assertEqual(len(m.sha256), 64)

    def test_recusa_http_e_hash_ruim(self):
        dados = manifesto_dict()
        dados["download_url"] = "http://exemplo.invalid/MiraCertaHub.exe"
        with self.assertRaises(ErroAtualizacao):
            Manifesto.de_dict(dados)
        dados = manifesto_dict()
        dados["sha256"] = "abc"
        with self.assertRaises(ErroAtualizacao):
            Manifesto.de_dict(dados)


class TestVerificacao(unittest.TestCase):
    def test_sem_canal_mensagem_honesta(self):
        resultado = verificar_atualizacao("")
        self.assertEqual(resultado.estado, "sem_canal")
        self.assertIn("ainda não publicado", resultado.mensagem)

    def test_disponivel_e_atualizado(self):
        bruto = json.dumps(manifesto_dict("9.9.9")).encode()
        with mock.patch.object(updater, "_baixar_bytes", return_value=bruto):
            resultado = verificar_atualizacao(
                "https://exemplo.invalid/update.json", versao_atual="0.8.0")
        self.assertEqual(resultado.estado, "disponivel")

        bruto = json.dumps(manifesto_dict("0.8.0")).encode()
        with mock.patch.object(updater, "_baixar_bytes", return_value=bruto):
            resultado = verificar_atualizacao(
                "https://exemplo.invalid/update.json", versao_atual="0.8.0")
        self.assertEqual(resultado.estado, "atualizado")


class TestCanalPadrao(unittest.TestCase):
    """Etapa 2: canal padrão = manifesto das releases do GitHub."""

    URL_ESPERADA = (
        "https://github.com/mgabriesk8-byte/otimizador-pc"
        "/releases/latest/download/update-manifest.json")

    def test_url_padrao_configurada(self):
        self.assertEqual(updater.URL_MANIFESTO_PADRAO, self.URL_ESPERADA)

    def test_padrao_quando_sem_override(self):
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.dict("os.environ", {}, clear=True), \
                mock.patch.object(updater, "ARQUIVO_CONFIG",
                                  Path(tmp) / "update.json"):
            self.assertEqual(updater.url_manifesto_configurada(),
                             self.URL_ESPERADA)

    def test_ambiente_tem_prioridade(self):
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.dict(
                    "os.environ",
                    {updater.VARIAVEL_AMBIENTE: "https://env.exemplo/m.json"}), \
                mock.patch.object(updater, "ARQUIVO_CONFIG",
                                  Path(tmp) / "update.json"):
            self.assertEqual(updater.url_manifesto_configurada(),
                             "https://env.exemplo/m.json")

    def test_arquivo_config_tem_prioridade_sobre_padrao(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / "update.json"
            config.write_text(
                json.dumps({"manifest_url": "https://cfg.exemplo/m.json"}),
                encoding="utf-8")
            with mock.patch.dict("os.environ", {}, clear=True), \
                    mock.patch.object(updater, "ARQUIVO_CONFIG", config):
                self.assertEqual(updater.url_manifesto_configurada(),
                                 "https://cfg.exemplo/m.json")

    def test_manifesto_no_formato_do_workflow(self):
        # Formato exato que o release-windows.yml gera e anexa à release.
        dados = {
            "version": "1.1.0",
            "download_url": (
                "https://github.com/mgabriesk8-byte/otimizador-pc"
                "/releases/download/v1.1.0/MiraCertaHub.exe"),
            "sha256": hashlib.sha256(b"exe").hexdigest(),
            "notes": "Mira Certa Hub 1.1.0",
            "published_at": "2026-12-23",
        }
        manifesto = Manifesto.de_dict(dados)
        self.assertEqual(manifesto.versao, "1.1.0")
        self.assertTrue(
            manifesto.url_download.endswith("MiraCertaHub.exe"))
        self.assertEqual(manifesto.notas, "Mira Certa Hub 1.1.0")
        self.assertEqual(manifesto.publicado_em, "2026-12-23")
        bruto = json.dumps(dados).encode()
        with mock.patch.object(updater, "_baixar_bytes", return_value=bruto):
            resultado = verificar_atualizacao(
                updater.URL_MANIFESTO_PADRAO, versao_atual="1.0.0")
        self.assertEqual(resultado.estado, "disponivel")
        with mock.patch.object(updater, "_baixar_bytes", return_value=bruto):
            resultado = verificar_atualizacao(
                updater.URL_MANIFESTO_PADRAO, versao_atual="1.1.0")
        self.assertEqual(resultado.estado, "atualizado")
        self.assertIn("versão mais recente", resultado.mensagem)


class TestDownload(unittest.TestCase):
    def test_baixa_e_confere_hash(self):
        conteudo = b"exe-fake"
        manifesto = Manifesto.de_dict(manifesto_dict(conteudo=conteudo))
        with tempfile.TemporaryDirectory() as pasta, \
                mock.patch.object(updater, "_baixar_bytes", return_value=conteudo):
            caminho = baixar_atualizacao(manifesto, destino_dir=Path(pasta))
            self.assertEqual(caminho.read_bytes(), conteudo)
            self.assertEqual(sha256_bytes(conteudo), manifesto.sha256)

    def test_hash_errado_nao_mantem_arquivo(self):
        manifesto = Manifesto.de_dict(manifesto_dict(conteudo=b"esperado"))
        with tempfile.TemporaryDirectory() as pasta, \
                mock.patch.object(updater, "_baixar_bytes", return_value=b"adulterado"):
            with self.assertRaises(ErroAtualizacao):
                baixar_atualizacao(manifesto, destino_dir=Path(pasta))
            self.assertEqual(list(Path(pasta).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
