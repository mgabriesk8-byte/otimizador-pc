"""Ícones próprios do menu lateral, desenhados em código.

Glifos genéricos de linha (casa, controle, velocímetro, monitor,
grade, pulso, escudo e informação), sem fundo/chip atrás e sem
asset de terceiros. Renderizados em PNG transparente com cobertura
antisserrilhada, nas cores da Mira Certa conforme estado e tema.
"""

from __future__ import annotations

import base64
import math
import struct
import zlib
from functools import lru_cache

# Cada ícone é uma lista de traços em coordenadas 0..24:
# ("linha", [(x, y), ...]) polilinha, ("circulo", cx, cy, raio),
# ("ponto", cx, cy, raio) disco preenchido.
_TRACOS: dict[str, list[tuple]] = {
    "Início": [
        ("linha", [(4, 11), (12, 4), (20, 11)]),
        ("linha", [(6.5, 9.5), (6.5, 20), (17.5, 20), (17.5, 9.5)]),
        ("linha", [(10, 20), (10, 14.5), (14, 14.5), (14, 20)]),
    ],
    "Pós-formatação": [
        ("linha", [(6, 3.5), (18, 3.5), (18, 20.5), (6, 20.5), (6, 3.5)]),
        ("linha", [(9.5, 8), (14.5, 8)]),
        ("linha", [(9.5, 12), (14.5, 12)]),
        ("linha", [(9.5, 16), (12.5, 16)]),
    ],
    "Programas": [
        ("linha", [(5, 5), (10.5, 5), (10.5, 10.5), (5, 10.5), (5, 5)]),
        ("linha", [(13.5, 5), (19, 5), (19, 10.5), (13.5, 10.5), (13.5, 5)]),
        ("linha", [(5, 13.5), (10.5, 13.5), (10.5, 19), (5, 19), (5, 13.5)]),
        ("linha", [(13.5, 13.5), (19, 13.5), (19, 19), (13.5, 19), (13.5, 13.5)]),
    ],
    "Otimizar": [
        ("linha", [(4.5, 17.5), (6, 10), (12, 6), (18, 10), (19.5, 17.5)]),
        ("linha", [(12, 15.5), (15.8, 9.8)]),
        ("ponto", 12, 15.5, 1.5),
        ("linha", [(4.5, 20.5), (19.5, 20.5)]),
    ],
    "Meu PC": [
        ("linha", [(4, 5), (20, 5), (20, 16), (4, 16), (4, 5)]),
        ("linha", [(12, 16), (12, 20)]),
        ("linha", [(8.5, 20), (15.5, 20)]),
    ],
    "Diagnósticos": [
        ("linha", [(3, 13), (8, 13), (10.5, 6.5), (13.5, 18), (15.5, 13), (21, 13)]),
    ],
    "Recuperação": [
        ("linha", [(12, 3.5), (19, 6), (19, 11.5), (17.5, 16.5),
                   (12, 20.5), (6.5, 16.5), (5, 11.5), (5, 6), (12, 3.5)]),
        ("linha", [(9, 12), (11.2, 14.2), (15.2, 9.8)]),
    ],
    "Configurações": [
        ("circulo", 12, 12, 3.2),
        ("linha", [(12, 3), (12, 6.5)]),
        ("linha", [(12, 17.5), (12, 21)]),
        ("linha", [(3, 12), (6.5, 12)]),
        ("linha", [(17.5, 12), (21, 12)]),
        ("linha", [(5.6, 5.6), (8.1, 8.1)]),
        ("linha", [(15.9, 15.9), (18.4, 18.4)]),
        ("linha", [(18.4, 5.6), (15.9, 8.1)]),
        ("linha", [(8.1, 15.9), (5.6, 18.4)]),
    ],
}

SECOES_COM_ICONE = tuple(_TRACOS)


def _png_rgba(largura: int, altura: int, linhas: list[bytes]) -> bytes:
    def bloco(tipo: bytes, dados: bytes) -> bytes:
        return (struct.pack(">I", len(dados)) + tipo + dados
                + struct.pack(">I", zlib.crc32(tipo + dados) & 0xFFFFFFFF))

    bruto = b"".join(b"\x00" + linha for linha in linhas)
    return (b"\x89PNG\r\n\x1a\n"
            + bloco(b"IHDR", struct.pack(">IIBBBBB", largura, altura, 8, 6, 0, 0, 0))
            + bloco(b"IDAT", zlib.compress(bruto, 6))
            + bloco(b"IEND", b""))


def _hex_rgb(cor: str) -> tuple[int, int, int]:
    return tuple(int(cor[i:i + 2], 16) for i in (1, 3, 5))  # type: ignore[return-value]


def _dist_segmento(px: float, py: float, ax: float, ay: float,
                   bx: float, by: float) -> float:
    vx, vy = bx - ax, by - ay
    comprimento2 = vx * vx + vy * vy
    if comprimento2 == 0:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / comprimento2))
    return math.hypot(px - (ax + t * vx), py - (ay + t * vy))


def _distancia_tracos(secao: str, x: float, y: float) -> float:
    """Menor distância (em unidades 0..24) do ponto aos traços do ícone."""
    melhor = 1e9
    for traco in _TRACOS[secao]:
        if traco[0] == "linha":
            pontos = traco[1]
            for (ax, ay), (bx, by) in zip(pontos, pontos[1:]):
                melhor = min(melhor, _dist_segmento(x, y, ax, ay, bx, by))
        elif traco[0] == "circulo":
            _, cx, cy, raio = traco
            melhor = min(melhor, abs(math.hypot(x - cx, y - cy) - raio))
        elif traco[0] == "ponto":
            _, cx, cy, raio = traco
            melhor = min(melhor, max(0.0, math.hypot(x - cx, y - cy) - raio))
    return melhor


@lru_cache(maxsize=64)
def icone_png_b64(secao: str, cor: str, tamanho: int = 44) -> str:
    """PNG transparente do ícone da seção, sem fundo atrás.

    Renderizado em 2x e reduzido pela metade no Tkinter (subsample),
    com cobertura suave na borda do traço para não serrilhar.
    """
    if secao not in _TRACOS:
        raise ValueError(f"seção sem ícone: {secao}")
    rgb = _hex_rgb(cor)
    escala = tamanho / 24.0
    espessura = 1.05  # meia-espessura do traço em unidades 0..24
    linhas: list[bytes] = []
    for py in range(tamanho):
        linha = bytearray()
        y = (py + 0.5) / escala
        for px in range(tamanho):
            x = (px + 0.5) / escala
            distancia = _distancia_tracos(secao, x, y)
            cobertura = max(0.0, min(1.0, espessura - distancia + 0.5 / escala))
            linha += bytes((*rgb, round(cobertura * 255)))
        linhas.append(bytes(linha))
    return base64.b64encode(_png_rgba(tamanho, tamanho, linhas)).decode()
