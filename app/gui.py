"""Interface gráfica Tkinter do Mira Certa Hub v0.2.

Menu lateral com seções, identidade própria grafite/roxo/amarelo e
Teczinho como mascote da marca. Somente leitura/análise nesta versão:
nenhum botão aplica ajuste, apaga arquivo ou instala programa.
"""

from __future__ import annotations

import webbrowser
from pathlib import Path

from . import __version__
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
from .core import CentralDesfazer, itens_atencao, melhor_alvo, nota_saude, rotulo_nota
from .links import ASSINATURA, LINKS, MASCOTE, NOME_APP, texto_sobre
from .network import medir_rota
from .system_info import listar_inicializacao, resumo_meu_pc, verificacoes_saude

FUNDO = "#17121f"
MENU = "#201631"
CARTAO = "#241a33"
TEXTO = "#f5f1ff"
AMARELO = "#ffd21f"
MUTED = "#b8a9d9"
ROXO_BOTAO = "#3a2760"

PASTA_APP = Path.home() / ".mira-certa-hub"
ARQUIVO_DESFAZER = PASTA_APP / "central-desfazer.json"
ARQUIVO_BENCHMARK = PASTA_APP / "historico-benchmark.json"

SECOES = [
    "Início",
    "Modo Jogo",
    "Otimizar",
    "Meu PC",
    "Programas",
    "Diagnósticos",
    "Recuperação",
    "Sobre",
]


def abrir_gui() -> int:
    try:
        import tkinter as tk
    except ImportError:
        print("Tkinter indisponível neste Python. Use a linha de comando: python -m app saude")
        return 1

    janela = tk.Tk()
    janela.title(f"{NOME_APP} {ASSINATURA}")
    janela.geometry("980x640")
    janela.minsize(820, 540)
    janela.configure(bg=FUNDO)

    menu = tk.Frame(janela, bg=MENU, width=210)
    menu.pack(side="left", fill="y")
    menu.pack_propagate(False)

    tk.Label(menu, text=f"🎯 {NOME_APP}", bg=MENU, fg=AMARELO,
             font=("Segoe UI", 16, "bold"), wraplength=180,
             justify="left").pack(anchor="w", padx=16, pady=(18, 0))
    tk.Label(menu, text=f"v{__version__} · somente leitura", bg=MENU, fg=MUTED,
             font=("Segoe UI", 10)).pack(anchor="w", padx=16, pady=(0, 14))
    tk.Label(menu, text=f"💀 {MASCOTE}\nIndicação sem erro", bg=CARTAO, fg=TEXTO,
             font=("Segoe UI", 11, "bold"), justify="left",
             padx=12, pady=10).pack(fill="x", padx=14, pady=(0, 16))

    conteudo = tk.Frame(janela, bg=FUNDO)
    conteudo.pack(side="left", fill="both", expand=True)

    titulo = tk.Label(conteudo, text="Início", bg=FUNDO, fg=AMARELO,
                      font=("Segoe UI", 20, "bold"))
    titulo.pack(anchor="w", padx=22, pady=(18, 0))
    subtitulo = tk.Label(conteudo, text="Analisar → mostrar → confirmar → aplicar",
                         bg=FUNDO, fg=MUTED, font=("Segoe UI", 11))
    subtitulo.pack(anchor="w", padx=22)

    saida = tk.Text(conteudo, bg=CARTAO, fg=TEXTO, wrap="word",
                    font=("Consolas", 11), relief="flat", padx=14, pady=14)
    saida.pack(fill="both", expand=True, padx=22, pady=16)

    botoes_menu: dict[str, object] = {}

    def mostrar(secao: str, texto: str) -> None:
        titulo.configure(text=secao)
        saida.delete("1.0", "end")
        saida.insert("end", texto)
        for nome, botao in botoes_menu.items():
            botao.configure(bg=AMARELO if nome == secao else MENU,
                            fg="#241a33" if nome == secao else TEXTO)
        janela.update_idletasks()

    def texto_inicio() -> str:
        itens = listar_inicializacao()
        verificacoes = verificacoes_saude(itens_inicializacao=len(itens))
        nota = nota_saude(verificacoes)
        linhas = [
            f"Fala, guerreiro! Sou o {MASCOTE}.",
            "",
            f"Nota de saúde: {nota}/100 — {rotulo_nota(nota)}",
            "",
        ]
        for v in verificacoes:
            linhas.append(f"[{v.estado}] {v.nome}: {v.detalhe}")
            if v.sugestao:
                linhas.append(f"    -> {v.sugestao}")
        atencao = itens_atencao(verificacoes)
        linhas += ["", "O que merece atenção:"]
        linhas += [f"- {v.nome}" for v in atencao] or ["- Nada urgente nesta leitura."]
        linhas += [
            "",
            "Cartão do Teczinho: quer peça ou periférico com preço conferido?",
            "Página, Instagram e grupo estão no rodapé do menu. Sem bloquear função.",
            "",
            "Leitura apenas: nenhuma configuração foi alterada.",
        ]
        return "\n".join(linhas)

    def texto_modo_jogo() -> str:
        linhas = ["Modo Jogo — análise, sem aplicar ajuste", ""]
        linhas += [item.resumo() for item in analisar_modo_jogo()]
        linhas += [
            "",
            "Rota do Jogo: use Diagnósticos para medir ping/jitter/perda antes/depois.",
            "Ajuste futuro só com confirmação, valor original guardado e desfazer.",
        ]
        return "\n".join(linhas)

    def texto_otimizar() -> str:
        categorias = analisar_limpeza()
        itens = inicializacao_com_selos(listar_inicializacao())
        linhas = ["Otimizar — análise de limpeza (nada apagado)", ""]
        linhas += [categoria.resumo() for categoria in categorias]
        linhas += [
            "",
            f"Total estimado conhecido: {formatar_bytes(total_limpeza(categorias))}",
            "Limpeza de verdade entra depois, com prévia, confirmação e Lixeira.",
            "",
            f"Inicialização: {len(itens)} itens",
        ]
        linhas += [f"- [{item['selo']}] {item['nome']}" for item in itens] or [
            "- Nenhum item listado neste sistema."
        ]
        return "\n".join(linhas)

    def texto_programas() -> str:
        programas = listar_programas()
        linhas = [f"Programas instalados — somente leitura ({len(programas)} encontrados)", ""]
        linhas += [f"- {programa.resumo()}" for programa in programas[:120]]
        if len(programas) > 120:
            linhas += ["", f"... e mais {len(programas) - 120}. Lista completa pela CLI: python -m app programas"]
        linhas += ["", "Instalar/desinstalar em lote é fase futura, com plano revisável."]
        return "\n".join(linhas)

    def texto_diagnosticos() -> str:
        mostrar("Diagnósticos", "Medindo Rota do Jogo e benchmark leve... sem alterar sua rede nem arquivos.")
        resultados = medir_rota()
        melhor = melhor_alvo(resultados)
        benchmark = executar_benchmark()
        historico = HistoricoBenchmark(ARQUIVO_BENCHMARK)
        historico.adicionar(benchmark)
        linhas = ["Diagnósticos", "", "Rota do Jogo — fase 1"]
        linhas += [resultado.resumo() for resultado in resultados]
        if melhor:
            linhas.append(f"Melhor resposta medida: {melhor.alvo} ({melhor.media_ms} ms)")
        linhas += ["", benchmark.resumo(), historico.comparacao()]
        return "\n".join(linhas)

    def texto_recuperacao() -> str:
        central = CentralDesfazer(ARQUIVO_DESFAZER)
        linhas = [
            "Recuperação — Central Desfazer",
            "",
            "Ponto de restauração: planejado antes de ajuste sério; nesta versão ele ainda não é criado.",
            "Regra: valor original guardado, desfazer item a item, arquivo só para a Lixeira.",
            "",
        ]
        if not central.registros:
            linhas.append("Central Desfazer vazia: nenhum ajuste aplicado pelo app ainda.")
        else:
            linhas += [
                f"[{r.estado}] {r.id} {r.nome}: {r.valor_original} -> {r.valor_novo}"
                for r in central.registros
            ]
        return "\n".join(linhas)

    acoes = {
        "Início": texto_inicio,
        "Modo Jogo": texto_modo_jogo,
        "Otimizar": texto_otimizar,
        "Meu PC": lambda: resumo_meu_pc(),
        "Programas": texto_programas,
        "Diagnósticos": texto_diagnosticos,
        "Recuperação": texto_recuperacao,
        "Sobre": texto_sobre,
    }

    for secao in SECOES:
        botao = tk.Button(
            menu, text=secao, anchor="w", relief="flat",
            bg=MENU, fg=TEXTO, activebackground=ROXO_BOTAO, activeforeground=TEXTO,
            font=("Segoe UI", 12, "bold"), padx=16, pady=9,
            command=lambda s=secao: mostrar(s, acoes[s]()),
        )
        botao.pack(fill="x", padx=10, pady=2)
        botoes_menu[secao] = botao

    rodape = tk.Frame(menu, bg=MENU)
    rodape.pack(side="bottom", fill="x", padx=14, pady=16)
    tk.Label(rodape, text="Mira Certa Tech", bg=MENU, fg=MUTED,
             font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 6))
    for rotulo, chave in [("Página de ofertas", "pagina"),
                          ("Instagram @miracertatech", "instagram"),
                          ("Grupo de ofertas", "grupo_ofertas")]:
        tk.Button(rodape, text=rotulo, anchor="w", bg=CARTAO, fg=TEXTO,
                  relief="flat", font=("Segoe UI", 10), padx=10, pady=6,
                  command=lambda c=chave: webbrowser.open(LINKS[c]),
                  ).pack(fill="x", pady=2)

    mostrar("Início", texto_inicio())
    janela.mainloop()
    return 0
