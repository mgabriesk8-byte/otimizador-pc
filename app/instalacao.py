"""Instalação de verdade via winget (Etapa 2, v1.1, só Windows).

Fluxo obrigatório do projeto: analisar → mostrar → confirmar →
aplicar. Este módulo só executa DEPOIS da confirmação na tela (quem
confirma é a interface); aqui cada programa é instalado um por vez,
com o resultado individual (sucesso/falha e código de saída).

Só entram itens do catálogo com ID oficial do winget. Item marcado
"site oficial" nunca ganha instalação por aqui. Nada roda escondido:
a interface mostra o progresso de cada programa.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from dataclasses import dataclass

from .programas_catalogo import ProgramaCatalogo


@dataclass
class ResultadoInstalacao:
    nome: str
    winget_id: str
    sucesso: bool
    codigo: int | None = None
    detalhe: str = ""

    def resumo(self) -> str:
        if self.sucesso:
            return f"✅ {self.nome}: instalado."
        codigo = f" (código {self.codigo})" if self.codigo is not None else ""
        return f"❌ {self.nome}: não instalou{codigo}. {self.detalhe}".strip()


def no_windows() -> bool:
    return sys.platform == "win32"


def winget_disponivel() -> bool:
    return no_windows() and shutil.which("winget") is not None


def _executar_padrao(argumentos: list[str]):
    """Executa o winget mostrando nada de janela de console no Windows."""
    kwargs: dict = {"capture_output": True, "text": True, "timeout": 900}
    if sys.platform == "win32":
        kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    return subprocess.run(argumentos, **kwargs)


def _ultima_linha(saida: str | None, limite: int = 160) -> str:
    linhas = [linha.strip() for linha in (saida or "").splitlines()
              if linha.strip()]
    return linhas[-1][:limite] if linhas else ""


def instalar_programas(itens: list[ProgramaCatalogo], progresso=None,
                       executar=None) -> list[ResultadoInstalacao]:
    """Instala um por vez; `progresso(resultado)` avisa a cada término."""
    executa = executar or _executar_padrao
    resultados: list[ResultadoInstalacao] = []
    for item in itens:
        argumentos = item.comando_instalar_args()
        if argumentos is None:
            resultado = ResultadoInstalacao(
                item.nome, "", False, None,
                "Sem ID do winget: baixar no site oficial.")
        else:
            try:
                processo = executa(argumentos)
                codigo = processo.returncode
                detalhe = "" if codigo == 0 else _ultima_linha(
                    getattr(processo, "stdout", "") or
                    getattr(processo, "stderr", ""))
                resultado = ResultadoInstalacao(
                    item.nome, item.winget_id or "", codigo == 0,
                    codigo, detalhe)
            except OSError as exc:
                resultado = ResultadoInstalacao(
                    item.nome, item.winget_id or "", False, None,
                    f"Não consegui rodar o winget: {exc}")
            except subprocess.TimeoutExpired:
                resultado = ResultadoInstalacao(
                    item.nome, item.winget_id or "", False, None,
                    "A instalação demorou demais e foi interrompida.")
        resultados.append(resultado)
        if progresso is not None:
            progresso(resultado)
    return resultados


def extrair_id_winget(comando: str) -> str | None:
    """Extrai o ID de um comando winget salvo (ex.: Central Desfazer)."""
    partes = comando.split()
    for indice, parte in enumerate(partes):
        if parte == "--id" and indice + 1 < len(partes):
            return partes[indice + 1]
    return None


def desinstalar_por_id(winget_id: str, nome: str = "",
                       executar=None) -> ResultadoInstalacao:
    """Desfaz uma instalação: winget uninstall do mesmo ID, um só item."""
    executa = executar or _executar_padrao
    argumentos = ["winget", "uninstall", "--id", winget_id, "-e",
                  "--accept-source-agreements"]
    rotulo = nome or winget_id
    try:
        processo = executa(argumentos)
        codigo = processo.returncode
        detalhe = "" if codigo == 0 else _ultima_linha(
            getattr(processo, "stdout", "") or
            getattr(processo, "stderr", ""))
        return ResultadoInstalacao(rotulo, winget_id, codigo == 0,
                                   codigo, detalhe)
    except OSError as exc:
        return ResultadoInstalacao(
            rotulo, winget_id, False, None,
            f"Não consegui rodar o winget: {exc}")
    except subprocess.TimeoutExpired:
        return ResultadoInstalacao(
            rotulo, winget_id, False, None,
            "A desinstalação demorou demais e foi interrompida.")
