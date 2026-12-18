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
