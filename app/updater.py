"""Atualização segura do Mira Certa Hub.

Fluxo combinado: mudança publicada -> botão "Verificar atualização"
lê um manifesto público -> mostra a novidade -> só baixa após
confirmação do usuário -> confere o SHA-256 antes de abrir o
instalador/atualizador. Nada de atualização silenciosa como padrão
e nenhum token embutido no aplicativo.

Canal (Etapa 2, v1.1): o manifesto padrão é o `update-manifest.json`
anexado às releases do GitHub do projeto (gerado pelo workflow
`release-windows.yml` a cada release de tag `v*`). A URL com
`releases/latest/download/...` sempre aponta para a release mais
recente. Pré-requisito: versão nova precisa sair como RELEASE DE
TAG — build por workflow_dispatch gera só artefato, sem manifesto.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

from . import __version__

# Manifesto público padrão: o update-manifest.json da release mais
# recente no GitHub (o workflow anexa esse arquivo às releases de
# tag, junto do MiraCertaHub.exe). Overrides, nesta ordem, têm
# prioridade sobre o padrão: variável de ambiente
# MIRA_CERTA_UPDATE_MANIFEST_URL, depois
# ~/.mira-certa-hub/update.json {"manifest_url": "https://..."}.
URL_MANIFESTO_PADRAO = (
    "https://github.com/mgabriesk8-byte/otimizador-pc"
    "/releases/latest/download/update-manifest.json"
)
VARIAVEL_AMBIENTE = "MIRA_CERTA_UPDATE_MANIFEST_URL"
ARQUIVO_CONFIG = Path.home() / ".mira-certa-hub" / "update.json"
PASTA_DOWNLOADS = Path.home() / ".mira-certa-hub" / "updates"

_SHA256_RE = re.compile(r"^[0-9a-fA-F]{64}$")


class ErroAtualizacao(Exception):
    """Erro tratável do canal de atualização (mensagem para o usuário)."""


@dataclass(frozen=True)
class Manifesto:
    versao: str
    url_download: str
    sha256: str
    notas: str = ""
    publicado_em: str = ""

    @classmethod
    def de_dict(cls, dados: object) -> "Manifesto":
        if not isinstance(dados, dict):
            raise ErroAtualizacao("Manifesto de atualização inválido.")
        versao = str(dados.get("version") or dados.get("versao") or "").strip()
        url = str(dados.get("download_url") or dados.get("url_download") or "").strip()
        sha = str(dados.get("sha256") or "").strip().lower()
        notas = str(dados.get("notes") or dados.get("notas") or "").strip()
        publicado = str(dados.get("published_at") or dados.get("publicado_em") or "").strip()
        if not versao or parse_versao(versao) is None:
            raise ErroAtualizacao("Manifesto sem versão válida.")
        if urlparse(url).scheme != "https" or not urlparse(url).netloc:
            raise ErroAtualizacao("Manifesto sem URL de download HTTPS válida.")
        if not _SHA256_RE.match(sha):
            raise ErroAtualizacao("Manifesto sem SHA-256 válido; download recusado.")
        return cls(versao=versao, url_download=url, sha256=sha,
                   notas=notas, publicado_em=publicado)


@dataclass(frozen=True)
class ResultadoVerificacao:
    estado: str  # "sem_canal" | "atualizado" | "disponivel"
    versao_atual: str
    manifesto: Manifesto | None = None
    mensagem: str = ""


def parse_versao(texto: str) -> tuple[int, ...] | None:
    """'v1.2.3' -> (1, 2, 3); inválido -> None."""
    limpo = str(texto).strip().lstrip("vV")
    partes = limpo.split(".")
    if not partes or any(not p.isdigit() for p in partes):
        return None
    return tuple(int(p) for p in partes)


def versao_mais_nova(candidata: str, atual: str = __version__) -> bool:
    nova, velha = parse_versao(candidata), parse_versao(atual)
    if nova is None or velha is None:
        return False
    tamanho = max(len(nova), len(velha))
    nova += (0,) * (tamanho - len(nova))
    velha += (0,) * (tamanho - len(velha))
    return nova > velha


def url_manifesto_configurada() -> str:
    do_ambiente = os.environ.get(VARIAVEL_AMBIENTE, "").strip()
    if do_ambiente:
        return do_ambiente
    try:
        dados = json.loads(ARQUIVO_CONFIG.read_text(encoding="utf-8"))
        url = str(dados.get("manifest_url") or "").strip()
        if url:
            return url
    except (OSError, ValueError, AttributeError):
        pass
    return URL_MANIFESTO_PADRAO


def _baixar_bytes(url: str, limite: int, timeout: float = 20.0) -> bytes:
    if urlparse(url).scheme != "https":
        raise ErroAtualizacao("Só aceito atualização por HTTPS.")
    requisicao = urllib.request.Request(
        url, headers={"User-Agent": f"MiraCertaHub/{__version__}"})
    with urllib.request.urlopen(requisicao, timeout=timeout) as resposta:
        dados = resposta.read(limite + 1)
    if len(dados) > limite:
        raise ErroAtualizacao("Arquivo de atualização maior que o limite seguro.")
    return dados


def verificar_atualizacao(url_manifesto: str | None = None,
                          versao_atual: str = __version__) -> ResultadoVerificacao:
    url = (url_manifesto if url_manifesto is not None
           else url_manifesto_configurada()).strip()
    if not url:
        return ResultadoVerificacao(
            estado="sem_canal", versao_atual=versao_atual,
            mensagem=("Canal de atualização ainda não publicado. "
                      "Quando a Mira Certa publicar a release, este botão "
                      "vai mostrar a novidade aqui."))
    try:
        bruto = _baixar_bytes(url, limite=256 * 1024)
        manifesto = Manifesto.de_dict(json.loads(bruto.decode("utf-8")))
    except ErroAtualizacao:
        raise
    except Exception as exc:  # rede, JSON, timeout: mensagem simples
        raise ErroAtualizacao(f"Não consegui ler o manifesto de atualização: {exc}") from exc
    if versao_mais_nova(manifesto.versao, versao_atual):
        return ResultadoVerificacao(
            estado="disponivel", versao_atual=versao_atual, manifesto=manifesto,
            mensagem=f"Versão {manifesto.versao} disponível (você está na {versao_atual}).")
    return ResultadoVerificacao(
        estado="atualizado", versao_atual=versao_atual, manifesto=manifesto,
        mensagem=f"Você está na versão mais recente ({versao_atual}).")


def sha256_bytes(dados: bytes) -> str:
    return hashlib.sha256(dados).hexdigest()


def sha256_arquivo(caminho: Path) -> str:
    resumo = hashlib.sha256()
    with open(caminho, "rb") as arquivo:
        for bloco in iter(lambda: arquivo.read(1024 * 1024), b""):
            resumo.update(bloco)
    return resumo.hexdigest()


def baixar_atualizacao(manifesto: Manifesto, destino_dir: Path | None = None,
                       limite: int = 300 * 1024 * 1024) -> Path:
    """Baixa e só mantém o arquivo se o SHA-256 conferir."""
    pasta = destino_dir or PASTA_DOWNLOADS
    pasta.mkdir(parents=True, exist_ok=True)
    nome = Path(urlparse(manifesto.url_download).path).name or "MiraCertaHub-update.exe"
    if not nome.lower().endswith((".exe", ".msi", ".zip")):
        raise ErroAtualizacao("Tipo de arquivo de atualização não reconhecido.")
    destino = pasta / nome
    dados = _baixar_bytes(manifesto.url_download, limite=limite, timeout=120.0)
    if sha256_bytes(dados) != manifesto.sha256:
        raise ErroAtualizacao(
            "O arquivo baixado não confere com o SHA-256 do manifesto. "
            "Nada foi executado; tente de novo ou avise a Mira Certa.")
    destino.write_bytes(dados)
    if sha256_arquivo(destino) != manifesto.sha256:
        destino.unlink(missing_ok=True)
        raise ErroAtualizacao("Falha ao conferir o arquivo salvo; nada foi executado.")
    return destino


def abrir_instalador(caminho: Path) -> None:
    """Abre o instalador já verificado. Só chamar após confirmação."""
    if os.name == "nt":
        os.startfile(str(caminho))  # noqa: S606 - caminho verificado por hash
    else:
        raise ErroAtualizacao(
            f"Instalador salvo em {caminho}; abra manualmente neste sistema.")
