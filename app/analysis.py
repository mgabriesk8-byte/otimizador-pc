"""Análises somente leitura da v0.2 do Mira Certa Hub.

Nada aqui apaga, instala, desinstala ou altera configuração. Os módulos
apenas leem metadados/tamanhos, classificam itens e medem desempenho leve.
O único arquivo gravado é o histórico local do benchmark, na pasta do app.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

# ---------------------------------------------------------------------------
# Utilidades puras (testáveis)
# ---------------------------------------------------------------------------


def formatar_bytes(valor: float) -> str:
    unidades = ["B", "KB", "MB", "GB", "TB"]
    tamanho = float(max(0, valor))
    for unidade in unidades:
        if tamanho < 1024 or unidade == unidades[-1]:
            if unidade == "B":
                return f"{int(tamanho)} B"
            return f"{tamanho:.1f} {unidade}".replace(".", ",")
        tamanho /= 1024
    return f"{tamanho:.1f} TB"


@dataclass
class CategoriaLimpeza:
    nome: str
    caminho: str
    arquivos: int = 0
    bytes_estimados: int = 0
    acessivel: bool = True

    def resumo(self) -> str:
        if not self.acessivel:
            return f"{self.nome}: sem acesso de leitura nesta conta"
        return (
            f"{self.nome}: {formatar_bytes(self.bytes_estimados)} "
            f"em {self.arquivos} arquivos (estimativa, nada apagado)"
        )


def medir_pasta(caminho: Path, limite_arquivos: int = 20000) -> tuple[int, int, bool]:
    """Conta arquivos e soma tamanhos sem seguir links simbólicos."""
    if not caminho.exists():
        return 0, 0, True
    arquivos = 0
    total = 0
    try:
        for raiz, pastas, nomes in os.walk(caminho, followlinks=False):
            pastas[:] = [p for p in pastas if not Path(raiz, p).is_symlink()]
            for nome in nomes:
                if arquivos >= limite_arquivos:
                    return arquivos, total, True
                arquivo = Path(raiz, nome)
                try:
                    if arquivo.is_symlink():
                        continue
                    total += arquivo.stat().st_size
                    arquivos += 1
                except OSError:
                    continue
    except OSError:
        return arquivos, total, False
    return arquivos, total, True


def _pastas_limpeza_conhecidas() -> list[tuple[str, Path]]:
    if sys.platform == "win32":
        local = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData/Local"))
        windows = Path(os.environ.get("SystemRoot", r"C:\Windows"))
        return [
            ("Temporários do usuário", Path(tempfile.gettempdir())),
            ("Cache local de aplicativos", local / "Temp"),
            ("Temporários do Windows", windows / "Temp"),
            ("Cache do Windows Update (download)", windows / "SoftwareDistribution/Download"),
            ("Relatórios de erro do Windows", local / "Microsoft/Windows/WER"),
        ]
    return [
        ("Temporários do sistema", Path(tempfile.gettempdir())),
        ("Cache do usuário", Path.home() / ".cache"),
    ]


def analisar_limpeza(pastas: list[tuple[str, Path]] | None = None) -> list[CategoriaLimpeza]:
    resultado = []
    vistos: set[str] = set()
    for nome, caminho in pastas or _pastas_limpeza_conhecidas():
        chave = str(caminho).lower()
        if chave in vistos:
            continue
        vistos.add(chave)
        arquivos, total, acessivel = medir_pasta(caminho)
        resultado.append(CategoriaLimpeza(nome, str(caminho), arquivos, total, acessivel))
    return resultado


def total_limpeza(categorias: list[CategoriaLimpeza]) -> int:
    return sum(c.bytes_estimados for c in categorias if c.acessivel)


# ---------------------------------------------------------------------------
# Inicialização com selos
# ---------------------------------------------------------------------------

_PALAVRAS_ESSENCIAIS = (
    "security", "defender", "antivirus", "kaspersky", "realtek", "nvidia",
    "amd", "intel", "audio", "driver", "windows security",
)
_PALAVRAS_OPCIONAIS = (
    "spotify", "discord", "steam", "epic", "origin", "ea app", "teams",
    "skype", "zoom", "onedrive", "adobe", "office", "whatsapp", "telegram",
    "chrome", "edge", "update", "updater", "launcher",
)


def selo_inicializacao(nome: str) -> str:
    texto = nome.lower()
    if any(palavra in texto for palavra in _PALAVRAS_ESSENCIAIS):
        return "Manter"
    if any(palavra in texto for palavra in _PALAVRAS_OPCIONAIS):
        return "Opcional"
    return "Revisar"


def inicializacao_com_selos(itens: list[dict]) -> list[dict]:
    return [{**item, "selo": selo_inicializacao(str(item.get("nome", "")))} for item in itens]


# ---------------------------------------------------------------------------
# Programas instalados (somente leitura)
# ---------------------------------------------------------------------------


@dataclass
class ProgramaInstalado:
    nome: str
    versao: str = ""
    editor: str = ""

    def resumo(self) -> str:
        partes = [self.nome]
        if self.versao:
            partes.append(f"v{self.versao}")
        if self.editor:
            partes.append(f"({self.editor})")
        return " ".join(partes)


def organizar_programas(programas: list[ProgramaInstalado]) -> list[ProgramaInstalado]:
    unicos: dict[str, ProgramaInstalado] = {}
    for programa in programas:
        nome = programa.nome.strip()
        if not nome:
            continue
        chave = nome.lower()
        atual = unicos.get(chave)
        if atual is None or (not atual.versao and programa.versao):
            unicos[chave] = ProgramaInstalado(nome, programa.versao.strip(), programa.editor.strip())
    return sorted(unicos.values(), key=lambda p: p.nome.lower())


def listar_programas(limite: int = 300) -> list[ProgramaInstalado]:
    if sys.platform == "win32":
        programas = _programas_windows()
    elif sys.platform.startswith("linux"):
        programas = _programas_linux()
    else:
        programas = []
    return organizar_programas(programas)[:limite]


def _programas_windows() -> list[ProgramaInstalado]:
    try:
        import winreg
    except ImportError:
        return []
    programas: list[ProgramaInstalado] = []
    chaves = [
        (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Uninstall"),
        (winreg.HKEY_LOCAL_MACHINE, r"Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
        (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Uninstall"),
    ]
    for raiz, caminho in chaves:
        try:
            with winreg.OpenKey(raiz, caminho) as chave:
                for indice in range(winreg.QueryInfoKey(chave)[0]):
                    try:
                        subnome = winreg.EnumKey(chave, indice)
                        with winreg.OpenKey(chave, subnome) as sub:
                            nome = _valor_registro(sub, "DisplayName")
                            if not nome:
                                continue
                            programas.append(ProgramaInstalado(
                                nome=nome,
                                versao=_valor_registro(sub, "DisplayVersion"),
                                editor=_valor_registro(sub, "Publisher"),
                            ))
                    except OSError:
                        continue
        except OSError:
            continue
    return programas


def _valor_registro(chave, nome: str) -> str:
    try:
        import winreg

        valor, _ = winreg.QueryValueEx(chave, nome)
        return str(valor).strip()
    except (OSError, ImportError):
        return ""


def _programas_linux() -> list[ProgramaInstalado]:
    programas = []
    for pasta in (Path("/usr/share/applications"), Path.home() / ".local/share/applications"):
        if not pasta.is_dir():
            continue
        for arquivo in pasta.glob("*.desktop"):
            nome = ""
            try:
                for linha in arquivo.read_text(encoding="utf-8", errors="ignore").splitlines():
                    if linha.startswith("Name="):
                        nome = linha.split("=", 1)[1].strip()
                        break
            except OSError:
                continue
            if nome:
                programas.append(ProgramaInstalado(nome))
    return programas


# ---------------------------------------------------------------------------
# Modo Jogo — análise, sem aplicar
# ---------------------------------------------------------------------------


@dataclass
class ItemAnalise:
    nome: str
    estado: str
    detalhe: str
    risco: str = "Seguro"

    def resumo(self) -> str:
        return f"[{self.risco}] {self.nome}: {self.estado} — {self.detalhe}"


def _registro_windows(caminho: str, nome: str):
    try:
        import winreg

        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, caminho) as chave:
            return winreg.QueryValueEx(chave, nome)[0]
    except (OSError, ImportError):
        return None


def _plano_energia_windows() -> str:
    try:
        resultado = subprocess.run(
            ["powercfg", "/getactivescheme"], capture_output=True, text=True, timeout=5,
        )
        saida = (resultado.stdout or "").strip()
        if "(" in saida and ")" in saida:
            return saida[saida.rfind("(") + 1:saida.rfind(")")].strip()
        return saida or "não identificado"
    except (OSError, subprocess.TimeoutExpired):
        return "não identificado"


def analisar_modo_jogo() -> list[ItemAnalise]:
    if sys.platform != "win32":
        return [
            ItemAnalise("Plano de energia", "análise Windows", "Leitura detalhada disponível no Windows."),
            ItemAnalise("Modo Jogo", "análise Windows", "Leitura detalhada disponível no Windows."),
            ItemAnalise("Mouse", "análise Windows", "Aceleração do ponteiro será lida no Windows."),
            ItemAnalise("Rede e USB", "planejado", "Suspensão seletiva entra como ajuste confirmado e reversível.", "Moderado"),
        ]

    itens = [
        ItemAnalise("Plano de energia", _plano_energia_windows(),
                    "Perfil gamer só entra depois, com valor original guardado.")
    ]
    modo_jogo = _registro_windows(r"Software\Microsoft\GameBar", "AllowAutoGameMode")
    itens.append(ItemAnalise(
        "Modo Jogo do Windows",
        "ligado" if modo_jogo == 1 else "desligado" if modo_jogo == 0 else "não identificado",
        "Análise apenas; nada foi ligado ou desligado.",
    ))
    hags = None
    try:
        import winreg

        with winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            r"SYSTEM\CurrentControlSet\Control\GraphicsDrivers",
        ) as chave:
            hags = winreg.QueryValueEx(chave, "HwSchMode")[0]
    except (OSError, ImportError):
        pass
    itens.append(ItemAnalise(
        "Agendamento de GPU (HAGS)",
        "ligado" if hags == 2 else "desligado" if hags == 1 else "não identificado",
        "Depende de placa/driver; ajuste futuro com confirmação e desfazer.",
        "Moderado",
    ))
    velocidade = _registro_windows(r"Control Panel\Mouse", "MouseSpeed")
    limiar1 = _registro_windows(r"Control Panel\Mouse", "MouseThreshold1")
    limiar2 = _registro_windows(r"Control Panel\Mouse", "MouseThreshold2")
    aceleracao = not (str(velocidade) == "0" and str(limiar1) == "0" and str(limiar2) == "0")
    itens.append(ItemAnalise(
        "Aceleração do mouse",
        "ligada" if aceleracao else "desligada",
        "Para mira consistente, muita gente prefere desligada; ajuste futuro reversível.",
    ))
    itens.append(ItemAnalise(
        "Energia de rede e USB", "análise planejada",
        "Suspensão seletiva será lida antes de qualquer ajuste, com backup.",
        "Moderado",
    ))
    return itens


# ---------------------------------------------------------------------------
# Benchmark leve + histórico local
# ---------------------------------------------------------------------------


@dataclass
class ResultadoBenchmark:
    cpu_mb_s: float
    disco_mb_s: float
    pontos: int
    criado_em: str = ""

    def resumo(self) -> str:
        return (
            f"Benchmark leve: {self.pontos} pontos "
            f"(CPU {self.cpu_mb_s:.0f} MB/s em hash, leitura de disco {self.disco_mb_s:.0f} MB/s). "
            "Compare na mesma máquina, antes/depois; não é promessa de FPS."
        )


def pontos_benchmark(cpu_mb_s: float, disco_mb_s: float) -> int:
    """Pontuação comparável simples, limitada para não virar número mágico."""
    cpu = max(0.0, min(cpu_mb_s, 2000.0)) / 2.0
    disco = max(0.0, min(disco_mb_s, 4000.0)) / 8.0
    return int(round(cpu + disco))


def executar_benchmark(duracao_cpu_s: float = 0.45, leitura_disco_mb: int = 24) -> ResultadoBenchmark:
    bloco = b"MiraCertaHub" * 8192
    inicio = time.perf_counter()
    processados = 0
    while time.perf_counter() - inicio < duracao_cpu_s:
        hashlib.sha256(bloco).digest()
        processados += len(bloco)
    tempo_cpu = max(time.perf_counter() - inicio, 0.001)
    cpu_mb_s = processados / tempo_cpu / (1024 * 1024)

    caminho = Path(sys.executable)
    lidos = 0
    inicio = time.perf_counter()
    try:
        with caminho.open("rb") as arquivo:
            while lidos < leitura_disco_mb * 1024 * 1024:
                dados = arquivo.read(1024 * 1024)
                if not dados:
                    break
                lidos += len(dados)
    except OSError:
        lidos = 0
    tempo_disco = max(time.perf_counter() - inicio, 0.001)
    disco_mb_s = lidos / tempo_disco / (1024 * 1024) if lidos else 0.0

    return ResultadoBenchmark(
        cpu_mb_s=round(cpu_mb_s, 1),
        disco_mb_s=round(disco_mb_s, 1),
        pontos=pontos_benchmark(cpu_mb_s, disco_mb_s),
        criado_em=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )


class HistoricoBenchmark:
    def __init__(self, caminho: Path | None = None):
        self.caminho = caminho
        self.resultados: list[ResultadoBenchmark] = []
        if caminho and caminho.exists():
            try:
                dados = json.loads(caminho.read_text(encoding="utf-8"))
                self.resultados = [ResultadoBenchmark(**item) for item in dados]
            except (ValueError, TypeError, OSError):
                self.resultados = []

    def adicionar(self, resultado: ResultadoBenchmark) -> None:
        self.resultados.append(resultado)
        self.resultados = self.resultados[-20:]
        if self.caminho:
            self.caminho.parent.mkdir(parents=True, exist_ok=True)
            self.caminho.write_text(
                json.dumps([asdict(r) for r in self.resultados], ensure_ascii=False, indent=2),
                encoding="utf-8",
            )

    def comparacao(self) -> str:
        if len(self.resultados) < 2:
            return "Histórico: primeira medição registrada; rode de novo depois para comparar."
        anterior, atual = self.resultados[-2], self.resultados[-1]
        diferenca = atual.pontos - anterior.pontos
        sinal = "+" if diferenca > 0 else ""
        return f"Histórico: {anterior.pontos} -> {atual.pontos} pontos ({sinal}{diferenca})."
