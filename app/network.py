"""Rota do Jogo — fase 1, local e honesta.

Mede ping/jitter/perda para alvos configuráveis usando o comando ping
do sistema, sem alterar rede, DNS ou rota nenhuma. Serviço de rota de
verdade (nós próprios) é fase futura, com infraestrutura própria.
"""

from __future__ import annotations

import re
import socket
import subprocess
import sys
import time

from .core import EstatisticasPing

ALVOS_PADRAO = ["1.1.1.1", "8.8.8.8"]

_PADRAO_TEMPO = re.compile(r"(?:tempo|time)[=<]\s*([\d.,]+)\s*ms", re.IGNORECASE)


def extrair_tempos(saida_ping: str | bytes | None) -> list[float]:
    """Extrai tempos de resposta da saída do ping (PT/EN).

    Aceita ``None`` e ``bytes`` porque, no Windows, a saída capturada
    pode vir vazia ou numa codificação local (cp1252) — foi o
    ``TypeError`` visto no beta ao somar stdout/stderr crus.
    """
    if saida_ping is None:
        return []
    if isinstance(saida_ping, bytes):
        saida_ping = saida_ping.decode("utf-8", errors="replace")
    tempos = []
    for bruto in _PADRAO_TEMPO.findall(saida_ping):
        try:
            tempos.append(float(bruto.replace(",", ".")))
        except ValueError:
            continue
    return tempos


def medir_ping(alvo: str, quantidade: int = 4, timeout_s: int = 20) -> EstatisticasPing:
    if sys.platform == "win32":
        comando = ["ping", "-n", str(quantidade), alvo]
    else:
        comando = ["ping", "-c", str(quantidade), "-W", "2", alvo]
    try:
        resultado = subprocess.run(
            comando, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=timeout_s,
        )
        tempos = extrair_tempos(
            (resultado.stdout or "") + (resultado.stderr or ""))
    except (OSError, subprocess.TimeoutExpired):
        tempos = []
    if not tempos:
        # ICMP bloqueado em muitas redes: mede tempo de conexão TCP.
        tempos = _tempos_tcp(alvo, quantidade)
    return EstatisticasPing(
        alvo=alvo,
        enviados=quantidade,
        recebidos=len(tempos),
        tempos_ms=tempos,
    )


def medir_rota(alvos: list[str] | None = None,
               quantidade: int = 4) -> list[EstatisticasPing]:
    return [medir_ping(alvo, quantidade) for alvo in (alvos or ALVOS_PADRAO)]


def _tempos_tcp(alvo: str, quantidade: int, porta: int = 443) -> list[float]:
    tempos: list[float] = []
    for _ in range(quantidade):
        inicio = time.perf_counter()
        try:
            with socket.create_connection((alvo, porta), timeout=3):
                tempos.append(round((time.perf_counter() - inicio) * 1000, 1))
        except OSError:
            continue
    return tempos
