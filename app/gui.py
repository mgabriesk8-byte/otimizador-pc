"""Interface gráfica Tkinter do Mira Certa Hub v0.3.

Dashboard original da Mira Certa Tech: medidor de saúde, cartões,
mini barras e lista de atenção desenhados com Canvas a partir de
leituras reais. Somente leitura/análise: nenhum botão aplica ajuste,
apaga arquivo ou instala programa.
"""

from __future__ import annotations

import re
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
from .core import CentralDesfazer, melhor_alvo
from .dashboard import cor_estado, montar_dashboard
from .links import ASSINATURA, LINKS, MASCOTE, NOME_APP, texto_sobre
from .network import medir_rota
from .system_info import (
    info_sistema,
    listar_inicializacao,
    resumo_meu_pc,
    verificacoes_saude,
)

FUNDO = "#17121f"
MENU = "#201631"
CARTAO = "#241a33"
CARTAO_CLARO = "#2d2142"
TEXTO = "#f5f1ff"
AMARELO = "#ffd21f"
MUTED = "#b8a9d9"
ROXO_BOTAO = "#3a2760"
TRILHA = "#3a2c55"

PASTA_APP = Path.home() / ".mira-certa-hub"
ARQUIVO_DESFAZER = PASTA_APP / "central-desfazer.json"
ARQUIVO_BENCHMARK = PASTA_APP / "historico-benchmark.json"

SECOES = [
    "Início", "Modo Jogo", "Otimizar", "Meu PC",
    "Programas", "Diagnósticos", "Recuperação", "Sobre",
]

FONTE = "Segoe UI"


def abrir_gui() -> int:
    try:
        import tkinter as tk
    except ImportError:
        print("Tkinter indisponível neste Python. Use a linha de comando: python -m app saude")
        return 1

    janela = tk.Tk()
    janela.title(f"{NOME_APP} {ASSINATURA}")
    janela.geometry("1120x720")
    janela.minsize(920, 600)
    janela.configure(bg=FUNDO)

    # --- menu lateral -----------------------------------------------------
    menu = tk.Frame(janela, bg=MENU, width=216)
    menu.pack(side="left", fill="y")
    menu.pack_propagate(False)

    tk.Label(menu, text=f"🎯 {NOME_APP}", bg=MENU, fg=AMARELO,
             font=(FONTE, 16, "bold"), wraplength=184,
             justify="left").pack(anchor="w", padx=16, pady=(18, 0))
    tk.Label(menu, text=f"v{__version__} · somente leitura", bg=MENU, fg=MUTED,
             font=(FONTE, 10)).pack(anchor="w", padx=16, pady=(0, 14))
    tk.Label(menu, text=f"💀 {MASCOTE}\nIndicação sem erro", bg=CARTAO, fg=TEXTO,
             font=(FONTE, 11, "bold"), justify="left",
             padx=12, pady=10).pack(fill="x", padx=14, pady=(0, 16))

    # --- área de conteúdo rolável ----------------------------------------
    conteudo = tk.Frame(janela, bg=FUNDO)
    conteudo.pack(side="left", fill="both", expand=True)

    titulo = tk.Label(conteudo, text="Início", bg=FUNDO, fg=AMARELO,
                      font=(FONTE, 21, "bold"))
    titulo.pack(anchor="w", padx=24, pady=(18, 0))
    subtitulo = tk.Label(conteudo, text="Analisar → mostrar → confirmar → aplicar",
                         bg=FUNDO, fg=MUTED, font=(FONTE, 11))
    subtitulo.pack(anchor="w", padx=24, pady=(0, 8))

    rolagem = tk.Canvas(conteudo, bg=FUNDO, highlightthickness=0)
    barra = tk.Scrollbar(conteudo, orient="vertical", command=rolagem.yview)
    corpo = tk.Frame(rolagem, bg=FUNDO)
    janela_corpo = rolagem.create_window((0, 0), window=corpo, anchor="nw")
    rolagem.configure(yscrollcommand=barra.set)
    rolagem.pack(side="left", fill="both", expand=True, padx=(24, 0), pady=(0, 18))
    barra.pack(side="right", fill="y", pady=(0, 18))

    def _ajustar_rolagem(_evento=None):
        rolagem.configure(scrollregion=rolagem.bbox("all"))
        rolagem.itemconfigure(janela_corpo, width=rolagem.winfo_width())

    corpo.bind("<Configure>", _ajustar_rolagem)
    rolagem.bind("<Configure>", _ajustar_rolagem)
    janela.bind_all(
        "<MouseWheel>",
        lambda e: rolagem.yview_scroll(-1 if e.delta > 0 else 1, "units"),
    )

    botoes_menu: dict[str, object] = {}

    def limpar_corpo() -> None:
        for filho in corpo.winfo_children():
            filho.destroy()
        rolagem.yview_moveto(0)

    def marcar_menu(secao: str) -> None:
        titulo.configure(text=secao)
        for nome, botao in botoes_menu.items():
            botao.configure(bg=AMARELO if nome == secao else MENU,
                            fg="#241a33" if nome == secao else TEXTO)

    def cartao(pai, **kwargs):
        return tk.Frame(pai, bg=CARTAO, padx=16, pady=14, **kwargs)

    def selo(pai, texto: str) -> None:
        cor = cor_estado(texto)
        tk.Label(pai, text=f" {texto} ", bg=cor, fg="#241a33",
                 font=(FONTE, 9, "bold"), padx=6, pady=2).pack(side="left")

    def mini_barra(pai, fracao: float, estado: str) -> None:
        tela = tk.Canvas(pai, height=8, bg=CARTAO, highlightthickness=0)
        tela.pack(fill="x", pady=(8, 2))

        def desenhar(_evento=None):
            largura = max(tela.winfo_width(), 10)
            tela.delete("all")
            tela.create_rectangle(0, 1, largura, 7, fill=TRILHA, outline="")
            tela.create_rectangle(
                0, 1, max(6, largura * max(0.0, min(1.0, fracao))), 7,
                fill=cor_estado(estado), outline="",
            )

        tela.bind("<Configure>", desenhar)

    # --- dashboard do Início ---------------------------------------------
    def mostrar_inicio() -> None:
        marcar_menu("Início")
        limpar_corpo()
        itens = listar_inicializacao()
        info = info_sistema()
        verificacoes = verificacoes_saude(info, itens_inicializacao=len(itens))
        dados = montar_dashboard(info, verificacoes, len(itens))

        topo = tk.Frame(corpo, bg=FUNDO)
        topo.pack(fill="x", pady=(4, 14))

        # Medidor circular da nota
        caixa_nota = cartao(topo)
        caixa_nota.pack(side="left", fill="y")
        tk.Label(caixa_nota, text="Nota de saúde", bg=CARTAO, fg=MUTED,
                 font=(FONTE, 11, "bold")).pack()
        medidor = tk.Canvas(caixa_nota, width=210, height=190, bg=CARTAO,
                            highlightthickness=0)
        medidor.pack()
        medidor.create_arc(18, 14, 192, 188, start=225, extent=-270,
                           style="arc", width=16, outline=TRILHA)
        medidor.create_arc(18, 14, 192, 188, start=225, extent=-dados.arco_graus,
                           style="arc", width=16,
                           outline=cor_estado("ok" if dados.nota >= 75 else
                                              "atencao" if dados.nota >= 50 else "problema"))
        medidor.create_text(105, 92, text=str(dados.nota), fill=TEXTO,
                            font=(FONTE, 44, "bold"))
        medidor.create_text(105, 128, text="/100", fill=MUTED, font=(FONTE, 12))
        tk.Label(caixa_nota, text=dados.rotulo, bg=CARTAO, fg=AMARELO,
                 font=(FONTE, 13, "bold")).pack(pady=(0, 4))

        coluna = tk.Frame(topo, bg=FUNDO)
        coluna.pack(side="left", fill="both", expand=True, padx=(14, 0))

        caixa_atencao = cartao(coluna)
        caixa_atencao.pack(fill="x", pady=(0, 12))
        tk.Label(caixa_atencao, text="Merece atenção", bg=CARTAO, fg=TEXTO,
                 font=(FONTE, 13, "bold")).pack(anchor="w", pady=(0, 8))
        if not dados.atencao:
            tk.Label(caixa_atencao,
                     text="✅ Nada urgente nesta leitura. Máquina em ordem, guerreiro.",
                     bg=CARTAO, fg=MUTED, font=(FONTE, 11),
                     wraplength=520, justify="left").pack(anchor="w")
        for item in dados.atencao:
            linha = tk.Frame(caixa_atencao, bg=CARTAO)
            linha.pack(fill="x", pady=3)
            selo(linha, item.estado)
            tk.Label(linha, text=f"  {item.nome} — {item.detalhe}",
                     bg=CARTAO, fg=TEXTO, font=(FONTE, 11),
                     wraplength=500, justify="left").pack(side="left", anchor="w")
            if item.sugestao:
                tk.Label(caixa_atencao, text=f"      {item.sugestao}",
                         bg=CARTAO, fg=MUTED, font=(FONTE, 10),
                         wraplength=520, justify="left").pack(anchor="w")

        caixa_teczinho = cartao(coluna)
        caixa_teczinho.pack(fill="x")
        tk.Label(caixa_teczinho, text=f"💀 {MASCOTE} indica", bg=CARTAO, fg=AMARELO,
                 font=(FONTE, 13, "bold")).pack(anchor="w", pady=(0, 6))
        tk.Label(caixa_teczinho, text=dados.indicacao, bg=CARTAO, fg=TEXTO,
                 font=(FONTE, 11), wraplength=540, justify="left").pack(anchor="w")
        botoes = tk.Frame(caixa_teczinho, bg=CARTAO)
        botoes.pack(anchor="w", pady=(10, 0))
        for rotulo, chave in [("Página de ofertas", "pagina"),
                              ("Instagram", "instagram"),
                              ("Grupo de ofertas", "grupo_ofertas")]:
            tk.Button(botoes, text=rotulo, bg=AMARELO, fg="#241a33", relief="flat",
                      font=(FONTE, 10, "bold"), padx=12, pady=6,
                      command=lambda c=chave: webbrowser.open(LINKS[c]),
                      ).pack(side="left", padx=(0, 8))

        # Cartões de hardware com mini barras
        grade = tk.Frame(corpo, bg=FUNDO)
        grade.pack(fill="x", pady=(0, 14))
        for indice, item in enumerate(dados.cartoes):
            caixa = cartao(grade)
            caixa.grid(row=0, column=indice, sticky="nsew",
                       padx=(0, 12) if indice < 3 else 0)
            grade.columnconfigure(indice, weight=1, uniform="cartoes")
            cabecalho = tk.Frame(caixa, bg=CARTAO)
            cabecalho.pack(fill="x")
            tk.Label(cabecalho, text=item.titulo, bg=CARTAO, fg=MUTED,
                     font=(FONTE, 10, "bold")).pack(side="left")
            tk.Label(cabecalho, text=" ●", bg=CARTAO,
                     fg=cor_estado(item.estado), font=(FONTE, 10)).pack(side="left")
            tk.Label(caixa, text=item.valor, bg=CARTAO, fg=TEXTO,
                     font=(FONTE, 17, "bold")).pack(anchor="w", pady=(4, 0))
            tk.Label(caixa, text=item.detalhe, bg=CARTAO, fg=MUTED,
                     font=(FONTE, 9), wraplength=170,
                     justify="left").pack(anchor="w")
            mini_barra(caixa, item.fracao, item.estado)

        # Verificações completas
        caixa_lista = cartao(corpo)
        caixa_lista.pack(fill="x", pady=(0, 12))
        tk.Label(caixa_lista, text="Verificações da leitura", bg=CARTAO, fg=TEXTO,
                 font=(FONTE, 13, "bold")).pack(anchor="w", pady=(0, 8))
        for item in verificacoes:
            linha = tk.Frame(caixa_lista, bg=CARTAO)
            linha.pack(fill="x", pady=4)
            selo(linha, item.estado)
            tk.Label(linha, text=f"  {item.nome}: {item.detalhe}", bg=CARTAO,
                     fg=TEXTO, font=(FONTE, 11), wraplength=760,
                     justify="left").pack(side="left", anchor="w")

        tk.Label(corpo, text="Leitura apenas: nenhuma configuração foi alterada.",
                 bg=FUNDO, fg=MUTED, font=(FONTE, 10, "italic")).pack(anchor="w")
        janela.update_idletasks()

    # --- seções em cartões -------------------------------------------------
    def mostrar_texto(secao: str, texto: str) -> None:
        marcar_menu(secao)
        limpar_corpo()
        caixa = cartao(corpo)
        caixa.pack(fill="x")
        padrao_selo = re.compile(r"^\[([^\]]+)\]\s*(.*)$")
        for linha_texto in texto.splitlines():
            if not linha_texto.strip():
                tk.Frame(caixa, bg=CARTAO, height=6).pack()
                continue
            casamento = padrao_selo.match(linha_texto.strip())
            if casamento:
                linha = tk.Frame(caixa, bg=CARTAO)
                linha.pack(fill="x", pady=3)
                selo(linha, casamento.group(1))
                tk.Label(linha, text=f"  {casamento.group(2)}", bg=CARTAO,
                         fg=TEXTO, font=(FONTE, 11), wraplength=760,
                         justify="left").pack(side="left", anchor="w")
            elif len(linha_texto) < 64 and not linha_texto.startswith(("-", " ")):
                tk.Label(caixa, text=linha_texto, bg=CARTAO, fg=AMARELO,
                         font=(FONTE, 13, "bold"), wraplength=820,
                         justify="left").pack(anchor="w", pady=(6, 4))
            else:
                tk.Label(caixa, text=linha_texto, bg=CARTAO, fg=TEXTO,
                         font=(FONTE, 11), wraplength=820,
                         justify="left").pack(anchor="w", pady=2)
        janela.update_idletasks()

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
        linhas += [f"[{item['selo']}] {item['nome']}" for item in itens] or [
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
        mostrar_texto("Diagnósticos",
                      "Medindo Rota do Jogo e benchmark leve...\n"
                      "Sem alterar sua rede nem arquivos.")
        janela.update()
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
        "Modo Jogo": texto_modo_jogo,
        "Otimizar": texto_otimizar,
        "Meu PC": lambda: resumo_meu_pc(),
        "Programas": texto_programas,
        "Diagnósticos": texto_diagnosticos,
        "Recuperação": texto_recuperacao,
        "Sobre": texto_sobre,
    }

    for secao in SECOES:
        if secao == "Início":
            comando = mostrar_inicio
        else:
            comando = lambda s=secao: mostrar_texto(s, acoes[s]())
        botao = tk.Button(
            menu, text=secao, anchor="w", relief="flat",
            bg=MENU, fg=TEXTO, activebackground=ROXO_BOTAO, activeforeground=TEXTO,
            font=(FONTE, 12, "bold"), padx=16, pady=9, command=comando,
        )
        botao.pack(fill="x", padx=10, pady=2)
        botoes_menu[secao] = botao

    rodape = tk.Frame(menu, bg=MENU)
    rodape.pack(side="bottom", fill="x", padx=14, pady=16)
    tk.Label(rodape, text="Mira Certa Tech", bg=MENU, fg=MUTED,
             font=(FONTE, 10, "bold")).pack(anchor="w", pady=(0, 6))
    for rotulo, chave in [("Página de ofertas", "pagina"),
                          ("Instagram @miracertatech", "instagram"),
                          ("Grupo de ofertas", "grupo_ofertas")]:
        tk.Button(rodape, text=rotulo, anchor="w", bg=CARTAO, fg=TEXTO,
                  relief="flat", font=(FONTE, 10), padx=10, pady=6,
                  command=lambda c=chave: webbrowser.open(LINKS[c]),
                  ).pack(fill="x", pady=2)

    mostrar_inicio()
    janela.mainloop()
    return 0
