"""Interface gráfica Tkinter do Mira Certa Hub.

Identidade própria Mira Certa: grafite/roxo escuro + amarelo, Teczinho
como texto/mascote da marca, sem asset copiado de nenhum outro app.
Somente leitura nesta versão.
"""

from __future__ import annotations

import webbrowser

from .core import itens_atencao, melhor_alvo, nota_saude, rotulo_nota
from .links import ASSINATURA, LINKS, MASCOTE, NOME_APP
from .network import medir_rota
from .system_info import listar_inicializacao, resumo_meu_pc, verificacoes_saude

FUNDO = "#17121f"       # grafite roxo
CARTAO = "#241a33"      # roxo escuro
TEXTO = "#f5f1ff"
AMARELO = "#ffd21f"
MUTED = "#b8a9d9"


def abrir_gui() -> int:
    try:
        import tkinter as tk
    except ImportError:
        print("Tkinter indisponível neste Python. Use a linha de comando: python -m app saude")
        return 1

    janela = tk.Tk()
    janela.title(f"{NOME_APP} {ASSINATURA}")
    janela.geometry("760x560")
    janela.configure(bg=FUNDO)

    tk.Label(janela, text=f"🎯 {NOME_APP}", bg=FUNDO, fg=AMARELO,
             font=("Segoe UI", 20, "bold")).pack(anchor="w", padx=20, pady=(16, 0))
    tk.Label(janela, text=f"{ASSINATURA} · o {MASCOTE} cuida do seu PC",
             bg=FUNDO, fg=MUTED, font=("Segoe UI", 11)).pack(anchor="w", padx=20)

    saida = tk.Text(janela, bg=CARTAO, fg=TEXTO, wrap="word",
                    font=("Consolas", 11), relief="flat", padx=12, pady=12)
    saida.pack(fill="both", expand=True, padx=20, pady=16)

    def mostrar(texto: str) -> None:
        saida.delete("1.0", "end")
        saida.insert("end", texto)

    def acao_saude() -> None:
        itens = listar_inicializacao()
        verificacoes = verificacoes_saude(itens_inicializacao=len(itens))
        nota = nota_saude(verificacoes)
        linhas = [f"Nota de saúde: {nota}/100 — {rotulo_nota(nota)}", ""]
        for v in verificacoes:
            linhas.append(f"[{v.estado}] {v.nome}: {v.detalhe}")
            if v.sugestao:
                linhas.append(f"    -> {v.sugestao}")
        atencao = itens_atencao(verificacoes)
        if atencao:
            linhas += ["", "O que merece atenção:"] + [f"- {v.nome}" for v in atencao]
        linhas += ["", "Leitura apenas: nenhuma configuração foi alterada."]
        mostrar("\n".join(linhas))

    def acao_meu_pc() -> None:
        mostrar(resumo_meu_pc())

    def acao_rota() -> None:
        mostrar("Medindo ping... (sem alterar sua rede)")
        janela.update_idletasks()
        resultados = medir_rota()
        linhas = ["Rota do Jogo — fase 1", ""] + [r.resumo() for r in resultados]
        melhor = melhor_alvo(resultados)
        if melhor:
            linhas += ["", f"Melhor resposta medida: {melhor.alvo} ({melhor.media_ms} ms)"]
        mostrar("\n".join(linhas))

    def acao_inicializacao() -> None:
        itens = listar_inicializacao()
        if not itens:
            mostrar("Nenhum item de inicialização listado neste sistema.")
            return
        mostrar(f"{len(itens)} itens abrem com o sistema:\n\n"
                + "\n".join(f"- {item['nome']}" for item in itens))

    botoes = tk.Frame(janela, bg=FUNDO)
    botoes.pack(fill="x", padx=20, pady=(0, 8))
    for rotulo, acao in [
        ("Nota de saúde", acao_saude),
        ("Meu PC", acao_meu_pc),
        ("Rota do Jogo", acao_rota),
        ("Inicialização", acao_inicializacao),
    ]:
        tk.Button(botoes, text=rotulo, command=acao, bg=AMARELO, fg="#241a33",
                  font=("Segoe UI", 11, "bold"), relief="flat", padx=12, pady=6,
                  ).pack(side="left", padx=(0, 8))

    rodape = tk.Frame(janela, bg=FUNDO)
    rodape.pack(fill="x", padx=20, pady=(0, 16))
    for rotulo, chave in [("Página de ofertas", "pagina"),
                          ("Instagram @miracertatech", "instagram"),
                          ("Grupo de ofertas", "grupo_ofertas")]:
        tk.Button(rodape, text=rotulo, bg=CARTAO, fg=TEXTO, relief="flat",
                  font=("Segoe UI", 10),
                  command=lambda c=chave: webbrowser.open(LINKS[c]),
                  ).pack(side="left", padx=(0, 8))

    mostrar(f"Fala, guerreiro! Sou o {MASCOTE}. Clique em Nota de saúde para "
            "analisar a máquina — somente leitura, nada é alterado sem sua confirmação.")
    janela.mainloop()
    return 0
