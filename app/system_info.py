"""Meu PC e Inicialização — somente leitura, com fallback por sistema.

Usa biblioteca padrão; no Windows, lê registro de inicialização via
winreg (somente leitura). Nada aqui altera configuração.
"""

from __future__ import annotations

import os
import platform
import shutil
import sys
from pathlib import Path

from .core import Verificacao


def _gb(bytes_: float) -> float:
    return round(bytes_ / (1024 ** 3), 1)


def info_sistema() -> dict:
    disco = shutil.disk_usage(Path.home().anchor or "/")
    info = {
        "sistema": f"{platform.system()} {platform.release()}",
        "versao": platform.version(),
        "arquitetura": platform.machine(),
        "processador": platform.processor() or "não identificado",
        "nucleos_logicos": os.cpu_count(),
        "python": platform.python_version(),
        "disco_total_gb": _gb(disco.total),
        "disco_livre_gb": _gb(disco.free),
        "disco_livre_percentual": round(100 * disco.free / disco.total, 1)
        if disco.total else 0,
    }
    memoria = _memoria_total_gb()
    if memoria:
        info["memoria_total_gb"] = memoria
    return info


def _memoria_total_gb() -> float | None:
    if sys.platform.startswith("linux"):
        try:
            for linha in Path("/proc/meminfo").read_text().splitlines():
                if linha.startswith("MemTotal:"):
                    kb = int(linha.split()[1])
                    return _gb(kb * 1024)
        except (OSError, ValueError, IndexError):
            return None
    if sys.platform == "win32":
        try:
            import ctypes

            class Memoria(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong),
                    ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]

            estado = Memoria()
            estado.dwLength = ctypes.sizeof(Memoria)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(estado)):
                return _gb(estado.ullTotalPhys)
        except Exception:
            return None
    return None


def verificacoes_saude(info: dict | None = None,
                       itens_inicializacao: int | None = None) -> list[Verificacao]:
    """Verificações seguras da nota de saúde inicial."""
    info = info or info_sistema()
    verificacoes: list[Verificacao] = []

    livre = info.get("disco_livre_percentual", 0)
    if livre >= 20:
        estado, sugestao = "ok", ""
    elif livre >= 10:
        estado, sugestao = "atencao", "Libere espaço antes que o disco aperte."
    else:
        estado, sugestao = "problema", "Disco quase cheio: limpe temporários e arquivos grandes."
    verificacoes.append(Verificacao(
        nome="Espaço em disco", estado=estado, peso=30,
        detalhe=f"{info.get('disco_livre_gb')} GB livres de {info.get('disco_total_gb')} GB ({livre}%)",
        sugestao=sugestao,
    ))

    memoria = info.get("memoria_total_gb")
    if memoria is None:
        verificacoes.append(Verificacao(
            nome="Memória RAM", estado="desconhecido", peso=20,
            detalhe="Não foi possível ler a memória total neste sistema.",
        ))
    else:
        # 16 GB reais leem ~15,8 e 8 GB leem ~7,8 por reserva do sistema.
        estado = "ok" if memoria >= 15 else "atencao" if memoria >= 7 else "problema"
        verificacoes.append(Verificacao(
            nome="Memória RAM", estado=estado, peso=20,
            detalhe=f"{memoria} GB instalados",
            sugestao="" if estado == "ok" else "Para jogos atuais, 16 GB é o ponto confortável.",
        ))

    nucleos = info.get("nucleos_logicos") or 0
    estado = "ok" if nucleos >= 8 else "atencao" if nucleos >= 4 else "problema"
    verificacoes.append(Verificacao(
        nome="Processador", estado=estado, peso=20,
        detalhe=f"{nucleos} núcleos lógicos",
        sugestao="" if estado == "ok" else "Feche programas pesados antes de jogar.",
    ))

    if itens_inicializacao is None:
        verificacoes.append(Verificacao(
            nome="Inicialização", estado="desconhecido", peso=15,
            detalhe="Itens de inicialização não listados nesta leitura.",
        ))
    else:
        estado = "ok" if itens_inicializacao <= 8 else "atencao" if itens_inicializacao <= 15 else "problema"
        verificacoes.append(Verificacao(
            nome="Inicialização", estado=estado, peso=15,
            detalhe=f"{itens_inicializacao} itens abrem com o sistema",
            sugestao="" if estado == "ok" else "Revise o que abre junto e desative o que não precisa.",
        ))

    verificacoes.append(Verificacao(
        nome="Segurança do sistema", estado="desconhecido", peso=15,
        detalhe="Defender/Firewall/UAC: leitura detalhada entra na próxima etapa. "
                "Regra do Mira Certa Hub: nunca desligar proteção em nome de otimização.",
    ))
    return verificacoes


def listar_inicializacao() -> list[dict]:
    """Lista itens de inicialização somente leitura, quando possível."""
    if sys.platform == "win32":
        return _inicializacao_windows()
    if sys.platform.startswith("linux"):
        return _inicializacao_linux()
    return []


def _inicializacao_windows() -> list[dict]:
    itens: list[dict] = []
    try:
        import winreg
    except ImportError:
        return itens
    chaves = [
        (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run"),
        (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Run"),
    ]
    for raiz, caminho in chaves:
        try:
            with winreg.OpenKey(raiz, caminho) as chave:
                indice = 0
                while True:
                    try:
                        nome, comando, _ = winreg.EnumValue(chave, indice)
                    except OSError:
                        break
                    itens.append({"nome": nome, "comando": str(comando),
                                  "origem": caminho})
                    indice += 1
        except OSError:
            continue
    return itens


def _inicializacao_linux() -> list[dict]:
    pasta = Path.home() / ".config" / "autostart"
    if not pasta.is_dir():
        return []
    return [
        {"nome": arquivo.stem, "comando": str(arquivo), "origem": str(pasta)}
        for arquivo in sorted(pasta.glob("*.desktop"))
    ]


def resumo_meu_pc(info: dict | None = None) -> str:
    """Resumo compartilhável, sem dados pessoais."""
    info = info or info_sistema()
    linhas = [
        "Meu PC — Mira Certa Hub",
        f"Sistema: {info['sistema']} ({info['arquitetura']})",
        f"Processador: {info['processador']} · {info['nucleos_logicos']} núcleos lógicos",
    ]
    if info.get("memoria_total_gb"):
        linhas.append(f"Memória: {info['memoria_total_gb']} GB")
    linhas.append(
        f"Disco: {info['disco_livre_gb']} GB livres de {info['disco_total_gb']} GB "
        f"({info['disco_livre_percentual']}%)"
    )
    return "\n".join(linhas)
