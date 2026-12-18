"""Interface de linha de comando do Mira Certa Hub (somente leitura)."""

from __future__ import annotations

import argparse
from pathlib import Path

from . import __version__
from .core import CentralDesfazer, itens_atencao, melhor_alvo, nota_saude, rotulo_nota
from .analysis import (
    HistoricoBenchmark,
    analisar_limpeza,
    analisar_modo_jogo,
    executar_benchmark,
    formatar_bytes,
    inicializacao_com_selos,
    listar_programas,
    total_limpeza,
)
from .links import ASSINATURA, NOME_APP, texto_sobre
from .updater import ErroAtualizacao, baixar_atualizacao, verificar_atualizacao
from .network import ALVOS_PADRAO, medir_rota
from .system_info import (
    info_detalhada,
    info_sistema,
    listar_inicializacao,
    resumo_meu_pc,
    verificacoes_saude,
)

ARQUIVO_DESFAZER = Path.home() / ".mira-certa-hub" / "central-desfazer.json"
ARQUIVO_BENCHMARK = Path.home() / ".mira-certa-hub" / "historico-benchmark.json"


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
    print(resumo_meu_pc(info_detalhada()))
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


def cmd_modo_jogo(_args) -> int:
    print("Modo Jogo — análise, sem aplicar ajuste")
    for item in analisar_modo_jogo():
        print(item.resumo())
    print("Ajuste futuro só com confirmação, valor original guardado e desfazer.")
    return 0


def cmd_otimizar(_args) -> int:
    categorias = analisar_limpeza()
    print("Otimizar — análise de limpeza (nada apagado)")
    for categoria in categorias:
        print(categoria.resumo())
    print(f"Total estimado conhecido: {formatar_bytes(total_limpeza(categorias))}")
    itens = inicializacao_com_selos(listar_inicializacao())
    print(f"\nInicialização: {len(itens)} itens")
    for item in itens:
        print(f"- [{item['selo']}] {item['nome']}")
    return 0


def cmd_programas(args) -> int:
    programas = listar_programas(limite=args.limite)
    print(f"Programas instalados — somente leitura ({len(programas)} exibidos)")
    for programa in programas:
        print(f"- {programa.resumo()}")
    return 0


def cmd_diagnosticos(args) -> int:
    print("Diagnósticos — Rota do Jogo + benchmark leve")
    resultados = medir_rota(quantidade=args.quantidade)
    for resultado in resultados:
        print(resultado.resumo())
    melhor = melhor_alvo(resultados)
    if melhor:
        print(f"Melhor resposta medida: {melhor.alvo} ({melhor.media_ms} ms)")
    benchmark = executar_benchmark()
    historico = HistoricoBenchmark(ARQUIVO_BENCHMARK)
    historico.adicionar(benchmark)
    print(benchmark.resumo())
    print(historico.comparacao())
    return 0


def cmd_recuperacao(_args) -> int:
    print("Recuperação — Central Desfazer")
    print("Ponto de restauração: planejado antes de ajuste sério; nesta versão ele ainda não é criado.")
    return cmd_desfazer(_args)


def cmd_sobre(_args) -> int:
    print(texto_sobre())
    return 0


def cmd_atualizar(args) -> int:
    """Verifica o manifesto; baixar exige --baixar explícito."""
    try:
        resultado = verificar_atualizacao(args.manifesto)
    except ErroAtualizacao as exc:
        print(str(exc))
        return 1
    print(resultado.mensagem)
    if resultado.manifesto and resultado.manifesto.notas:
        print(resultado.manifesto.notas)
    if resultado.estado == "disponivel" and args.baixar and resultado.manifesto:
        try:
            caminho = baixar_atualizacao(resultado.manifesto)
        except ErroAtualizacao as exc:
            print(str(exc))
            return 1
        print(f"Download conferido por SHA-256 e salvo em: {caminho}")
        print("Abra o atualizador manualmente quando quiser; nada foi executado.")
    return 0


def cmd_gui(args) -> int:
    from .gui import abrir_gui

    return abrir_gui(getattr(args, "tema", "claro"))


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
    sub.add_parser("modo-jogo", help="Modo Jogo: análise de energia/rede/USB/mouse")
    sub.add_parser("otimizar", help="Análise de limpeza e inicialização com selos")
    programas = sub.add_parser("programas", help="Programas instalados (somente leitura)")
    programas.add_argument("--limite", type=int, default=300)
    diagnosticos = sub.add_parser("diagnosticos", help="Rota do Jogo + benchmark leve")
    diagnosticos.add_argument("-n", "--quantidade", type=int, default=4)
    sub.add_parser("recuperacao", help="Recuperação e Central Desfazer")
    sub.add_parser("desfazer", help="Central Desfazer")
    sub.add_parser("sobre", help="Sobre a Mira Certa Tech")
    atualizar = sub.add_parser("atualizar", help="Verificar atualização (manifesto público)")
    atualizar.add_argument("--manifesto", default=None,
                           help="URL HTTPS do manifesto de atualização")
    atualizar.add_argument("--baixar", action="store_true",
                           help="Baixar e conferir o SHA-256 (não executa)")
    gui = sub.add_parser("gui", help="Abrir interface gráfica (Tkinter)")
    gui.add_argument("--tema", choices=["claro", "escuro"], default="claro",
                     help="Tema inicial da interface")

    args = parser.parse_args(argv)
    comandos = {
        "saude": cmd_saude,
        "meu-pc": cmd_meu_pc,
        "rota": cmd_rota,
        "inicializacao": cmd_inicializacao,
        "modo-jogo": cmd_modo_jogo,
        "otimizar": cmd_otimizar,
        "programas": cmd_programas,
        "diagnosticos": cmd_diagnosticos,
        "recuperacao": cmd_recuperacao,
        "desfazer": cmd_desfazer,
        "sobre": cmd_sobre,
        "atualizar": cmd_atualizar,
        "gui": cmd_gui,
    }
    funcao = comandos.get(args.comando or "saude", cmd_saude)
    return funcao(args)
