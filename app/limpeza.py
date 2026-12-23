"""Limpeza real e segura de temporários (Etapa 2, v1.1).

Primeira ação de verdade do Hub, com o escopo travado no que é
seguro: SOMENTE arquivos temporários do usuário, temporários do
Windows e miniaturas/cache de ícones do Explorer. Nada de registro
do Windows, nada de Lixeira, nada fora dessas pastas.

Regra do projeto continua: analisar → mostrar → confirmar → aplicar.
E honestidade: arquivo temporário apagado NÃO volta — por isso a
limpeza entra na Central Desfazer só como histórico informativo,
nunca como ajuste desfazível.

As funções aceitam alvos injetáveis (lista de pastas) para serem
testáveis em qualquer sistema, sem tocar em pastas reais.
"""

from __future__ import annotations

import os
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

from .analysis import medir_pasta


@dataclass(frozen=True)
class AlvoLimpeza:
    nome: str
    caminho: Path


@dataclass(frozen=True)
class MedicaoAlvo:
    nome: str
    caminho: str
    arquivos: int
    bytes_estimados: int
    acessivel: bool = True


@dataclass
class ResultadoLimpeza:
    bytes_antes: int = 0
    bytes_depois: int = 0
    arquivos_apagados: int = 0
    arquivos_pulados: int = 0

    @property
    def bytes_liberados(self) -> int:
        """Espaço liberado de verdade: medido antes e depois."""
        return max(0, self.bytes_antes - self.bytes_depois)


def alvos_limpeza_segura() -> list[AlvoLimpeza]:
    """Pastas temporárias seguras para limpar, sem duplicar caminhos."""
    alvos: list[AlvoLimpeza] = []
    vistos: set[str] = set()

    def adicionar(nome: str, caminho: Path) -> None:
        chave = str(caminho).lower()
        if chave in vistos:
            return
        vistos.add(chave)
        alvos.append(AlvoLimpeza(nome, caminho))

    adicionar("Temporários do usuário", Path(tempfile.gettempdir()))
    if sys.platform == "win32":
        windows = Path(os.environ.get("SystemRoot", r"C:\Windows"))
        adicionar("Temporários do Windows", windows / "Temp")
        local = Path(os.environ.get(
            "LOCALAPPDATA", Path.home() / "AppData" / "Local"))
        adicionar("Miniaturas e cache de ícones",
                  local / "Microsoft" / "Windows" / "Explorer")
    return alvos


def medir_alvos(alvos: list[AlvoLimpeza]) -> list[MedicaoAlvo]:
    medicoes = []
    for alvo in alvos:
        arquivos, total, acessivel = medir_pasta(alvo.caminho)
        medicoes.append(MedicaoAlvo(
            nome=alvo.nome, caminho=str(alvo.caminho), arquivos=arquivos,
            bytes_estimados=total, acessivel=acessivel))
    return medicoes


def total_medicoes(medicoes: list[MedicaoAlvo]) -> int:
    return sum(m.bytes_estimados for m in medicoes if m.acessivel)


def selecionar_arquivos_apagaveis(caminho: Path) -> list[Path]:
    """Arquivos apagáveis dentro da pasta-alvo (sem seguir links).

    Só entra arquivo comum localizado dentro da própria pasta-alvo;
    links simbólicos e pastas ficam de fora. Pastas vazias não são
    removidas — a limpeza é só de arquivos.
    """
    selecionados: list[Path] = []
    if not caminho.exists():
        return selecionados
    try:
        for raiz, pastas, nomes in os.walk(caminho, followlinks=False):
            pastas[:] = [p for p in pastas
                         if not Path(raiz, p).is_symlink()]
            for nome in nomes:
                arquivo = Path(raiz, nome)
                try:
                    if arquivo.is_symlink():
                        continue
                except OSError:
                    continue
                selecionados.append(arquivo)
    except OSError:
        return selecionados
    return selecionados


def executar_limpeza(alvos: list[AlvoLimpeza], progresso=None) -> ResultadoLimpeza:
    """Apaga os arquivos dos alvos e mede o espaço liberado de verdade.

    Arquivo em uso ou sem permissão é pulado e contado — nunca força.
    `progresso(nome_do_alvo)` é chamado ao começar cada alvo.
    """
    resultado = ResultadoLimpeza(
        bytes_antes=total_medicoes(medir_alvos(alvos)))
    for alvo in alvos:
        if progresso is not None:
            progresso(alvo.nome)
        for arquivo in selecionar_arquivos_apagaveis(alvo.caminho):
            try:
                arquivo.unlink()
                resultado.arquivos_apagados += 1
            except OSError:
                resultado.arquivos_pulados += 1
    resultado.bytes_depois = total_medicoes(medir_alvos(alvos))
    return resultado
