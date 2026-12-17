"""Interface gráfica Tkinter do Mira Certa Hub v0.5.

Visual original da Mira Certa Tech, no espírito da página: cabeçalho
branco com o Teczinho, fundo claro, cartões brancos e roxo/amarelo.
Medidor de saúde renderizado em alta resolução e reduzido, sem
serrilhamento. Somente leitura/análise: nenhum botão aplica ajuste,
apaga arquivo ou instala programa.
"""

from __future__ import annotations

import base64
import math
import re
import struct
import webbrowser
import zlib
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
from .assets import TECZINHO_PNG_B64
from .dashboard import cor_estado, montar_dashboard
from .icons import icone_png_b64
from .links import ASSINATURA, LINKS, MASCOTE, NOME_APP, texto_sobre
from .network import medir_rota
from .system_info import (
    info_sistema,
    listar_inicializacao,
    resumo_meu_pc,
    verificacoes_saude,
)

AMARELO = "#ffd21f"

# Temas alternáveis, identidade própria Mira Certa: claro no espírito
# da página (topo branco, fundo claro, cartões brancos) e escuro
# grafite/roxo para jogar à noite. Padrões genéricos de dashboard,
# sem copiar visual, textos ou assets de outro programa.
TEMAS = {
    "claro": {
        "FUNDO": "#f4f1fa", "MENU": "#2b1650", "CARTAO": "#ffffff",
        "BORDA": "#e3dcf5", "TEXTO": "#241a33", "TEXTO_MENU": "#f5f1ff",
        "MUTED": "#6f6390", "ROXO_BOTAO": "#4a2b8f", "TRILHA": "#e7e0f7",
        "CABECALHO": "#ffffff", "CAB_TEXTO": "#2b1650",
        "DESTAQUE": "#2b1650", "MENU_ATIVO": "#3d2270",
        "MENU_HOVER": "#35205e", "ICONE_MENU": "#c9b8f5",
    },
    "escuro": {
        "FUNDO": "#17121f", "MENU": "#201631", "CARTAO": "#241a33",
        "BORDA": "#3a2c55", "TEXTO": "#f5f1ff", "TEXTO_MENU": "#f5f1ff",
        "MUTED": "#b8a9d9", "ROXO_BOTAO": "#3a2760", "TRILHA": "#3a2c55",
        "CABECALHO": "#201631", "CAB_TEXTO": "#ffd21f",
        "DESTAQUE": "#ffd21f", "MENU_ATIVO": "#33204f",
        "MENU_HOVER": "#2a1b42", "ICONE_MENU": "#b8a9d9",
    },
}

# Paleta ativa (começa no claro); montar() troca ao alternar o tema.
FUNDO = TEMAS["claro"]["FUNDO"]
MENU = TEMAS["claro"]["MENU"]
CARTAO = TEMAS["claro"]["CARTAO"]
BORDA = TEMAS["claro"]["BORDA"]
TEXTO = TEMAS["claro"]["TEXTO"]
TEXTO_MENU = TEMAS["claro"]["TEXTO_MENU"]
MUTED = TEMAS["claro"]["MUTED"]
ROXO_BOTAO = TEMAS["claro"]["ROXO_BOTAO"]
TRILHA = TEMAS["claro"]["TRILHA"]
CABECALHO = TEMAS["claro"]["CABECALHO"]
CAB_TEXTO = TEMAS["claro"]["CAB_TEXTO"]
DESTAQUE = TEMAS["claro"]["DESTAQUE"]
MENU_ATIVO = TEMAS["claro"]["MENU_ATIVO"]
MENU_HOVER = TEMAS["claro"]["MENU_HOVER"]
ICONE_MENU = TEMAS["claro"]["ICONE_MENU"]

PASTA_APP = Path.home() / ".mira-certa-hub"
ARQUIVO_DESFAZER = PASTA_APP / "central-desfazer.json"
ARQUIVO_BENCHMARK = PASTA_APP / "historico-benchmark.json"

SECOES = [
    "Início", "Modo Jogo", "Otimizar", "Meu PC",
    "Programas", "Diagnósticos", "Recuperação", "Sobre",
]

FONTE = "Segoe UI"


def _png_rgb(largura: int, altura: int, linhas: list[bytes]) -> bytes:
    """Codifica PNG RGB com a biblioteca padrão (sem dependência)."""
    def bloco(tipo: bytes, dados: bytes) -> bytes:
        return (struct.pack(">I", len(dados)) + tipo + dados
                + struct.pack(">I", zlib.crc32(tipo + dados) & 0xFFFFFFFF))
    bruto = b"".join(b"\x00" + linha for linha in linhas)
    return (b"\x89PNG\r\n\x1a\n"
            + bloco(b"IHDR", struct.pack(">IIBBBBB", largura, altura, 8, 2, 0, 0, 0))
            + bloco(b"IDAT", zlib.compress(bruto, 6))
            + bloco(b"IEND", b""))


def _hex_rgb(cor: str) -> tuple[int, int, int]:
    return tuple(int(cor[i:i + 2], 16) for i in (1, 3, 5))  # type: ignore[return-value]


def medidor_png_b64(nota: int, cor_progresso: str) -> str:
    """Medidor circular suave com cobertura antisserrilhada.

    A cobertura de cada pixel é calculada pela distância ao arco
    (pontas arredondadas), o que elimina o serrilhamento do arco
    desenhado direto no Canvas.
    """
    largura, altura = 440, 400
    cx, cy, raio, espessura = 220.0, 200.0, 150.0, 30.0
    fundo = _hex_rgb(CARTAO)
    trilha = _hex_rgb(TRILHA)
    progresso = _hex_rgb(cor_progresso)
    fracao = max(0.0, min(1.0, nota / 100.0))
    angulo_inicio = 135.0           # canto inferior esquerdo
    angulo_fim = 135.0 + 270.0 * fracao
    angulo_trilha_fim = 135.0 + 270.0

    def ponto(angulo_graus: float) -> tuple[float, float]:
        rad = math.radians(angulo_graus)
        return cx + raio * math.cos(rad), cy + raio * math.sin(rad)

    inicio = ponto(angulo_inicio)
    fim_progresso = ponto(angulo_fim)
    fim_trilha = ponto(angulo_trilha_fim)

    def cobertura(x: float, y: float, angulo_limite: float,
                  ponta_final: tuple[float, float]) -> float:
        dx, dy = x - cx, y - cy
        dist = math.hypot(dx, dy)
        angulo = math.degrees(math.atan2(dy, dx))
        if angulo < angulo_inicio:
            angulo += 360.0
        if angulo_inicio <= angulo <= angulo_limite:
            distancia = abs(dist - raio)
        else:
            distancia = min(math.hypot(x - inicio[0], y - inicio[1]),
                            math.hypot(x - ponta_final[0], y - ponta_final[1]))
        # cobertura suave na borda (antialiasing)
        return max(0.0, min(1.0, espessura / 2 - distancia + 0.5))

    # Cobertura analítica por pixel (distância ao arco) já suaviza a
    # borda sem precisar de supersampling caro.
    linhas: list[bytes] = []
    for py in range(altura):
        linha = bytearray()
        for px in range(largura):
            x, y = px + 0.5, py + 0.5
            cor = fundo
            ct = cobertura(x, y, angulo_trilha_fim, fim_trilha)
            if ct > 0:
                cor = tuple(fundo[i] + (trilha[i] - fundo[i]) * ct
                            for i in range(3))
            if fracao > 0:
                cp = cobertura(x, y, angulo_fim, fim_progresso)
                if cp > 0:
                    cor = tuple(cor[i] + (progresso[i] - cor[i]) * cp
                                for i in range(3))
            linha += bytes(round(c) for c in cor)
        linhas.append(bytes(linha))
    return base64.b64encode(_png_rgb(largura, altura, linhas)).decode()


def abrir_gui(tema_inicial: str = "claro") -> int:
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

    def montar(tema: str = "claro") -> None:
        global FUNDO, MENU, CARTAO, BORDA, TEXTO, TEXTO_MENU, MUTED
        global ROXO_BOTAO, TRILHA, CABECALHO, CAB_TEXTO, DESTAQUE
        global MENU_ATIVO, MENU_HOVER, ICONE_MENU
        paleta = TEMAS[tema]
        FUNDO, MENU, CARTAO = paleta["FUNDO"], paleta["MENU"], paleta["CARTAO"]
        BORDA, TEXTO = paleta["BORDA"], paleta["TEXTO"]
        TEXTO_MENU, MUTED = paleta["TEXTO_MENU"], paleta["MUTED"]
        ROXO_BOTAO, TRILHA = paleta["ROXO_BOTAO"], paleta["TRILHA"]
        CABECALHO, CAB_TEXTO = paleta["CABECALHO"], paleta["CAB_TEXTO"]
        DESTAQUE = paleta["DESTAQUE"]
        MENU_ATIVO, MENU_HOVER = paleta["MENU_ATIVO"], paleta["MENU_HOVER"]
        ICONE_MENU = paleta["ICONE_MENU"]
        janela.configure(bg=FUNDO)
        for filho in janela.winfo_children():
            filho.destroy()

        # --- cabeçalho branco com o Teczinho ----------------------------------
        cabecalho = tk.Frame(janela, bg=CABECALHO, height=108,
                             highlightbackground=BORDA, highlightthickness=1)
        cabecalho.pack(side="top", fill="x")
        cabecalho.pack_propagate(False)
        try:
            mascote_img = tk.PhotoImage(data=TECZINHO_PNG_B64).subsample(2, 2)
            janela._mascote_img = mascote_img  # segura a referência
            tk.Label(cabecalho, image=mascote_img, bg=CABECALHO).pack(
                side="left", padx=(18, 12), pady=12)
        except Exception:
            tk.Label(cabecalho, text="💀", bg=CABECALHO, fg=CAB_TEXTO,
                     font=(FONTE, 30)).pack(side="left", padx=(18, 12))
        titulos = tk.Frame(cabecalho, bg=CABECALHO)
        titulos.pack(side="left", pady=14)
        tk.Label(titulos, text=NOME_APP, bg=CABECALHO, fg=CAB_TEXTO,
                 font=(FONTE, 24, "bold")).pack(anchor="w")
        tk.Label(titulos, text=f"{MASCOTE} cuida do seu PC · Indicação sem erro",
                 bg=CABECALHO, fg=MUTED, font=(FONTE, 11)).pack(anchor="w")
        atalhos = tk.Frame(cabecalho, bg=CABECALHO)
        atalhos.pack(side="right", padx=18, pady=24)
        tk.Button(atalhos, text="🌙 Tema escuro" if tema == "claro" else "☀️ Tema claro",
                  bg=ROXO_BOTAO, fg=TEXTO_MENU, relief="flat",
                  activebackground="#5b3aa8", activeforeground=TEXTO_MENU,
                  font=(FONTE, 10, "bold"), padx=12, pady=7,
                  command=lambda: montar("escuro" if tema == "claro" else "claro"),
                  ).pack(side="left", padx=(8, 0))
        for rotulo, chave in [("Página de ofertas", "pagina"),
                              ("Instagram", "instagram"),
                              ("Grupo de ofertas", "grupo_ofertas")]:
            tk.Button(atalhos, text=rotulo, bg=AMARELO, fg=MENU, relief="flat",
                      activebackground="#ffe14d", font=(FONTE, 10, "bold"),
                      padx=12, pady=7,
                      command=lambda c=chave: webbrowser.open(LINKS[c]),
                      ).pack(side="left", padx=(8, 0))

        principal = tk.Frame(janela, bg=FUNDO)
        principal.pack(side="top", fill="both", expand=True)

        # --- menu lateral -----------------------------------------------------
        menu = tk.Frame(principal, bg=MENU, width=216)
        menu.pack(side="left", fill="y")
        menu.pack_propagate(False)

        tk.Label(menu, text="MENU", bg=MENU, fg="#c9b8f5",
                 font=(FONTE, 10, "bold")).pack(anchor="w", padx=16, pady=(18, 8))

        # --- área de conteúdo rolável ----------------------------------------
        conteudo = tk.Frame(principal, bg=FUNDO)
        conteudo.pack(side="left", fill="both", expand=True)

        titulo = tk.Label(conteudo, text="Início", bg=FUNDO, fg=DESTAQUE,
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

        secao_atual = {"nome": "Início"}

        def pintar_menu() -> None:
            for nome, item in botoes_menu.items():
                ativo = nome == secao_atual["nome"]
                fundo = MENU_ATIVO if ativo else (
                    MENU_HOVER if item["hover"] else MENU)
                item["linha"].configure(bg=fundo)
                item["indicador"].configure(bg=AMARELO if ativo else fundo)
                item["icone"].configure(bg=fundo, image=item["img_ativo" if ativo else "img"])
                item["texto"].configure(
                    bg=fundo, fg=AMARELO if ativo else TEXTO_MENU,
                    font=(FONTE, 12, "bold" if ativo else "normal"))

        def marcar_menu(secao: str) -> None:
            titulo.configure(text=secao)
            secao_atual["nome"] = secao
            pintar_menu()

        def cartao(pai, **kwargs):
            return tk.Frame(pai, bg=CARTAO, padx=16, pady=14,
                            highlightbackground=BORDA, highlightthickness=1,
                            **kwargs)

        def selo(pai, texto: str) -> None:
            cor = cor_estado(texto)
            tk.Label(pai, text=f" {texto} ", bg=cor,
                     fg=MENU if cor == AMARELO else "#ffffff",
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
            medidor = tk.Canvas(caixa_nota, width=220, height=200, bg=CARTAO,
                                highlightthickness=0)
            medidor.pack()
            cor_nota = cor_estado("ok" if dados.nota >= 75 else
                                  "atencao" if dados.nota >= 50 else "problema")
            imagem_medidor = tk.PhotoImage(
                data=medidor_png_b64(dados.nota, cor_nota)).subsample(2, 2)
            janela._medidor_img = imagem_medidor  # segura a referência
            medidor.create_image(110, 100, image=imagem_medidor)
            medidor.create_text(110, 96, text=str(dados.nota), fill=DESTAQUE,
                                font=(FONTE, 44, "bold"))
            medidor.create_text(110, 132, text="/100", fill=MUTED, font=(FONTE, 12))
            tk.Label(caixa_nota, text=dados.rotulo, bg=CARTAO, fg="#1d9e57",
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
                         wraplength=460, justify="left").pack(anchor="w")
            for item in dados.atencao:
                linha = tk.Frame(caixa_atencao, bg=CARTAO)
                linha.pack(fill="x", pady=3)
                selo(linha, item.estado)
                tk.Label(linha, text=f"  {item.nome} — {item.detalhe}",
                         bg=CARTAO, fg=TEXTO, font=(FONTE, 11),
                         wraplength=380, justify="left").pack(side="left", anchor="w")
                if item.sugestao:
                    tk.Label(caixa_atencao, text=f"      {item.sugestao}",
                             bg=CARTAO, fg=MUTED, font=(FONTE, 10),
                             wraplength=460, justify="left").pack(anchor="w")

            caixa_teczinho = cartao(coluna)
            caixa_teczinho.pack(fill="x")
            tk.Label(caixa_teczinho, text=f"💀 {MASCOTE} indica", bg=CARTAO, fg=DESTAQUE,
                     font=(FONTE, 13, "bold")).pack(anchor="w", pady=(0, 6))
            tk.Label(caixa_teczinho, text=dados.indicacao, bg=CARTAO, fg=TEXTO,
                     font=(FONTE, 11), wraplength=460, justify="left").pack(anchor="w")
            botoes = tk.Frame(caixa_teczinho, bg=CARTAO)
            botoes.pack(anchor="w", pady=(10, 0))
            for rotulo, chave in [("Página de ofertas", "pagina"),
                                  ("Instagram", "instagram"),
                                  ("Grupo de ofertas", "grupo_ofertas")]:
                tk.Button(botoes, text=rotulo, bg=AMARELO, fg=MENU, relief="flat",
                          activebackground="#ffe14d",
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
                         fg=TEXTO, font=(FONTE, 11), wraplength=700,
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
                             fg=TEXTO, font=(FONTE, 11), wraplength=700,
                             justify="left").pack(side="left", anchor="w")
                elif len(linha_texto) < 64 and not linha_texto.startswith(("-", " ")):
                    tk.Label(caixa, text=linha_texto, bg=CARTAO, fg=DESTAQUE,
                             font=(FONTE, 13, "bold"), wraplength=760,
                             justify="left").pack(anchor="w", pady=(6, 4))
                else:
                    tk.Label(caixa, text=linha_texto, bg=CARTAO, fg=TEXTO,
                             font=(FONTE, 11), wraplength=760,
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

        # Ícones limpos, sem quadradinho atrás: glifo próprio em PNG
        # transparente, roxo claro no repouso e amarelo no ativo.
        janela._icones_menu = []
        for secao in SECOES:
            if secao == "Início":
                comando = mostrar_inicio
            else:
                comando = lambda s=secao: mostrar_texto(s, acoes[s]())
            linha = tk.Frame(menu, bg=MENU, cursor="hand2")
            linha.pack(fill="x", padx=8, pady=1)
            indicador = tk.Frame(linha, bg=MENU, width=3)
            indicador.pack(side="left", fill="y")
            img = tk.PhotoImage(data=icone_png_b64(secao, ICONE_MENU)).subsample(2, 2)
            img_ativo = tk.PhotoImage(data=icone_png_b64(secao, AMARELO)).subsample(2, 2)
            janela._icones_menu += [img, img_ativo]
            icone = tk.Label(linha, image=img, bg=MENU)
            icone.pack(side="left", padx=(12, 10), pady=7)
            texto = tk.Label(linha, text=secao, bg=MENU, fg=TEXTO_MENU,
                             font=(FONTE, 12), anchor="w")
            texto.pack(side="left", fill="x", expand=True, pady=7)
            item = {"linha": linha, "indicador": indicador, "icone": icone,
                    "texto": texto, "img": img, "img_ativo": img_ativo,
                    "hover": False}
            botoes_menu[secao] = item
            for widget in (linha, indicador, icone, texto):
                widget.bind("<Button-1>", lambda _e, c=comando: c())
                widget.bind("<Enter>", lambda _e, i=item: (
                    i.__setitem__("hover", True), pintar_menu()))
                widget.bind("<Leave>", lambda _e, i=item: (
                    i.__setitem__("hover", False), pintar_menu()))

        rodape = tk.Frame(menu, bg=MENU)
        rodape.pack(side="bottom", fill="x", padx=14, pady=16)
        tk.Label(rodape, text=f"Mira Certa Tech · v{__version__}", bg=MENU, fg="#c9b8f5",
                 font=(FONTE, 10, "bold")).pack(anchor="w", pady=(0, 6))
        for rotulo, chave in [("Página de ofertas", "pagina"),
                              ("Instagram", "instagram"),
                              ("Grupo de ofertas", "grupo_ofertas")]:
            tk.Button(rodape, text=rotulo, anchor="w", bg=ROXO_BOTAO, fg=TEXTO_MENU,
                      activebackground="#5b3aa8", activeforeground=TEXTO_MENU,
                      relief="flat", font=(FONTE, 10), padx=10, pady=6,
                      command=lambda c=chave: webbrowser.open(LINKS[c]),
                      ).pack(fill="x", pady=2)

        mostrar_inicio()

    montar(tema_inicial if tema_inicial in TEMAS else "claro")
    janela.mainloop()
    return 0
