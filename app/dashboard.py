"""Dados puros da dashboard v0.3 do Mira Certa Hub.

Identidade visual própria da Mira Certa Tech. Este módulo só transforma
leituras já feitas em cartões, barras e medidor; não toca no sistema.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from .core import Verificacao, itens_atencao, nota_saude, rotulo_nota

INDICACOES = [
    "Periférico bom é o que cabe no seu setup e no bolso — confira o preço do dia na página.",
    "Antes de trocar peça, veja onde sua máquina aperta: o diagnóstico mostra o caminho.",
    "Monitor, headset e mouse com preço conferido estão nas indicações da Mira Certa.",
    "Setup equilibrado ganha de peça isolada cara. Monte com calma e compare.",
    "Oferta boa some rápido: o grupo recebe as indicações separadinhas, sem spam.",
    "SSD cheio derruba o ritmo. Espaço livre também é desempenho.",
    "Quer montar PC novo? O Teczinho ajuda a escolher peça compatível na página.",
]


@dataclass(frozen=True)
class CartaoDashboard:
    titulo: str
    valor: str
    detalhe: str
    fracao: float  # 0..1 para a mini barra
    estado: str = "ok"  # ok | atencao | problema | desconhecido


@dataclass(frozen=True)
class Dashboard:
    nota: int
    rotulo: str
    arco_graus: float
    cartoes: list[CartaoDashboard]
    atencao: list[Verificacao]
    indicacao: str


def _limitar(valor: float) -> float:
    return max(0.0, min(1.0, float(valor)))


def arco_nota(nota: int) -> float:
    """Extensão do arco do medidor: 270 graus no total, nota 0..100."""
    return round(270.0 * _limitar(nota / 100.0), 1)


def indicacao_do_dia(hoje: date | None = None) -> str:
    dia = hoje or date.today()
    return INDICACOES[dia.toordinal() % len(INDICACOES)]


def _estado_por_nome(verificacoes: list[Verificacao], nome: str) -> str:
    for verificacao in verificacoes:
        if verificacao.nome == nome:
            return verificacao.estado
    return "desconhecido"


def montar_dashboard(info: dict, verificacoes: list[Verificacao],
                     itens_inicializacao: int,
                     hoje: date | None = None) -> Dashboard:
    nota = nota_saude(verificacoes)
    disco_livre = float(info.get("disco_livre_gb") or 0)
    disco_total = float(info.get("disco_total_gb") or 0)
    disco_usado = _limitar(1 - disco_livre / disco_total) if disco_total else 0.0
    memoria = info.get("memoria_total_gb")
    nucleos = int(info.get("nucleos_logicos") or 0)

    cartoes = [
        CartaoDashboard(
            "Processador",
            f"{nucleos} núcleos" if nucleos else "—",
            str(info.get("processador") or "não identificado")[:52],
            _limitar(nucleos / 16),
            _estado_por_nome(verificacoes, "Processador"),
        ),
        CartaoDashboard(
            "Memória RAM",
            f"{memoria} GB" if memoria else "—",
            "instalados" if memoria else "leitura indisponível",
            _limitar((memoria or 0) / 32),
            _estado_por_nome(verificacoes, "Memória RAM"),
        ),
        CartaoDashboard(
            "Disco",
            f"{disco_livre} GB livres",
            f"de {disco_total} GB" if disco_total else "leitura indisponível",
            disco_usado,
            _estado_por_nome(verificacoes, "Espaço em disco"),
        ),
        CartaoDashboard(
            "Inicialização",
            f"{itens_inicializacao} itens",
            "abrem com o sistema",
            _limitar(itens_inicializacao / 20),
            _estado_por_nome(verificacoes, "Inicialização"),
        ),
    ]
    return Dashboard(
        nota=nota,
        rotulo=rotulo_nota(nota),
        arco_graus=arco_nota(nota),
        cartoes=cartoes,
        atencao=itens_atencao(verificacoes),
        indicacao=indicacao_do_dia(hoje),
    )


def cor_estado(estado: str) -> str:
    # v0.6: azul é a cor de ação/estado bom (feedback do Marcos: o
    # verde destacava demais e o amarelão cansava). Amarelo fica só
    # como selo pontual de atenção, em tom mais fechado e legível.
    # Etapa 3: "desconhecido" escureceu de #b8a9d9 para #8a74c4 —
    # o selo leva texto branco por cima e o lilás antigo lavava a
    # leitura; a cor padrão de estado não reconhecido não muda.
    return {
        "ok": "#2f7df6",
        "atencao": "#e8a812",
        "problema": "#ff5a6e",
        "desconhecido": "#8a74c4",
        "Seguro": "#2f7df6",
        "Moderado": "#e8a812",
        "Avançado": "#ff5a6e",
        "Manter": "#2f7df6",
        "Opcional": "#e8a812",
        "Revisar": "#ff9f43",
    }.get(estado, "#b8a9d9")
