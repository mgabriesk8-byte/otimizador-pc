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
        ram = f"Memória: {info['memoria_total_gb']} GB"
        if info.get("ram_tipo") or info.get("ram_pentes"):
            ram += " · " + " · ".join(str(p) for p in (
                info.get("ram_tipo"),
                f"{info['ram_pentes']} pentes" if info.get("ram_pentes") else None,
            ) if p)
        linhas.append(ram)
    if info.get("gpu"):
        gpu = f"Placa de vídeo: {info['gpu']}"
        if info.get("gpu_memoria_gb"):
            gpu += f" · {info['gpu_memoria_gb']} GB"
        linhas.append(gpu)
    if info.get("placa_mae"):
        linhas.append(f"Placa-mãe: {info['placa_mae']}")
    linhas.append(
        f"Disco: {info['disco_livre_gb']} GB livres de {info['disco_total_gb']} GB "
        f"({info['disco_livre_percentual']}%)"
    )
    linhas.append("Relatório sem nome, nome do PC, números de série ou senhas.")
    return "\n".join(linhas)


def _ler_registro(raiz_nome: str, caminho: str, valor: str):
    """Lê um valor do registro do Windows (somente leitura)."""
    if sys.platform != "win32":
        return None
    try:
        import winreg
        raiz = getattr(winreg, raiz_nome)
        with winreg.OpenKey(raiz, caminho) as chave:
            dado, _ = winreg.QueryValueEx(chave, valor)
            return dado
    except (ImportError, OSError, AttributeError):
        return None


def _texto(valor) -> str | None:
    if valor is None:
        return None
    texto = " ".join(str(valor).split()).strip()
    return texto or None


def _gpu_windows() -> dict:
    """Placa de vídeo pelo registro de drivers (somente leitura)."""
    if sys.platform != "win32":
        return {}
    try:
        import winreg
        base = (r"SYSTEM\CurrentControlSet\Control\Class"
                r"\{4d36e968-e325-11ce-bfc1-08002be10318}")
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, base) as chave:
            indice = 0
            while True:
                try:
                    sub = winreg.EnumKey(chave, indice)
                except OSError:
                    break
                indice += 1
                if not sub.isdigit():
                    continue
                caminho = base + "\\" + sub
                nome = _texto(_ler_registro(
                    "HKEY_LOCAL_MACHINE", caminho, "DriverDesc"))
                if not nome or "basic" in nome.lower():
                    continue
                memoria = None
                for campo in ("HardwareInformation.qwMemorySize",
                              "HardwareInformation.MemorySize"):
                    bruto = _ler_registro("HKEY_LOCAL_MACHINE", caminho, campo)
                    if isinstance(bruto, int) and bruto > 0:
                        memoria = _gb(bruto)
                        break
                    if isinstance(bruto, (bytes, bytearray)) and len(bruto) >= 4:
                        memoria = _gb(int.from_bytes(bruto[:8], "little"))
                        break
                return {"gpu": nome, "gpu_memoria_gb": memoria}
    except (ImportError, OSError):
        return {}
    return {}


_TIPOS_RAM = {0x18: "DDR3", 0x1A: "DDR4", 0x22: "DDR5", 0x23: "LPDDR5"}


def _ram_smbios(dados: bytes) -> dict:
    """Extrai tipo/pentes da tabela SMBIOS bruta (tipo 17)."""
    pentes = 0
    tipos: list[str] = []
    pos = 0
    while pos + 4 <= len(dados):
        tipo, tamanho = dados[pos], dados[pos + 1]
        if tamanho < 4 or pos + tamanho > len(dados):
            break
        if tipo == 17 and tamanho > 0x12:
            capacidade = int.from_bytes(dados[pos + 0x0C:pos + 0x0E], "little")
            if capacidade:
                pentes += 1
                nome_tipo = _TIPOS_RAM.get(dados[pos + 0x12])
                if nome_tipo and nome_tipo not in tipos:
                    tipos.append(nome_tipo)
        # pula a área de strings (termina em dois zeros)
        fim = dados.find(b"\x00\x00", pos + tamanho)
        if fim < 0:
            break
        pos = fim + 2
        if tipo == 127:
            break
    resultado: dict = {}
    if pentes:
        resultado["ram_pentes"] = pentes
    if tipos:
        resultado["ram_tipo"] = "/".join(tipos)
    return resultado


def _ram_windows() -> dict:
    if sys.platform != "win32":
        return {}
    try:
        import ctypes
        assinatura = 0x52534D42  # "RSMB" como DWORD da API do Windows
        tamanho = ctypes.windll.kernel32.GetSystemFirmwareTable(
            assinatura, 0, None, 0)
        if not tamanho:
            return {}
        buffer = ctypes.create_string_buffer(tamanho)
        lido = ctypes.windll.kernel32.GetSystemFirmwareTable(
            assinatura, 0, buffer, tamanho)
        if not lido:
            return {}
        # cabeçalho RawSMBIOSData: 8 bytes antes da tabela
        return _ram_smbios(buffer.raw[8:lido])
    except Exception:
        return {}


def info_detalhada() -> dict:
    """Hardware detalhado somente leitura, com fallbacks honestos."""
    info = info_sistema()
    if sys.platform == "win32":
        produto = _texto(_ler_registro(
            "HKEY_LOCAL_MACHINE",
            r"SOFTWARE\Microsoft\Windows NT\CurrentVersion", "ProductName"))
        exibicao = _texto(_ler_registro(
            "HKEY_LOCAL_MACHINE",
            r"SOFTWARE\Microsoft\Windows NT\CurrentVersion", "DisplayVersion"))
        build = _texto(_ler_registro(
            "HKEY_LOCAL_MACHINE",
            r"SOFTWARE\Microsoft\Windows NT\CurrentVersion", "CurrentBuild"))
        if produto:
            # O registro mantém "Windows 10" em builds do Windows 11.
            if build and build.isdigit() and int(build) >= 22000:
                produto = produto.replace("Windows 10", "Windows 11")
            info["sistema"] = produto
        detalhes = " · ".join(p for p in (
            "64 bits" if "64" in str(info.get("arquitetura", "")) else None,
            f"versão {exibicao}" if exibicao else None,
            f"build {build}" if build else None) if p)
        info["sistema_detalhe"] = detalhes
        cpu = _texto(_ler_registro(
            "HKEY_LOCAL_MACHINE",
            r"HARDWARE\DESCRIPTION\System\CentralProcessor\0",
            "ProcessorNameString"))
        if cpu:
            info["processador"] = cpu.replace("(R)", "").replace("(TM)", "")
        fabricante = _texto(_ler_registro(
            "HKEY_LOCAL_MACHINE", r"HARDWARE\DESCRIPTION\System\BIOS",
            "BaseBoardManufacturer"))
        modelo = _texto(_ler_registro(
            "HKEY_LOCAL_MACHINE", r"HARDWARE\DESCRIPTION\System\BIOS",
            "BaseBoardProduct"))
        bios = _texto(_ler_registro(
            "HKEY_LOCAL_MACHINE", r"HARDWARE\DESCRIPTION\System\BIOS",
            "BIOSVersion"))
        if fabricante or modelo:
            info["placa_mae"] = " ".join(p for p in (fabricante, modelo) if p)
        if bios:
            info["bios"] = bios
        info.update(_gpu_windows())
        info.update(_ram_windows())
    info.setdefault("gpu", None)
    info.setdefault("placa_mae", None)
    info["unidade_principal"] = str(Path.home().anchor or "/")
    return info


def desempenho_agora() -> dict:
    """Uso atual de CPU/RAM somente leitura, quando der para ler."""
    resultado: dict = {"cpu_percentual": None, "ram_percentual": None}
    if sys.platform != "win32":
        return resultado
    try:
        import ctypes
        import time

        class ArquivoTempo(ctypes.Structure):
            _fields_ = [("baixo", ctypes.c_ulong), ("alto", ctypes.c_ulong)]

        def tempos():
            ocioso, kernel, usuario = (ArquivoTempo(), ArquivoTempo(),
                                       ArquivoTempo())
            ok = ctypes.windll.kernel32.GetSystemTimes(
                ctypes.byref(ocioso), ctypes.byref(kernel),
                ctypes.byref(usuario))
            if not ok:
                return None
            conv = lambda t: (t.alto << 32) | t.baixo  # noqa: E731
            return conv(ocioso), conv(kernel) + conv(usuario)

        antes = tempos()
        time.sleep(0.25)
        depois = tempos()
        if antes and depois:
            total = depois[1] - antes[1]
            ocioso = depois[0] - antes[0]
            if total > 0:
                resultado["cpu_percentual"] = round(
                    100 * (1 - ocioso / total), 1)
    except Exception:
        pass
    memoria = _memoria_total_gb()
    if memoria:
        resultado["ram_total_gb"] = memoria
    return resultado
