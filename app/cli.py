"""Interface de linha de comando do Mira Certa Hub (somente leitura)."""

from __future__ import annotations

import argparse
from pathlib import Path

from . import __version__
from .core import CentralDesfazer, itens_atencao, melhor_alvo, nota_saude, rotulo_nota
from .links import ASSINATURA, NOME_APP, texto_sobre
from .network import ALVOS_PADRAO, medir_rota
from .system_info import (
    info_sistema,
    listar_inicializacao,
    resumo_meu_pc,
    verificacoes_saude,
)

ARQUIVO_DESFAZER = Path.home() / ".mira-certa-hub" / "central-desfazer.json"


def cmd_saude(_args) -> int:
    itens = listar_inicializacao()
    verificacoes = verificacoes_saude(itens_inicializacao=len(itens))
    nota = nota_saude(verificacoes)
    print(f"{NOME_APP} {ASSINATURA}")
    print(f"Nota de saúde: {nota}/100 — {rotulo_nota(nota)}\n")
    for verificacao in verificacoes:
        print(f"[{verificacao.estado}] {verificacao.nome}: {verificacao.detalhe}")
        if verificacao.sugestao:
            print(f"    -> {verificacao.sugestao}")
    atencao = itens_atencao(verificacoes)
    if atencao:
        print("\nO que merece atenção:")
        for verificacao in atencao:
            print(f"- {verificacao.nome}")
    print("\nLeitura apenas: nenhuma configuração foi alterada.")
    return 0


def cmd_meu_pc(_args) -> int:
    print(resumo_meu_pc(info_sistema()))
    return 0


def cmd_rota(args) -> int:
    alvos = args.alvos or ALVOS_PADRAO
    print("Rota do Jogo (fase 1) — medindo ping, sem alterar sua rede...")
    resultados = medir_rota(alvos, quantidade=args.quantidade)
    for resultado in resultados:
        print(resultado.resumo())
    melhor = melhor_alvo(resultados)
    if melhor:
        print(f"\nMelhor resposta medida: {melhor.alvo} ({melhor.media_ms} ms)")
    print("Ganho de rota de verdade depende do provedor; aqui a gente mede, não promete.")
    return 0


def cmd_inicializacao(_args) -> int:
    itens = listar_inicializacao()
    if not itens:
        print("Nenhum item de inicialização listado (ou leitura indisponível neste sistema).")
        return 0
    print(f"{len(itens)} itens abrem com o sistema (somente leitura):")
    for item in itens:
        print(f"- {item['nome']}")
    return 0


def cmd_desfazer(_args) -> int:
    central = CentralDesfazer(ARQUIVO_DESFAZER)
    if not central.registros:
        print("Central Desfazer vazia: nenhum ajuste aplicado pelo app ainda.")
        print("Quando ajustes existirem, cada um guarda o valor original para desfazer item a item.")
        return 0
    for registro in central.registros:
        print(f"[{registro.estado}] {registro.id} {registro.nome}: "
              f"{registro.valor_original} -> {registro.valor_novo}")
    return 0


def cmd_sobre(_args) -> int:
    print(texto_sobre())
    return 0


def cmd_gui(_args) -> int:
    from .gui import abrir_gui

    return abrir_gui()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="mira-certa-hub",
        description=f"{NOME_APP} {ASSINATURA} — diagnóstico somente leitura.",
    )
    parser.add_argument("--versao", action="version", version=f"{NOME_APP} {__version__}")
    sub = parser.add_subparsers(dest="comando")

    sub.add_parser("saude", help="Nota de saúde e itens de atenção")
    sub.add_parser("meu-pc", help="Resumo do hardware, sem dados pessoais")
    rota = sub.add_parser("rota", help="Rota do Jogo: ping/jitter/perda")
    rota.add_argument("alvos", nargs="*", help="Servidores/regiões para medir")
    rota.add_argument("-n", "--quantidade", type=int, default=4)
    sub.add_parser("inicializacao", help="Itens que abrem com o sistema")
    sub.add_parser("desfazer", help="Central Desfazer")
    sub.add_parser("sobre", help="Sobre a Mira Certa Tech")
    sub.add_parser("gui", help="Abrir interface gráfica (Tkinter)")

    args = parser.parse_args(argv)
    comandos = {
        "saude": cmd_saude,
        "meu-pc": cmd_meu_pc,
        "rota": cmd_rota,
        "inicializacao": cmd_inicializacao,
        "desfazer": cmd_desfazer,
        "sobre": cmd_sobre,
        "gui": cmd_gui,
    }
    funcao = comandos.get(args.comando or "saude", cmd_saude)
    return funcao(args)
