"""Lógica pura do Mira Certa Hub: nota de saúde, estatísticas de ping
e registro da Central Desfazer. Sem dependências externas e sem tocar
em configuração nenhuma do sistema."""

from __future__ import annotations

import json
import statistics
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

# ---------------------------------------------------------------------------
# Nota de saúde
# ---------------------------------------------------------------------------

# Cada verificação tem um peso; o estado define quanto do peso é mantido.
ESTADOS = {"ok": 1.0, "atencao": 0.5, "problema": 0.0, "desconhecido": 0.75}


@dataclass
class Verificacao:
    nome: str
    estado: str  # ok | atencao | problema | desconhecido
    peso: float = 10.0
    detalhe: str = ""
    sugestao: str = ""

    def pontos(self) -> float:
        fator = ESTADOS.get(self.estado, ESTADOS["desconhecido"])
        return self.peso * fator


def nota_saude(verificacoes: list[Verificacao]) -> int:
    """Nota 0-100 ponderada. Sem verificações, retorna 0."""
    total = sum(v.peso for v in verificacoes)
    if total <= 0:
        return 0
    obtido = sum(v.pontos() for v in verificacoes)
    return max(0, min(100, round(100 * obtido / total)))


def itens_atencao(verificacoes: list[Verificacao]) -> list[Verificacao]:
    """Só o que merece atenção, problema primeiro."""
    ordem = {"problema": 0, "atencao": 1, "desconhecido": 2}
    return sorted(
        (v for v in verificacoes if v.estado != "ok"),
        key=lambda v: ordem.get(v.estado, 3),
    )


def rotulo_nota(nota: int) -> str:
    if nota >= 90:
        return "Máquina afiada"
    if nota >= 75:
        return "Boa, com pontos de atenção"
    if nota >= 50:
        return "Merece uma revisão"
    return "Precisa de cuidado"


# ---------------------------------------------------------------------------
# Estatísticas de ping (Rota do Jogo, fase 1)
# ---------------------------------------------------------------------------


@dataclass
class EstatisticasPing:
    alvo: str
    enviados: int
    recebidos: int
    tempos_ms: list[float] = field(default_factory=list)

    @property
    def perda_percentual(self) -> float:
        if self.enviados <= 0:
            return 100.0
        return round(100 * (self.enviados - self.recebidos) / self.enviados, 1)

    @property
    def media_ms(self) -> float | None:
        return round(statistics.fmean(self.tempos_ms), 1) if self.tempos_ms else None

    @property
    def minimo_ms(self) -> float | None:
        return round(min(self.tempos_ms), 1) if self.tempos_ms else None

    @property
    def maximo_ms(self) -> float | None:
        return round(max(self.tempos_ms), 1) if self.tempos_ms else None

    @property
    def jitter_ms(self) -> float | None:
        """Variação média entre respostas consecutivas."""
        if len(self.tempos_ms) < 2:
            return None
        diferencas = [
            abs(b - a) for a, b in zip(self.tempos_ms, self.tempos_ms[1:])
        ]
        return round(statistics.fmean(diferencas), 1)

    def qualidade(self) -> str:
        media = self.media_ms
        if media is None or self.perda_percentual >= 50:
            return "sem resposta"
        if self.perda_percentual > 5 or media > 150:
            return "ruim"
        if self.perda_percentual > 1 or media > 80 or (self.jitter_ms or 0) > 20:
            return "instável"
        if media > 40:
            return "boa"
        return "excelente"

    def resumo(self) -> str:
        if self.media_ms is None:
            return f"{self.alvo}: sem resposta ({self.perda_percentual:.0f}% de perda)"
        return (
            f"{self.alvo}: média {self.media_ms} ms "
            f"(mín {self.minimo_ms} / máx {self.maximo_ms}), "
            f"jitter {self.jitter_ms if self.jitter_ms is not None else '—'} ms, "
            f"perda {self.perda_percentual}% — {self.qualidade()}"
        )


def melhor_alvo(resultados: list[EstatisticasPing]) -> EstatisticasPing | None:
    """Recomenda o alvo com menor média e perda aceitável."""
    validos = [r for r in resultados if r.media_ms is not None]
    if not validos:
        return None
    return min(validos, key=lambda r: (r.perda_percentual > 5, r.media_ms))


# ---------------------------------------------------------------------------
# Central Desfazer (registro; aplicar ajustes é etapa futura)
# ---------------------------------------------------------------------------


@dataclass
class RegistroAjuste:
    id: str
    nome: str
    descricao: str
    valor_original: str
    valor_novo: str
    estado: str = "planejado"  # planejado | aplicado | desfeito
    criado_em: str = ""
    atualizado_em: str = ""
    # Etapa 2: registros podem ser só histórico informativo (ex.:
    # limpeza de temporários, que NÃO volta) e instalações guardam o
    # comando que desfaz (winget uninstall) para a Central executar.
    desfazivel: bool = True
    comando_desfazer: str = ""


class CentralDesfazer:
    """Guarda o valor original de cada ajuste para desfazer item a item.

    Desde a Etapa 2 (v1.1) a Central também recebe as instalações via
    winget (desfazíveis, com o comando de desinstalar guardado) e o
    histórico informativo da limpeza (desfazivel=False: arquivo
    temporário apagado não volta, e a tela deixa isso explícito).
    """

    def __init__(self, caminho: Path | None = None):
        self.caminho = caminho
        self.registros: list[RegistroAjuste] = []
        if caminho and caminho.exists():
            self._carregar()

    def _agora(self) -> str:
        return datetime.now(timezone.utc).isoformat(timespec="seconds")

    def _carregar(self) -> None:
        try:
            dados = json.loads(self.caminho.read_text(encoding="utf-8"))
            self.registros = [RegistroAjuste(**item) for item in dados]
        except (ValueError, TypeError, OSError):
            self.registros = []

    def salvar(self) -> None:
        if not self.caminho:
            return
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        self.caminho.write_text(
            json.dumps([asdict(r) for r in self.registros], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def registrar(self, nome: str, descricao: str, valor_original: str,
                  valor_novo: str, desfazivel: bool = True,
                  comando_desfazer: str = "") -> RegistroAjuste:
        agora = self._agora()
        registro = RegistroAjuste(
            id=f"ajuste-{len(self.registros) + 1:04d}",
            nome=nome,
            descricao=descricao,
            valor_original=valor_original,
            valor_novo=valor_novo,
            criado_em=agora,
            atualizado_em=agora,
            desfazivel=desfazivel,
            comando_desfazer=comando_desfazer,
        )
        self.registros.append(registro)
        self.salvar()
        return registro

    def _buscar(self, registro_id: str) -> RegistroAjuste:
        for registro in self.registros:
            if registro.id == registro_id:
                return registro
        raise KeyError(f"Registro não encontrado: {registro_id}")

    def marcar_aplicado(self, registro_id: str) -> RegistroAjuste:
        registro = self._buscar(registro_id)
        registro.estado = "aplicado"
        registro.atualizado_em = self._agora()
        self.salvar()
        return registro

    def marcar_desfeito(self, registro_id: str) -> RegistroAjuste:
        registro = self._buscar(registro_id)
        registro.estado = "desfeito"
        registro.atualizado_em = self._agora()
        self.salvar()
        return registro

    def pendentes(self) -> list[RegistroAjuste]:
        """Aplicados e desfazíveis (histórico informativo fica de fora)."""
        return [r for r in self.registros
                if r.estado == "aplicado" and r.desfazivel]
