"""Interface gráfica Tkinter do Mira Certa Hub v1.2 (Etapa 3).

Estrutura aprovada pelo Marcos em 23/12/2026, na mesma ordem de
seções da referência de funções: Início, Pós-formatação, Programas,
Otimizar, Meu PC, Diagnósticos, Recuperação e Configurações. Código,
textos, ícones e marca são próprios da Mira Certa Tech.

Etapa 2 (feedback do Marcos ao testar a v1.0):
- **Fluidez**: toda leitura pesada roda em thread separada, com
  "Analisando..." na tela e a interface sempre responsiva.
- **Aplicar de verdade, com confirmação**: instalar programas via
  winget (um por vez, resultado na tela, registro na Central
  Desfazer) e limpeza real dos temporários seguros (antes/depois
  medido; arquivo apagado não volta e a tela avisa).

Etapa 3 (feedback do Marcos ao testar a v1.1: "em relação a
definição e cores não mudou nada"):
- **Visual de verdade**: menu lateral em roxo profundo saturado com
  texto branco e item ativo em pill branca, faixa em degradê roxo
  atrás do Teczinho, área de conteúdo quase branca e cartões brancos
  com sombra em camadas (duas molduras deslocadas) + borda fina —
  definição e contraste sem copiar o visual de ninguém. Só muda a
  apresentação: funções, fluxos, textos e a fluidez são os mesmos.
Regra permanente: analisar → mostrar → confirmar → aplicar.
"""

from __future__ import annotations

import base64
import math
import re
import struct
import threading
import webbrowser
import zlib
from pathlib import Path

from . import __version__
from .analysis import (
    HistoricoBenchmark,
    analisar_modo_jogo,
    executar_benchmark,
    formatar_bytes,
    inicializacao_com_selos,
    listar_programas,
)
from .core import CentralDesfazer, melhor_alvo
from .assets import TECZINHO_PNG_B64, TECZINHO_TAMANHO
from .dashboard import cor_estado, montar_dashboard
from .icons import icone_png_b64
from .instalacao import (
    desinstalar_por_id,
    extrair_id_winget,
    instalar_programas,
    no_windows,
    winget_disponivel,
)
from .limpeza import alvos_limpeza_segura, executar_limpeza, medir_alvos
from .links import ASSINATURA, LINKS, MASCOTE, NOME_APP, texto_sobre
from .programas_catalogo import (
    categorias as categorias_programas,
    plano_revisao,
    programas_da_categoria,
)
from .network import medir_rota
from .updater import (
    ErroAtualizacao,
    abrir_instalador,
    baixar_atualizacao,
    verificar_atualizacao,
)
from .system_info import (
    desempenho_agora,
    info_detalhada,
    info_sistema,
    listar_inicializacao,
    resumo_meu_pc,
    verificacoes_saude,
)

AMARELO = "#ffd21f"  # destaque pontual (selo), não mais cor de botão
AZUL = "#1d4ed8"          # cor de ação principal (Etapa 2: saturada)
AZUL_CLARO = "#0284c7"    # fim do degradê azul próprio (saturado)
AZUL_ATIVO = "#0369a1"    # ícone/texto ativo no menu roxo

# Temas alternáveis, identidade própria Mira Certa: claro no espírito
# da página (topo branco, fundo claro, cartões brancos) e escuro
# grafite/roxo para jogar à noite. Padrões genéricos de dashboard,
# sem copiar visual, textos ou assets de outro programa.
TEMAS = {
    "claro": {
        # Etapa 3: menu lateral em ROXO PROFUNDO saturado com texto
        # branco e item ativo em pill branca (a definição que faltou
        # na Etapa 2, sem copiar o visual da referência); área de
        # conteúdo quase branca (#f6f4fc) e cartões brancos com
        # sombra em camadas (SOMBRA firme + SOMBRA_SUAVE) e borda
        # fina definida. Identidade Mira Certa: roxo + Teczinho.
        "FUNDO": "#f6f4fc", "MENU": "#4c1d95", "CARTAO": "#ffffff",
        "BORDA": "#9a7fd0", "SOMBRA": "#c3b2e8",
        "TEXTO": "#1c1130", "TEXTO_MENU": "#ffffff",
        "MUTED": "#51436e", "ROXO_BOTAO": "#7c3aed", "TRILHA": "#d3c6f3",
        "CABECALHO": "#ffffff", "CAB_TEXTO": "#2b1650",
        "DESTAQUE": "#2b1650", "MENU_ATIVO": "#ffffff",
        "MENU_HOVER": "#5b21b6", "ICONE_MENU": "#c4b5fd",
        "ICONE_ATIVO": "#1d4ed8", "CARD_MENU": "#ffffff",
        "MENU_TOPO": "#6d28d9", "MENU_MUTED": "#d6c8fa",
        "SOMBRA_SUAVE": "#e0d7f7",
    },
    "escuro": {
        # Tema escuro: ajuste mínimo da Etapa 3 (novas chaves e a
        # mesma sombra em camadas); o foco do redesenho é o claro.
        "FUNDO": "#17121f", "MENU": "#201631", "CARTAO": "#241a33",
        "BORDA": "#5d4896", "SOMBRA": "#0d0817",
        "TEXTO": "#f5f1ff", "TEXTO_MENU": "#f5f1ff",
        "MUTED": "#c2b2e2", "ROXO_BOTAO": "#3a2760", "TRILHA": "#3a2c55",
        "CABECALHO": "#201631", "CAB_TEXTO": "#ffffff",
        "DESTAQUE": "#7dd3fc", "MENU_ATIVO": "#33204f",
        "MENU_HOVER": "#2a1b42", "ICONE_MENU": "#b8a9d9",
        "ICONE_ATIVO": "#7dd3fc", "CARD_MENU": "#2b1d47",
        "MENU_TOPO": "#2e1a52", "MENU_MUTED": "#c2b2e2",
        "SOMBRA_SUAVE": "#100a1a",
    },
}

# Paleta ativa (começa no claro); montar() troca ao alternar o tema.
FUNDO = TEMAS["claro"]["FUNDO"]
MENU = TEMAS["claro"]["MENU"]
CARTAO = TEMAS["claro"]["CARTAO"]
BORDA = TEMAS["claro"]["BORDA"]
SOMBRA = TEMAS["claro"]["SOMBRA"]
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
ICONE_ATIVO = TEMAS["claro"]["ICONE_ATIVO"]
CARD_MENU = TEMAS["claro"]["CARD_MENU"]
MENU_TOPO = TEMAS["claro"]["MENU_TOPO"]
MENU_MUTED = TEMAS["claro"]["MENU_MUTED"]
SOMBRA_SUAVE = TEMAS["claro"]["SOMBRA_SUAVE"]

PASTA_APP = Path.home() / ".mira-certa-hub"
ARQUIVO_DESFAZER = PASTA_APP / "central-desfazer.json"
ARQUIVO_BENCHMARK = PASTA_APP / "historico-benchmark.json"

SECOES = [
    "Início", "Pós-formatação", "Programas", "Otimizar", "Meu PC",
    "Diagnósticos", "Recuperação", "Configurações",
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


def _png_rgba(largura: int, altura: int, linhas: list[bytes]) -> bytes:
    def bloco(tipo: bytes, dados: bytes) -> bytes:
        return (struct.pack(">I", len(dados)) + tipo + dados
                + struct.pack(">I", zlib.crc32(tipo + dados) & 0xFFFFFFFF))
    bruto = b"".join(b"\x00" + linha for linha in linhas)
    return (b"\x89PNG\r\n\x1a\n"
            + bloco(b"IHDR", struct.pack(">IIBBBBB", largura, altura, 8, 6, 0, 0, 0))
            + bloco(b"IDAT", zlib.compress(bruto, 6))
            + bloco(b"IEND", b""))


def botao_png_b64(largura: int, altura: int, cor_ini: str, cor_fim: str,
                  brilho: float = 0.0) -> str:
    """Retângulo arredondado em degradê, PNG transparente antisserrilhado."""
    ini, fim = _hex_rgb(cor_ini), _hex_rgb(cor_fim)
    raio = altura / 2 - 1
    linhas: list[bytes] = []
    for py in range(altura):
        linha = bytearray()
        y = py + 0.5
        for px in range(largura):
            x = px + 0.5
            # distância ao retângulo arredondado (SDF)
            qx = abs(x - largura / 2) - (largura / 2 - raio)
            qy = abs(y - altura / 2) - (altura / 2 - raio)
            dist = (math.hypot(max(qx, 0.0), max(qy, 0.0))
                    + min(max(qx, qy), 0.0) - raio)
            cobertura = max(0.0, min(1.0, 0.5 - dist))
            t = px / max(1, largura - 1)
            cor = [ini[i] + (fim[i] - ini[i]) * t for i in range(3)]
            if brilho:
                cor = [c + (255 - c) * brilho for c in cor]
            linha += bytes((*[round(c) for c in cor], round(cobertura * 255)))
        linhas.append(bytes(linha))
    return base64.b64encode(_png_rgba(largura, altura, linhas)).decode()


def _hex_rgb(cor: str) -> tuple[int, int, int]:
    return tuple(int(cor[i:i + 2], 16) for i in (1, 3, 5))  # type: ignore[return-value]


def degrade_vertical_png_b64(largura: int, altura: int, cor_topo: str,
                             cor_base: str) -> str:
    """Retângulo em degradê vertical, PNG opaco gerado em código.

    Uma cor por linha (o degradê é vertical), então montar a imagem
    é barato. Etapa 3: faixa atrás do Teczinho no topo do menu
    lateral, do roxo vivo do topo ao roxo profundo do menu.
    """
    ini, fim = _hex_rgb(cor_topo), _hex_rgb(cor_base)
    linhas: list[bytes] = []
    for py in range(altura):
        t = py / max(1, altura - 1)
        cor = bytes(round(ini[i] + (fim[i] - ini[i]) * t) for i in range(3))
        linhas.append(cor * largura)
    return base64.b64encode(_png_rgb(largura, altura, linhas)).decode()


def medidor_png_b64(nota: int, cor_progresso: str,
                    cor_progresso_fim: str | None = None) -> str:
    """Medidor circular suave com cobertura antisserrilhada.

    A cobertura de cada pixel é calculada pela distância ao arco
    (pontas arredondadas), o que elimina o serrilhamento do arco
    desenhado direto no Canvas.
    """
    largura, altura = 440, 400
    cx, cy, raio, espessura = 220.0, 200.0, 150.0, 30.0
    fundo = _hex_rgb(CARTAO)
    trilha = _hex_rgb(TRILHA)
    progresso_ini = _hex_rgb(cor_progresso)
    progresso_fim = _hex_rgb(cor_progresso_fim or cor_progresso)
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
                    # degradê ao longo do arco: início -> fim da nota
                    angulo_px = math.degrees(math.atan2(y - cy, x - cx))
                    if angulo_px < angulo_inicio:
                        angulo_px += 360.0
                    t = max(0.0, min(1.0, (angulo_px - angulo_inicio)
                                     / max(1.0, angulo_fim - angulo_inicio)))
                    progresso = tuple(
                        progresso_ini[i] + (progresso_fim[i] - progresso_ini[i]) * t
                        for i in range(3))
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
    # Etapa 3: altura padrão 720 -> 800. A barra lateral inteira
    # (topo + 8 seções + card Mira Certa + versão + botão de
    # atualização) pede ~761px e ficava cortada embaixo na altura
    # antiga — o botão "Verificar atualização" sumia da tela. O
    # tamanho mínimo continua 920x600.
    janela.geometry("1120x800")
    janela.minsize(920, 600)
    janela.configure(bg=FUNDO)

    def montar(tema: str = "claro") -> None:
        global FUNDO, MENU, CARTAO, BORDA, SOMBRA, TEXTO, TEXTO_MENU, MUTED
        global ROXO_BOTAO, TRILHA, CABECALHO, CAB_TEXTO, DESTAQUE
        global MENU_ATIVO, MENU_HOVER, ICONE_MENU, ICONE_ATIVO, CARD_MENU
        global MENU_TOPO, MENU_MUTED, SOMBRA_SUAVE
        paleta = TEMAS[tema]
        FUNDO, MENU, CARTAO = paleta["FUNDO"], paleta["MENU"], paleta["CARTAO"]
        BORDA, SOMBRA = paleta["BORDA"], paleta["SOMBRA"]
        TEXTO = paleta["TEXTO"]
        TEXTO_MENU, MUTED = paleta["TEXTO_MENU"], paleta["MUTED"]
        ROXO_BOTAO, TRILHA = paleta["ROXO_BOTAO"], paleta["TRILHA"]
        CABECALHO, CAB_TEXTO = paleta["CABECALHO"], paleta["CAB_TEXTO"]
        DESTAQUE = paleta["DESTAQUE"]
        MENU_ATIVO, MENU_HOVER = paleta["MENU_ATIVO"], paleta["MENU_HOVER"]
        ICONE_MENU = paleta["ICONE_MENU"]
        ICONE_ATIVO, CARD_MENU = paleta["ICONE_ATIVO"], paleta["CARD_MENU"]
        MENU_TOPO = paleta["MENU_TOPO"]
        MENU_MUTED = paleta["MENU_MUTED"]
        SOMBRA_SUAVE = paleta["SOMBRA_SUAVE"]
        janela.configure(bg=FUNDO)
        for filho in janela.winfo_children():
            filho.destroy()

        def _misturar(cor_a: str, cor_b: str, t: float) -> str:
            a, b = _hex_rgb(cor_a), _hex_rgb(cor_b)
            return "#%02x%02x%02x" % tuple(
                round(a[i] + (b[i] - a[i]) * t) for i in range(3))

        def _retangulo_arredondado(tela, x0, y0, x1, y1, raio, **kwargs):
            pontos = [
                x0 + raio, y0, x1 - raio, y0, x1, y0, x1, y0 + raio,
                x1, y1 - raio, x1, y1, x1 - raio, y1, x0 + raio, y1,
                x0, y1, x0, y1 - raio, x0, y0 + raio, x0, y0,
            ]
            return tela.create_polygon(pontos, smooth=True, **kwargs)

        def botao_degrade(pai, texto, comando, fundo_pai,
                          cor_ini=AZUL, cor_fim=AZUL_CLARO):
            """Botão de ação em degradê próprio, texto branco."""
            largura = max(104, len(texto) * 8 + 34)
            altura = 36
            tela = tk.Canvas(pai, width=largura, height=altura, bg=fundo_pai,
                             highlightthickness=0, cursor="hand2")
            imagens = {}

            def desenhar(brilho=0.0):
                if brilho not in imagens:
                    imagens[brilho] = tk.PhotoImage(data=botao_png_b64(
                        largura, altura, cor_ini, cor_fim, brilho))
                    janela._botoes_degrade = getattr(
                        janela, "_botoes_degrade", []) + [imagens[brilho]]
                tela.delete("all")
                tela.create_image(largura / 2, altura / 2, image=imagens[brilho])
                tela.create_text(largura / 2, altura / 2, text=texto,
                                 fill="#ffffff", font=(FONTE, 10, "bold"))

            desenhar()
            tela.bind("<Button-1>", lambda _e: comando())
            tela.bind("<Enter>", lambda _e: desenhar(0.14))
            tela.bind("<Leave>", lambda _e: desenhar())
            return tela

        # v1.0: sem cabeçalho superior — o Teczinho e o nome do app
        # moram no topo do menu lateral (estrutura nova).
        principal = tk.Frame(janela, bg=FUNDO)
        principal.pack(side="top", fill="both", expand=True)

        # --- menu lateral com quina arredondada ------------------------------
        # Canvas de fundo claro com forma roxa de cantos direitos
        # arredondados (padrão genérico de dashboard); o conteúdo vive
        # num quadro interno mais estreito para a curva aparecer.
        menu_tela = tk.Canvas(principal, bg=FUNDO, width=228,
                              highlightthickness=0)
        menu_tela.pack(side="left", fill="y", pady=10)
        menu_tela.pack_propagate(False)
        # Etapa 3: quadro interno 204 -> 216px (único ajuste de
        # layout da etapa) para o card Mira Certa do rodapé caber
        # sem truncar texto; a forma roxa atrás continua a mesma.
        menu = tk.Frame(menu_tela, bg=MENU, width=216)
        janela_menu = menu_tela.create_window((0, 0), window=menu,
                                              anchor="nw", width=216)

        def desenhar_fundo_menu(_evento=None):
            altura_menu = max(menu_tela.winfo_height(), 10)
            menu_tela.delete("fundo_menu")
            _retangulo_arredondado(menu_tela, -28, 0, 218, altura_menu, 24,
                                   fill=MENU, outline=BORDA,
                                   tags="fundo_menu")
            menu_tela.tag_lower("fundo_menu")
            menu_tela.itemconfigure(janela_menu, height=altura_menu)

        menu_tela.bind("<Configure>", desenhar_fundo_menu)

        # --- topo do menu: degradê + Teczinho + nome do app -------------
        # Etapa 3: faixa em degradê vertical roxo (PNG gerado em
        # código) atrás do mascote e do nome — do roxo vivo
        # (MENU_TOPO) ao roxo profundo do menu (MENU). O degradê fica
        # nesta faixa porque os itens do menu são quadros opacos: um
        # degradê de altura inteira ficaria escondido atrás deles.
        # Teczinho sem arco: PNG no tamanho exato de exibição, gerado
        # da arte 1600x1600 da página (sem subsample do Tkinter).
        topo_menu = tk.Frame(menu, bg=MENU)
        topo_menu.pack(fill="x")
        tela_topo = tk.Canvas(topo_menu, width=216, height=178, bg=MENU,
                              highlightthickness=0)
        tela_topo.pack()
        gradiente_topo = tk.PhotoImage(data=degrade_vertical_png_b64(
            216, 178, MENU_TOPO, MENU))
        janela._gradiente_topo = gradiente_topo  # segura a referência
        tela_topo.create_image(0, 0, anchor="nw", image=gradiente_topo)
        try:
            mascote_img = tk.PhotoImage(data=TECZINHO_PNG_B64)
            janela._mascote_img = mascote_img  # segura a referência
            tela_topo.create_image(108, 64, image=mascote_img)
        except Exception:
            tela_topo.create_text(108, 64, text="💀", fill="#ffffff",
                                  font=(FONTE, 44))
        tela_topo.create_text(108, 144, text=NOME_APP, fill="#ffffff",
                              font=(FONTE, 16, "bold"))
        tela_topo.create_text(108, 166,
                              text=f"{MASCOTE} cuida do seu PC",
                              fill=MENU_MUTED, font=(FONTE, 9))

        # --- área de conteúdo rolável ----------------------------------------
        conteudo = tk.Frame(principal, bg=FUNDO)
        conteudo.pack(side="left", fill="both", expand=True)

        titulo = tk.Label(conteudo, text="Início", bg=FUNDO, fg=DESTAQUE,
                          font=(FONTE, 24, "bold"))
        titulo.pack(anchor="w", padx=24, pady=(18, 0))
        subtitulo = tk.Label(conteudo, text="Analisar → mostrar → confirmar → aplicar",
                             bg=FUNDO, fg=MUTED, font=(FONTE, 12))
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

        # Etapa 2 (fluidez): contador de navegação. Cada troca de
        # tela invalida conclusões de threads antigas, para uma
        # análise atrasada não desenhar por cima da tela atual.
        navegacao = {"id": 0}

        def limpar_corpo() -> None:
            navegacao["id"] += 1
            for filho in corpo.winfo_children():
                filho.destroy()
            rolagem.yview_moveto(0)

        def em_segundo_plano(trabalho, ao_concluir) -> None:
            """Roda `trabalho()` em thread separada (a janela não
            congela) e entrega o resultado na thread principal.
            Exceções chegam como resultado para a tela mostrar."""
            def alvo() -> None:
                try:
                    resultado = trabalho()
                except Exception as exc:  # noqa: BLE001 - vira aviso na tela
                    resultado = exc
                janela.after(0, lambda: ao_concluir(resultado))

            threading.Thread(target=alvo, daemon=True).start()

        secao_atual = {"nome": "Início"}

        def pintar_menu() -> None:
            for nome, item in botoes_menu.items():
                ativo = nome == secao_atual["nome"]
                fundo = MENU_ATIVO if ativo else (
                    MENU_HOVER if item["hover"] else MENU)
                item["linha"].configure(bg=fundo)
                item["indicador"].configure(bg=ICONE_ATIVO if ativo else fundo)
                item["icone"].configure(bg=fundo, image=item["img_ativo" if ativo else "img"])
                item["texto"].configure(
                    bg=fundo, fg=ICONE_ATIVO if ativo else TEXTO_MENU,
                    font=(FONTE, 12, "bold" if ativo else "normal"))

        def marcar_menu(secao: str) -> None:
            titulo.configure(text=secao)
            secao_atual["nome"] = secao
            pintar_menu()

        class _Cartao(tk.Frame):
            """Parte visível do cartão (fundo do cartão + borda fina).

            Quem usa o cartão continua tratando ele como um quadro
            só para posicionar: pack/grid chamados no cartão agem na
            moldura externa, que carrega as camadas de sombra. Sem
            isso, um `caixa.pack(...)` empacotaria o miolo dentro da
            moldura de novo.

            O destroy NÃO é redirecionado de propósito: destruir um
            ancestral (trocar de seção destrói o corpo inteiro) já
            destrói o cartão como filho da moldura, e um destroy
            redirecionado chamaria a moldura de volta no meio dessa
            destruição, em recursão sem fim (bug real, pego no smoke
            test da Etapa 3). Para remover um cartão avulso, use
            remover(), que destrói a moldura inteira de uma vez.
            """

            _moldura = None  # preenchido por cartao() ao montar

            def pack(self, *args, **kwargs):
                if self._moldura is not None:
                    return self._moldura.pack(*args, **kwargs)
                return super().pack(*args, **kwargs)

            def grid(self, *args, **kwargs):
                if self._moldura is not None:
                    return self._moldura.grid(*args, **kwargs)
                return super().grid(*args, **kwargs)

            def remover(self) -> None:
                """Destrói o cartão inteiro: miolo + moldura/sombra."""
                if self._moldura is not None:
                    self._moldura.destroy()
                else:
                    super().destroy()

        def cartao(pai, **kwargs):
            """Cartão branco com sombra em camadas e borda fina.

            Etapa 3: a "sombra" da Etapa 2 era uma faixa DENTRO do
            cartão e o conjunto continuou lavado. Agora a sombra é
            moldura de verdade: duas camadas em tons de roxo suave
            deslocadas para baixo e para a direita (4px+2px embaixo,
            3px+2px à direita) atrás do cartão branco de borda fina
            (1px). É a simulação de sombra mais convincente que o
            Tkinter permite sem dependência externa — ele não tem
            sombra com desfoque nativa.
            """
            moldura = tk.Frame(pai, bg=pai.cget("bg"))
            camada_suave = tk.Frame(moldura, bg=SOMBRA_SUAVE)
            camada_suave.pack(fill="both", expand=True)
            camada_firme = tk.Frame(camada_suave, bg=SOMBRA)
            camada_firme.pack(fill="both", expand=True,
                              padx=(0, 2), pady=(0, 2))
            caixa = _Cartao(camada_firme, bg=CARTAO, padx=18, pady=16,
                            highlightbackground=BORDA, highlightthickness=1,
                            **kwargs)
            tk.Frame.pack(caixa, fill="both", expand=True,
                          padx=(0, 3), pady=(0, 4))
            caixa._moldura = moldura
            return caixa

        def rotulo_carregando(pai, texto: str = "Analisando..."):
            """Indicador simples enquanto a thread de leitura roda."""
            caixa = cartao(pai)
            caixa.pack(fill="x")
            tk.Label(caixa, text=f"⏳ {texto}", bg=CARTAO, fg=DESTAQUE,
                     font=(FONTE, 13, "bold")).pack(anchor="w")
            tk.Label(caixa, text="A janela continua livre — pode "
                                 "trocar de seção enquanto isso.",
                     bg=CARTAO, fg=MUTED, font=(FONTE, 10)).pack(
                         anchor="w", pady=(4, 0))
            return caixa

        def cartao_erro(pai, texto: str) -> None:
            caixa = cartao(pai)
            caixa.pack(fill="x")
            tk.Label(caixa, text=texto, bg=CARTAO, fg=TEXTO,
                     font=(FONTE, 11), wraplength=720,
                     justify="left").pack(anchor="w")

        def selo(pai, texto: str) -> None:
            cor = cor_estado(texto)
            tk.Label(pai, text=f" {texto} ", bg=cor,
                     fg="#241a33" if cor in (AMARELO, "#e8a812") else "#ffffff",
                     font=(FONTE, 9, "bold"), padx=8, pady=3).pack(side="left")

        def mini_barra(pai, fracao: float, estado: str) -> None:
            tela = tk.Canvas(pai, height=10, bg=CARTAO, highlightthickness=0)
            tela.pack(fill="x", pady=(9, 2))

            def desenhar(_evento=None):
                largura = max(tela.winfo_width(), 10)
                tela.delete("all")
                # trilho e progresso com pontas arredondadas
                tela.create_oval(0, 1, 8, 9, fill=TRILHA, outline="")
                tela.create_rectangle(4, 1, largura - 4, 9, fill=TRILHA, outline="")
                tela.create_oval(largura - 8, 1, largura, 9, fill=TRILHA, outline="")
                fim = max(8, largura * max(0.0, min(1.0, fracao)))
                cor = cor_estado(estado)
                tela.create_oval(0, 1, 8, 9, fill=cor, outline="")
                tela.create_rectangle(4, 1, fim - 4, 9, fill=cor, outline="")
                tela.create_oval(fim - 8, 1, fim, 9, fill=cor, outline="")

            tela.bind("<Configure>", desenhar)

        # --- dashboard do Início ---------------------------------------------
        def mostrar_inicio() -> None:
            """Início: a análise roda em thread (Etapa 2, fluidez)."""
            marcar_menu("Início")
            limpar_corpo()
            meu_id = navegacao["id"]
            rotulo_carregando(corpo, "Analisando o PC...")

            def trabalho():
                itens = listar_inicializacao()
                info = info_sistema()
                verificacoes = verificacoes_saude(
                    info, itens_inicializacao=len(itens))
                dados = montar_dashboard(info, verificacoes, len(itens))
                return itens, info, verificacoes, dados

            def concluir(resultado) -> None:
                if meu_id != navegacao["id"]:
                    return  # usuário já trocou de seção
                limpar_corpo()
                if isinstance(resultado, Exception):
                    cartao_erro(corpo, "Não consegui analisar o PC agora: "
                                       f"{resultado}")
                    return
                itens, info, verificacoes, dados = resultado
                _inicio_conteudo(itens, info, verificacoes, dados)

            em_segundo_plano(trabalho, concluir)

        def _inicio_conteudo(itens, info, verificacoes, dados) -> None:
            # Barra de ações: analisar de novo + acessos rápidos
            acoes_inicio = tk.Frame(corpo, bg=FUNDO)
            acoes_inicio.pack(fill="x", pady=(2, 12))
            botao_degrade(acoes_inicio, "🔄 Analisar PC", mostrar_inicio,
                          FUNDO).pack(side="left", padx=(0, 8))
            for rotulo, destino in [
                ("Pós-formatação", lambda: mostrar_texto(
                    "Pós-formatação", texto_pos_formatacao())),
                ("Programas", lambda: mostrar_programas()),
                ("Testar internet", lambda: mostrar_diagnosticos()),
                ("Desfazer alterações", lambda: mostrar_recuperacao()),
            ]:
                tk.Button(acoes_inicio, text=rotulo, relief="flat", cursor="hand2",
                          bg=CARTAO, fg=TEXTO, activebackground=MENU_HOVER,
                          activeforeground=TEXTO, highlightbackground=BORDA,
                          highlightthickness=1, font=(FONTE, 10),
                          padx=12, pady=8, command=destino,
                          ).pack(side="left", padx=(0, 8))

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
            cor_ini, cor_fim = (
                (AZUL, AZUL_CLARO) if dados.nota >= 75 else
                ("#d97706", "#f59e0b") if dados.nota >= 50 else
                ("#dc2626", "#f43f5e"))
            imagem_medidor = tk.PhotoImage(
                data=medidor_png_b64(dados.nota, cor_ini, cor_fim)).subsample(2, 2)
            janela._medidor_img = imagem_medidor  # segura a referência
            medidor.create_image(110, 100, image=imagem_medidor)
            medidor.create_text(110, 96, text=str(dados.nota), fill=DESTAQUE,
                                font=(FONTE, 44, "bold"))
            medidor.create_text(110, 132, text="/100", fill=MUTED, font=(FONTE, 12))
            tk.Label(caixa_nota, text=dados.rotulo, bg=CARTAO,
                     fg=AZUL if tema == "claro" else AZUL_CLARO,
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
                botao_degrade(botoes, rotulo,
                              lambda c=chave: webbrowser.open(LINKS[c]),
                              CARTAO).pack(side="left", padx=(0, 8))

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

            # Bloco "Meu computador" resumido
            caixa_pc = cartao(corpo)
            caixa_pc.pack(fill="x", pady=(0, 12))
            cab_pc = tk.Frame(caixa_pc, bg=CARTAO)
            cab_pc.pack(fill="x", pady=(0, 6))
            tk.Label(cab_pc, text="Meu computador", bg=CARTAO, fg=TEXTO,
                     font=(FONTE, 13, "bold")).pack(side="left")
            tk.Button(cab_pc, text="Ver meu PC →", relief="flat", cursor="hand2",
                      bg=CARTAO, fg=AZUL, activebackground=CARTAO,
                      activeforeground=AZUL, font=(FONTE, 11, "bold"),
                      command=lambda: mostrar_meu_pc()).pack(side="right")
            resumo_pc = [
                ("Sistema", info.get("sistema") or "—"),
                ("Processador", info.get("processador") or "não identificado"),
                ("Memória RAM",
                 f"{info['memoria_total_gb']} GB" if info.get("memoria_total_gb") else "—"),
                ("Disco livre",
                 f"{info.get('disco_livre_gb')} GB de {info.get('disco_total_gb')} GB"
                 if info.get("disco_total_gb") else "—"),
            ]
            for rotulo_pc, valor_pc in resumo_pc:
                linha_pc = tk.Frame(caixa_pc, bg=CARTAO)
                linha_pc.pack(fill="x", pady=2)
                tk.Label(linha_pc, text=rotulo_pc, bg=CARTAO, fg=MUTED,
                         font=(FONTE, 10)).pack(side="left")
                tk.Label(linha_pc, text=str(valor_pc), bg=CARTAO, fg=TEXTO,
                         font=(FONTE, 11, "bold"), wraplength=520,
                         justify="right").pack(side="right")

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
        def preencher_cartao_texto(caixa, texto: str) -> None:
            """Desenha linhas de texto num cartão (com selos [x])."""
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
                             font=(FONTE, 14, "bold"), wraplength=760,
                             justify="left").pack(anchor="w", pady=(6, 4))
                else:
                    tk.Label(caixa, text=linha_texto, bg=CARTAO, fg=TEXTO,
                             font=(FONTE, 11), wraplength=760,
                             justify="left").pack(anchor="w", pady=2)
            janela.update_idletasks()

        def mostrar_texto(secao: str, texto: str) -> None:
            marcar_menu(secao)
            limpar_corpo()
            caixa = cartao(corpo)
            caixa.pack(fill="x")
            preencher_cartao_texto(caixa, texto)

        def texto_modo_jogo() -> str:
            linhas = ["Modo Jogo — análise, sem aplicar ajuste", ""]
            linhas += [item.resumo() for item in analisar_modo_jogo()]
            linhas += [
                "",
                "Rota do Jogo: use Diagnósticos para medir ping/jitter/perda antes/depois.",
                "Ajuste futuro só com confirmação, valor original guardado e desfazer.",
            ]
            return "\n".join(linhas)

        def mostrar_otimizar() -> None:
            """Otimizar: análise em thread + limpeza real dos seguros."""
            marcar_menu("Otimizar")
            limpar_corpo()
            meu_id = navegacao["id"]
            rotulo_carregando(corpo, "Analisando limpeza e inicialização...")

            def trabalho():
                alvos = alvos_limpeza_segura()
                medicoes = medir_alvos(alvos)
                itens = inicializacao_com_selos(listar_inicializacao())
                return alvos, medicoes, itens

            def concluir(resultado) -> None:
                if meu_id != navegacao["id"]:
                    return
                limpar_corpo()
                if isinstance(resultado, Exception):
                    cartao_erro(corpo, "Não consegui analisar agora: "
                                       f"{resultado}")
                    return
                alvos, medicoes, itens = resultado
                _otimizar_conteudo(alvos, medicoes, itens)

            em_segundo_plano(trabalho, concluir)

        def _otimizar_conteudo(alvos, medicoes, itens) -> None:
            from tkinter import messagebox

            total = sum(m.bytes_estimados for m in medicoes if m.acessivel)
            # --- Limpeza real e segura -----------------------------------
            caixa = cartao(corpo)
            caixa.pack(fill="x", pady=(0, 12))
            tk.Label(caixa, text="Limpeza de temporários — de verdade",
                     bg=CARTAO, fg=DESTAQUE, font=(FONTE, 14, "bold")).pack(
                         anchor="w", pady=(0, 6))
            tk.Label(caixa,
                     text="Só pastas seguras: temporários do usuário, "
                          "temporários do Windows e miniaturas/cache de "
                          "ícones. Nada de registro do Windows e nada de "
                          "Lixeira nesta etapa.",
                     bg=CARTAO, fg=TEXTO, font=(FONTE, 11), wraplength=760,
                     justify="left").pack(anchor="w", pady=(0, 8))
            for medicao in medicoes:
                linha = tk.Frame(caixa, bg=CARTAO)
                linha.pack(fill="x", pady=2)
                tk.Label(linha, text=medicao.nome, bg=CARTAO, fg=TEXTO,
                         font=(FONTE, 11, "bold")).pack(side="left")
                detalhe = (f"{formatar_bytes(medicao.bytes_estimados)} em "
                           f"{medicao.arquivos} arquivos"
                           if medicao.acessivel
                           else "sem acesso de leitura nesta conta")
                tk.Label(linha, text=detalhe, bg=CARTAO, fg=MUTED,
                         font=(FONTE, 11)).pack(side="right")
            tk.Label(caixa, text=f"Total que dá para liberar: "
                                 f"{formatar_bytes(total)}",
                     bg=CARTAO, fg=DESTAQUE, font=(FONTE, 13, "bold")).pack(
                         anchor="w", pady=(10, 4))
            tk.Label(caixa,
                     text="⚠️ Honestidade da casa: arquivo temporário "
                          "apagado NÃO volta. Por isso a limpeza entra na "
                          "Central Desfazer só como histórico — não dá "
                          "para desfazer. Arquivo em uso é pulado, nunca "
                          "forçado.",
                     bg=CARTAO, fg=MUTED, font=(FONTE, 10), wraplength=760,
                     justify="left").pack(anchor="w", pady=(0, 10))
            status = tk.Label(caixa, text="", bg=CARTAO, fg=AZUL,
                              font=(FONTE, 11, "bold"), wraplength=760,
                              justify="left")
            status.pack(anchor="w", pady=(0, 8))

            botao_limpar = botao_degrade(
                caixa, "🧹 Limpar temporários agora",
                lambda: confirmar_limpeza(), CARTAO)
            if total > 0:
                botao_limpar.pack(anchor="w")
            else:
                tk.Label(caixa, text="Nada para limpar agora — as pastas "
                                     "seguras já estão vazias. 👍",
                         bg=CARTAO, fg=TEXTO, font=(FONTE, 11)).pack(
                             anchor="w")

            def confirmar_limpeza() -> None:
                lista = "\n".join(
                    f"- {m.nome}: {formatar_bytes(m.bytes_estimados)}"
                    for m in medicoes if m.acessivel)
                if not messagebox.askyesno(
                        "Confirmar limpeza",
                        "Vou apagar os arquivos temporários destas "
                        f"pastas:\n\n{lista}\n\n"
                        f"Total: {formatar_bytes(total)}\n\n"
                        "Arquivo temporário apagado NÃO volta. "
                        "Arquivo em uso será pulado. Limpar agora?",
                        parent=janela):
                    return
                botao_limpar.destroy()
                status.configure(text="Limpando... pode mexer na janela "
                                      "enquanto isso.")

                def progresso(nome_alvo: str) -> None:
                    janela.after(0, lambda n=nome_alvo: status.configure(
                        text=f"Limpando: {n}..."))

                def concluir_limpeza(resultado) -> None:
                    if isinstance(resultado, Exception):
                        status.configure(
                            text=f"A limpeza falhou: {resultado}")
                        return
                    central = CentralDesfazer(ARQUIVO_DESFAZER)
                    registro = central.registrar(
                        "Limpeza de temporários",
                        "Histórico informativo: arquivos temporários "
                        "apagados NÃO voltam.",
                        formatar_bytes(resultado.bytes_antes),
                        f"{formatar_bytes(resultado.bytes_liberados)} "
                        "liberados",
                        desfazivel=False)
                    central.marcar_aplicado(registro.id)
                    status.configure(
                        text=f"✅ Pronto! Antes: "
                             f"{formatar_bytes(resultado.bytes_antes)} → "
                             f"depois: "
                             f"{formatar_bytes(resultado.bytes_depois)}. "
                             f"Espaço liberado: "
                             f"{formatar_bytes(resultado.bytes_liberados)} "
                             f"({resultado.arquivos_apagados} arquivos "
                             f"apagados, {resultado.arquivos_pulados} "
                             "pulados por estarem em uso ou sem permissão).")
                    botao_degrade(caixa, "🔄 Analisar de novo",
                                  mostrar_otimizar, CARTAO).pack(anchor="w")

                em_segundo_plano(
                    lambda: executar_limpeza(alvos, progresso=progresso),
                    concluir_limpeza)

            # --- Inicialização com selos ----------------------------------
            caixa_ini = cartao(corpo)
            caixa_ini.pack(fill="x", pady=(0, 12))
            tk.Label(caixa_ini, text=f"Inicialização: {len(itens)} itens",
                     bg=CARTAO, fg=DESTAQUE, font=(FONTE, 13, "bold")).pack(
                         anchor="w", pady=(0, 8))
            if not itens:
                tk.Label(caixa_ini, text="- Nenhum item listado neste sistema.",
                         bg=CARTAO, fg=TEXTO, font=(FONTE, 11)).pack(anchor="w")
            for item in itens:
                linha = tk.Frame(caixa_ini, bg=CARTAO)
                linha.pack(fill="x", pady=3)
                selo(linha, item["selo"])
                tk.Label(linha, text=f"  {item['nome']}", bg=CARTAO, fg=TEXTO,
                         font=(FONTE, 11), wraplength=640,
                         justify="left").pack(side="left", anchor="w")

            # Modo Jogo saiu do menu na estrutura nova; a análise dele
            # continua acessível aqui, dentro de Otimizar.
            caixa_jogo = cartao(corpo)
            caixa_jogo.pack(fill="x")
            preencher_cartao_texto(caixa_jogo, texto_modo_jogo())
            janela.update_idletasks()

        def texto_pos_formatacao() -> str:
            return "\n".join([
                "Pós-formatação — Prepare seu Windows",
                "",
                "Assistente em 7 etapas para deixar o PC pronto depois de formatar.",
                "Nesta versão as etapas estão descritas para você conhecer o plano;",
                "a execução automática entra numa etapa futura, com confirmação.",
                "",
                "Etapa 1 — Proteção",
                "- Criar um ponto de restauração antes de mexer em qualquer coisa.",
                "- Se existir backup de drivers e do Wi-Fi, é aqui que ele volta.",
                "",
                "Etapa 2 — Atualizações",
                "- Rodar o Windows Update até não sobrar atualização pendente.",
                "",
                "Etapa 3 — Ativação",
                "- Conferir se o Windows está ativado com a sua chave/licença.",
                "",
                "Etapa 4 — Apps do Windows",
                "- Revisar os apps que vieram com o Windows e tirar o que não usa.",
                "",
                "Etapa 5 — Programas",
                "- Instalar os programas das categorias na seção Programas.",
                "",
                "Etapa 6 — Configurações",
                "- Ajustes finos do Windows, um por um, com o valor original guardado.",
                "",
                "Etapa 7 — Revisão",
                "- Rever o plano inteiro antes de aplicar: nada muda antes desta etapa.",
                "",
                "Regra da casa: analisar → mostrar → confirmar → aplicar, sempre com desfazer.",
            ])

        # Seleção de programas do catálogo (sobrevive à troca de abas).
        selecao_programas: dict[str, object] = {}

        def mostrar_programas(aba: str = "Web") -> None:
            """Programas por categorias + instalados + revisão/instalar."""
            marcar_menu("Programas")
            limpar_corpo()
            meu_id = navegacao["id"]
            tk.Label(corpo,
                     text="Escolha por categoria, revise a lista e, se "
                          "quiser, instale de verdade — sempre com a sua "
                          "confirmação, um programa por vez.",
                     bg=FUNDO, fg=MUTED, font=(FONTE, 11)).pack(
                         anchor="w", pady=(2, 10))

            abas = tk.Frame(corpo, bg=FUNDO)
            abas.pack(fill="x", pady=(0, 12))
            nomes_abas = categorias_programas() + ["Instalados", "Revisar instalação"]
            for nome_aba in nomes_abas:
                ativa = nome_aba == aba
                rotulo_aba = nome_aba
                if nome_aba == "Revisar instalação":
                    marcados = sum(1 for v in selecao_programas.values() if v.get())
                    rotulo_aba = f"Revisar instalação ({marcados})"
                tk.Button(
                    abas, text=rotulo_aba, relief="flat", cursor="hand2",
                    bg=AZUL if ativa else CARTAO,
                    fg="#ffffff" if ativa else TEXTO,
                    activebackground=AZUL_CLARO, activeforeground="#ffffff",
                    highlightbackground=BORDA, highlightthickness=1,
                    font=(FONTE, 11, "bold" if ativa else "normal"),
                    padx=12, pady=7,
                    command=lambda a=nome_aba: mostrar_programas(a),
                ).pack(side="left", padx=(0, 8))

            if aba == "Instalados":
                # Leitura do registro pode demorar: roda em thread.
                carregando = rotulo_carregando(
                    corpo, "Listando programas instalados...")

                def concluir_instalados(resultado) -> None:
                    if meu_id != navegacao["id"]:
                        return
                    carregando.remover()
                    if isinstance(resultado, Exception):
                        cartao_erro(corpo, "Não consegui listar os "
                                           f"programas: {resultado}")
                        return
                    programas = resultado
                    caixa = cartao(corpo)
                    caixa.pack(fill="x", pady=(12, 0))
                    tk.Label(caixa,
                             text=f"Programas instalados — somente leitura "
                                  f"({len(programas)} encontrados)",
                             bg=CARTAO, fg=DESTAQUE, font=(FONTE, 13, "bold"),
                             wraplength=760, justify="left").pack(
                                 anchor="w", pady=(0, 8))
                    for programa in programas[:120]:
                        tk.Label(caixa, text=f"- {programa.resumo()}",
                                 bg=CARTAO, fg=TEXTO, font=(FONTE, 11),
                                 wraplength=760, justify="left").pack(
                                     anchor="w", pady=2)
                    if len(programas) > 120:
                        tk.Label(caixa,
                                 text=f"... e mais {len(programas) - 120}. "
                                      "Lista completa pela CLI: python -m app programas",
                                 bg=CARTAO, fg=MUTED, font=(FONTE, 11),
                                 wraplength=760, justify="left").pack(
                                     anchor="w", pady=(8, 0))
                    janela.update_idletasks()

                em_segundo_plano(lambda: listar_programas(),
                                 concluir_instalados)
                return

            if aba == "Revisar instalação":
                selecionados = [
                    item for categoria in categorias_programas()
                    for item in programas_da_categoria(categoria)
                    if selecao_programas.get(item.nome) is not None
                    and selecao_programas[item.nome].get()
                ]
                caixa = cartao(corpo)
                caixa.pack(fill="x")
                tk.Label(caixa, text="Revisão da instalação", bg=CARTAO,
                         fg=DESTAQUE, font=(FONTE, 14, "bold")).pack(
                             anchor="w", pady=(0, 8))
                if not selecionados:
                    tk.Label(caixa,
                             text="Nenhum programa marcado ainda. "
                                  "Escolha nas abas de categoria ao lado.",
                             bg=CARTAO, fg=MUTED, font=(FONTE, 11),
                             wraplength=760, justify="left").pack(anchor="w")
                for linha_revisao in plano_revisao(selecionados):
                    if not linha_revisao.strip():
                        tk.Frame(caixa, bg=CARTAO, height=6).pack()
                        continue
                    tk.Label(caixa, text=linha_revisao, bg=CARTAO, fg=TEXTO,
                             font=(FONTE, 11), wraplength=760,
                             justify="left").pack(anchor="w", pady=2)

                instalaveis = [i for i in selecionados if i.winget_id]
                so_site = [i for i in selecionados if not i.winget_id]
                if so_site:
                    tk.Label(
                        caixa,
                        text="Sem instalação por aqui (baixar no site "
                             "oficial): " + ", ".join(i.nome for i in so_site),
                        bg=CARTAO, fg=MUTED, font=(FONTE, 10),
                        wraplength=760, justify="left").pack(
                            anchor="w", pady=(8, 0))
                area_instalacao = tk.Frame(caixa, bg=CARTAO)
                area_instalacao.pack(fill="x", pady=(12, 0))
                if not instalaveis:
                    tk.Button(area_instalacao, text="Instalar selecionados",
                              relief="flat", state="disabled", bg=TRILHA,
                              fg=MUTED, disabledforeground=MUTED,
                              font=(FONTE, 11, "bold"), padx=14,
                              pady=9).pack(anchor="w")
                    tk.Label(area_instalacao,
                             text="Nenhum programa com winget selecionado.",
                             bg=CARTAO, fg=MUTED, font=(FONTE, 10)).pack(
                                 anchor="w", pady=(6, 0))
                elif not no_windows():
                    tk.Button(area_instalacao, text="Instalar selecionados",
                              relief="flat", state="disabled", bg=TRILHA,
                              fg=MUTED, disabledforeground=MUTED,
                              font=(FONTE, 11, "bold"), padx=14,
                              pady=9).pack(anchor="w")
                    tk.Label(area_instalacao,
                             text="Instalação disponível só no Windows "
                                  "(este PC não está no Windows).",
                             bg=CARTAO, fg=MUTED, font=(FONTE, 10)).pack(
                                 anchor="w", pady=(6, 0))
                elif not winget_disponivel():
                    tk.Button(area_instalacao, text="Instalar selecionados",
                              relief="flat", state="disabled", bg=TRILHA,
                              fg=MUTED, disabledforeground=MUTED,
                              font=(FONTE, 11, "bold"), padx=14,
                              pady=9).pack(anchor="w")
                    tk.Label(area_instalacao,
                             text="Não encontrei o winget neste PC. Ele "
                                  "vem com o Windows 11 (App Installer).",
                             bg=CARTAO, fg=MUTED, font=(FONTE, 10)).pack(
                                 anchor="w", pady=(6, 0))
                else:
                    botao_degrade(
                        area_instalacao,
                        f"⬇️ Instalar selecionados ({len(instalaveis)})",
                        lambda: confirmar_instalacao(instalaveis,
                                                      area_instalacao),
                        CARTAO).pack(anchor="w")
                janela.update_idletasks()
                return

            caixa = cartao(corpo)
            caixa.pack(fill="x")
            tk.Label(caixa, text=f"Categoria: {aba}", bg=CARTAO, fg=DESTAQUE,
                     font=(FONTE, 13, "bold")).pack(anchor="w", pady=(0, 8))
            for item in programas_da_categoria(aba):
                variavel = selecao_programas.get(item.nome)
                if variavel is None:
                    variavel = tk.BooleanVar(value=False)
                    selecao_programas[item.nome] = variavel
                linha = tk.Frame(caixa, bg=CARTAO)
                linha.pack(fill="x", pady=4)
                tk.Checkbutton(
                    linha, variable=variavel, bg=CARTAO, fg=TEXTO,
                    activebackground=CARTAO, selectcolor=CARTAO,
                    font=(FONTE, 12, "bold"), text=item.nome,
                    command=lambda: mostrar_programas(aba),
                ).pack(side="left")
                fonte_txt = (f"winget: {item.winget_id}" if item.winget_id
                             else "download no site oficial")
                tk.Label(linha, text=f"  ({fonte_txt})", bg=CARTAO, fg=MUTED,
                         font=(FONTE, 10)).pack(side="left")
                tk.Label(caixa, text=f"      {item.descricao}", bg=CARTAO,
                         fg=MUTED, font=(FONTE, 10), wraplength=720,
                         justify="left").pack(anchor="w")
            janela.update_idletasks()

        def confirmar_instalacao(instalaveis, area) -> None:
            """Confirmação explícita -> instala um por vez, com progresso."""
            from tkinter import messagebox

            lista = "\n".join(
                f"- {item.nome}\n    {item.comando_winget()}"
                for item in instalaveis)
            if not messagebox.askyesno(
                    "Confirmar instalação",
                    "Vou instalar estes programas, um por vez, com o "
                    f"winget:\n\n{lista}\n\n"
                    "O resultado de cada um aparece aqui na tela, e cada "
                    "instalação fica registrada na Central Desfazer "
                    "(Recuperação) para desinstalar quando quiser.\n\n"
                    "Instalar agora?",
                    parent=janela):
                return
            for filho in area.winfo_children():
                filho.destroy()
            tk.Label(area, text="Instalando... não feche o Hub agora.",
                     bg=CARTAO, fg=DESTAQUE, font=(FONTE, 12, "bold")).pack(
                         anchor="w", pady=(0, 6))
            linhas_area = tk.Frame(area, bg=CARTAO)
            linhas_area.pack(fill="x")

            def progresso(resultado) -> None:
                def desenhar() -> None:
                    tk.Label(linhas_area, text=resultado.resumo(),
                             bg=CARTAO, fg=TEXTO, font=(FONTE, 11),
                             wraplength=720, justify="left").pack(
                                 anchor="w", pady=2)
                janela.after(0, desenhar)

            def concluir(resultado) -> None:
                if isinstance(resultado, Exception):
                    tk.Label(linhas_area,
                             text=f"A instalação falhou: {resultado}",
                             bg=CARTAO, fg=TEXTO, font=(FONTE, 11),
                             wraplength=720, justify="left").pack(
                                 anchor="w", pady=(8, 0))
                    return
                central = CentralDesfazer(ARQUIVO_DESFAZER)
                for item in instalaveis:
                    correspondente = next(
                        (r for r in resultado if r.winget_id == item.winget_id),
                        None)
                    if correspondente is not None and correspondente.sucesso:
                        registro = central.registrar(
                            f"Instalação: {item.nome}",
                            f"Instalado com o comando: "
                            f"{item.comando_winget()}",
                            "não instalado", "instalado",
                            comando_desfazer=" ".join(
                                item.comando_desinstalar_args() or []))
                        central.marcar_aplicado(registro.id)
                ok = sum(1 for r in resultado if r.sucesso)
                tk.Label(linhas_area,
                         text=f"Resumo: {ok} de {len(resultado)} "
                              "programa(s) instalado(s). Os instalados "
                              "estão na Recuperação (Central Desfazer) "
                              "para desinstalar quando quiser.",
                         bg=CARTAO, fg=DESTAQUE, font=(FONTE, 11, "bold"),
                         wraplength=720, justify="left").pack(
                             anchor="w", pady=(10, 0))

            em_segundo_plano(
                lambda: instalar_programas(instalaveis, progresso=progresso),
                concluir)

        def mostrar_configuracoes() -> None:
            """Configurações: avisos planejados, atualização, tema e sobre."""
            marcar_menu("Configurações")
            limpar_corpo()

            caixa_avisos = cartao(corpo)
            caixa_avisos.pack(fill="x", pady=(0, 12))
            tk.Label(caixa_avisos, text="Avisos inteligentes", bg=CARTAO,
                     fg=DESTAQUE, font=(FONTE, 13, "bold")).pack(
                         anchor="w", pady=(0, 4))
            tk.Label(caixa_avisos,
                     text="Avisos que o Hub vai mostrar quando algo mudar no PC. "
                          "Estão planejados e entram numa próxima etapa.",
                     bg=CARTAO, fg=MUTED, font=(FONTE, 11), wraplength=760,
                     justify="left").pack(anchor="w", pady=(0, 8))
            for nome_aviso, detalhe_aviso in [
                ("Espaço em disco", "avisa quando o espaço livre ficar apertado"),
                ("Programa novo na inicialização", "avisa quando algo novo passar a abrir com o Windows"),
                ("PC pesado por muito tempo", "avisa se processador/memória ficarem no talo por vários minutos"),
                ("DNS da internet trocado", "avisa se o DNS mudar e oferece voltar ao automático"),
            ]:
                linha = tk.Frame(caixa_avisos, bg=CARTAO)
                linha.pack(fill="x", pady=3)
                selo(linha, "Planejado")
                tk.Label(linha, text=f"  {nome_aviso} — {detalhe_aviso}",
                         bg=CARTAO, fg=TEXTO, font=(FONTE, 11),
                         wraplength=640, justify="left").pack(side="left", anchor="w")

            caixa_update = cartao(corpo)
            caixa_update.pack(fill="x", pady=(0, 12))
            tk.Label(caixa_update, text="Atualização do Hub", bg=CARTAO,
                     fg=DESTAQUE, font=(FONTE, 13, "bold")).pack(
                         anchor="w", pady=(0, 6))
            tk.Label(caixa_update,
                     text=f"Versão atual: v{__version__}. A verificação lê o "
                          "manifesto público e só baixa com a sua confirmação, "
                          "conferindo a assinatura SHA-256.",
                     bg=CARTAO, fg=TEXTO, font=(FONTE, 11), wraplength=760,
                     justify="left").pack(anchor="w", pady=(0, 10))
            botao_degrade(caixa_update, "⟳ Verificar atualização",
                          verificar_update, CARTAO).pack(anchor="w")

            caixa_tema = cartao(corpo)
            caixa_tema.pack(fill="x", pady=(0, 12))
            tk.Label(caixa_tema, text="Aparência", bg=CARTAO, fg=DESTAQUE,
                     font=(FONTE, 13, "bold")).pack(anchor="w", pady=(0, 10))
            botao_degrade(caixa_tema,
                          "🌙 Mudar para tema escuro" if tema == "claro"
                          else "☀️ Mudar para tema claro",
                          lambda: montar("escuro" if tema == "claro" else "claro"),
                          CARTAO, "#4a2b8f", "#7c3aed").pack(anchor="w")

            caixa_sobre = cartao(corpo)
            caixa_sobre.pack(fill="x")
            tk.Label(caixa_sobre, text="Sobre", bg=CARTAO, fg=DESTAQUE,
                     font=(FONTE, 13, "bold")).pack(anchor="w", pady=(0, 8))
            for linha_sobre in texto_sobre().splitlines():
                if linha_sobre.strip():
                    tk.Label(caixa_sobre, text=linha_sobre, bg=CARTAO, fg=TEXTO,
                             font=(FONTE, 11), wraplength=760,
                             justify="left").pack(anchor="w", pady=2)
            janela.update_idletasks()

        def mostrar_diagnosticos() -> None:
            """Diagnósticos: ping e benchmark medem em thread."""
            marcar_menu("Diagnósticos")
            limpar_corpo()
            meu_id = navegacao["id"]
            rotulo_carregando(
                corpo, "Medindo Rota do Jogo e benchmark leve...")
            tk.Label(corpo, text="Sem alterar sua rede nem arquivos.",
                     bg=FUNDO, fg=MUTED, font=(FONTE, 10, "italic")).pack(
                         anchor="w", pady=(8, 0))

            def trabalho() -> str:
                resultados = medir_rota()
                melhor = melhor_alvo(resultados)
                benchmark = executar_benchmark()
                historico = HistoricoBenchmark(ARQUIVO_BENCHMARK)
                historico.adicionar(benchmark)
                linhas = ["Diagnósticos", "", "Rota do Jogo — fase 1"]
                linhas += [resultado.resumo() for resultado in resultados]
                if melhor:
                    linhas.append(
                        f"Melhor resposta medida: {melhor.alvo} "
                        f"({melhor.media_ms} ms)")
                linhas += ["", benchmark.resumo(), historico.comparacao()]
                return "\n".join(linhas)

            def concluir(resultado) -> None:
                if meu_id != navegacao["id"]:
                    return
                if isinstance(resultado, Exception):
                    mostrar_texto("Diagnósticos",
                                  f"Não consegui medir agora: {resultado}")
                    return
                mostrar_texto("Diagnósticos", resultado)

            em_segundo_plano(trabalho, concluir)

        def mostrar_recuperacao() -> None:
            """Recuperação: Central Desfazer com desfazer de verdade."""
            from tkinter import messagebox

            marcar_menu("Recuperação")
            limpar_corpo()
            central = CentralDesfazer(ARQUIVO_DESFAZER)

            caixa = cartao(corpo)
            caixa.pack(fill="x", pady=(0, 12))
            tk.Label(caixa, text="Central Desfazer", bg=CARTAO, fg=DESTAQUE,
                     font=(FONTE, 14, "bold")).pack(anchor="w", pady=(0, 6))
            tk.Label(caixa,
                     text="Ponto de restauração: planejado antes de ajuste "
                          "sério; nesta versão ele ainda não é criado.\n"
                          "Regra: valor original guardado e desfazer item "
                          "a item. Instalações feitas pelo Hub podem ser "
                          "desfeitas aqui (winget uninstall, com "
                          "confirmação). Limpeza de temporários é só "
                          "histórico: arquivo apagado não volta.",
                     bg=CARTAO, fg=TEXTO, font=(FONTE, 11), wraplength=760,
                     justify="left").pack(anchor="w")
            if not central.registros:
                tk.Label(corpo,
                         text="Central Desfazer vazia: nada aplicado "
                              "pelo app ainda.",
                         bg=FUNDO, fg=MUTED, font=(FONTE, 11)).pack(
                             anchor="w")
                return
            for registro in central.registros:
                caixa_r = cartao(corpo)
                caixa_r.pack(fill="x", pady=(0, 10))
                linha = tk.Frame(caixa_r, bg=CARTAO)
                linha.pack(fill="x", pady=(0, 4))
                selo(linha, registro.estado)
                tk.Label(linha, text=f"  {registro.nome}", bg=CARTAO,
                         fg=TEXTO, font=(FONTE, 12, "bold")).pack(side="left")
                tk.Label(caixa_r,
                         text=f"{registro.valor_original} -> "
                              f"{registro.valor_novo}",
                         bg=CARTAO, fg=MUTED, font=(FONTE, 10),
                         wraplength=720, justify="left").pack(anchor="w")
                if registro.descricao:
                    tk.Label(caixa_r, text=registro.descricao, bg=CARTAO,
                             fg=MUTED, font=(FONTE, 10), wraplength=720,
                             justify="left").pack(anchor="w", pady=(2, 0))
                if (registro.comando_desfazer
                        and registro.estado == "aplicado"):
                    status_r = tk.Label(caixa_r, text="", bg=CARTAO, fg=AZUL,
                                        font=(FONTE, 10, "bold"))
                    status_r.pack(anchor="w", pady=(6, 4))
                    botao_degrade(
                        caixa_r, "↩️ Desfazer (desinstalar)",
                        lambda r=registro, s=status_r: desfazer_registro(r, s),
                        CARTAO).pack(anchor="w")
                elif not registro.desfazivel:
                    tk.Label(caixa_r,
                             text="Histórico informativo: não dá para "
                                  "desfazer (arquivos apagados não voltam).",
                             bg=CARTAO, fg=MUTED, font=(FONTE, 10, "italic"),
                             wraplength=720, justify="left").pack(
                                 anchor="w", pady=(6, 0))
            janela.update_idletasks()

            def desfazer_registro(registro, status_r) -> None:
                winget_id = extrair_id_winget(registro.comando_desfazer)
                if not winget_id:
                    messagebox.showwarning(
                        "Desfazer",
                        "Não encontrei o ID do programa neste registro.",
                        parent=janela)
                    return
                if not messagebox.askyesno(
                        "Confirmar desfazer",
                        f"Vou desinstalar {registro.nome} com o comando:\n\n"
                        f"{registro.comando_desfazer}\n\nDesinstalar agora?",
                        parent=janela):
                    return
                status_r.configure(text="Desinstalando...")

                def concluir(resultado) -> None:
                    if isinstance(resultado, Exception):
                        status_r.configure(
                            text=f"Não consegui desinstalar: {resultado}")
                        return
                    if resultado.sucesso:
                        CentralDesfazer(ARQUIVO_DESFAZER).marcar_desfeito(
                            registro.id)
                        mostrar_recuperacao()
                    else:
                        detalhe = (f" (código {resultado.codigo})"
                                   if resultado.codigo is not None else "")
                        status_r.configure(
                            text=f"Não desinstalou{detalhe}. "
                                 f"{resultado.detalhe}")

                em_segundo_plano(
                    lambda: desinstalar_por_id(
                        winget_id, nome=registro.nome),
                    concluir)

        def mostrar_meu_pc(aba: str = "Visão geral") -> None:
            """Meu PC: a leitura pesada roda em thread (Etapa 2)."""
            marcar_menu("Meu PC")
            limpar_corpo()
            meu_id = navegacao["id"]
            rotulo_carregando(corpo, "Lendo os componentes do PC...")

            def trabalho():
                info = info_detalhada()
                resumo = resumo_meu_pc(info)
                agora = (desempenho_agora()
                         if aba == "Desempenho agora" else None)
                return info, resumo, agora

            def concluir(resultado) -> None:
                if meu_id != navegacao["id"]:
                    return
                limpar_corpo()
                if isinstance(resultado, Exception):
                    cartao_erro(corpo, "Não consegui ler o PC agora: "
                                       f"{resultado}")
                    return
                info, resumo, agora = resultado
                _meu_pc_conteudo(aba, info, resumo, agora)

            em_segundo_plano(trabalho, concluir)

        def _meu_pc_conteudo(aba, info, resumo, agora) -> None:
            """Cartões ricos do Meu PC, somente leitura."""
            cab = tk.Frame(corpo, bg=FUNDO)
            cab.pack(fill="x", pady=(2, 10))
            tk.Label(cab, text="Componentes e sistema desta máquina, sem dados pessoais.",
                     bg=FUNDO, fg=MUTED, font=(FONTE, 11)).pack(side="left")
            estado = tk.Label(cab, text="", bg=FUNDO, fg=AZUL,
                              font=(FONTE, 10, "bold"))
            estado.pack(side="right", padx=(10, 0))

            def copiar() -> None:
                janela.clipboard_clear()
                janela.clipboard_append(resumo)
                estado.configure(text="Resumo copiado ✓")

            def salvar() -> None:
                from tkinter import filedialog
                caminho = filedialog.asksaveasfilename(
                    title="Salvar relatório do Meu PC",
                    defaultextension=".txt",
                    initialfile="meu-pc-mira-certa.txt",
                    filetypes=[("Texto", "*.txt")])
                if caminho:
                    Path(caminho).write_text(resumo + "\n", encoding="utf-8")
                    estado.configure(text="Relatório salvo ✓")

            botao_degrade(cab, "Salvar relatório", salvar, FUNDO).pack(
                side="right", padx=(8, 0))
            botao_degrade(cab, "Copiar resumo", copiar, FUNDO).pack(side="right")

            abas = tk.Frame(corpo, bg=FUNDO)
            abas.pack(fill="x", pady=(0, 12))
            for nome_aba in ("Visão geral", "Desempenho agora", "Disco"):
                ativa = nome_aba == aba
                tk.Button(
                    abas, text=nome_aba, relief="flat", cursor="hand2",
                    bg=AZUL if ativa else CARTAO,
                    fg="#ffffff" if ativa else TEXTO,
                    activebackground=AZUL_CLARO, activeforeground="#ffffff",
                    highlightbackground=BORDA, highlightthickness=1,
                    font=(FONTE, 11, "bold" if ativa else "normal"),
                    padx=14, pady=7,
                    command=lambda a=nome_aba: mostrar_meu_pc(a),
                ).pack(side="left", padx=(0, 8))

            def linha(pai, rotulo, valor):
                f = tk.Frame(pai, bg=CARTAO)
                f.pack(fill="x", pady=2)
                tk.Label(f, text=rotulo, bg=CARTAO, fg=MUTED,
                         font=(FONTE, 10)).pack(side="left")
                tk.Label(f, text=str(valor), bg=CARTAO, fg=TEXTO,
                         font=(FONTE, 11, "bold"), wraplength=300,
                         justify="right").pack(side="right")

            def cartao_hw(pai, titulo_cartao, linhas, fracao=None, estado_barra="ok"):
                caixa = cartao(pai)
                tk.Label(caixa, text=titulo_cartao, bg=CARTAO, fg=DESTAQUE,
                         font=(FONTE, 13, "bold")).pack(anchor="w", pady=(0, 8))
                for rotulo, valor in linhas:
                    linha(caixa, rotulo, valor)
                if fracao is not None:
                    mini_barra(caixa, fracao, estado_barra)
                return caixa

            if aba == "Desempenho agora":
                grade = tk.Frame(corpo, bg=FUNDO)
                grade.pack(fill="x")
                cpu = agora.get("cpu_percentual")
                cartao_hw(grade, "Processador agora", [
                    ("Uso medido", f"{cpu}%" if cpu is not None else "não lido nesta leitura"),
                    ("Núcleos lógicos", info.get("nucleos_logicos") or "—"),
                ], fracao=(cpu or 0) / 100).grid(row=0, column=0, sticky="nsew", padx=(0, 12))
                cartao_hw(grade, "Memória agora", [
                    ("Total", f"{info.get('memoria_total_gb', '—')} GB"),
                    ("Tipo", info.get("ram_tipo") or "não lido nesta leitura"),
                ]).grid(row=0, column=1, sticky="nsew")
                grade.columnconfigure(0, weight=1, uniform="desempenho")
                grade.columnconfigure(1, weight=1, uniform="desempenho")
                tk.Label(corpo, text="Medição curta e somente leitura; abra de novo para atualizar.",
                         bg=FUNDO, fg=MUTED, font=(FONTE, 10, "italic")).pack(anchor="w", pady=(12, 0))
                janela.update_idletasks()
                return

            if aba == "Disco":
                livre_pct = info.get("disco_livre_percentual") or 0
                cartao_hw(corpo, "Armazenamento", [
                    ("Unidade principal", info.get("unidade_principal") or "—"),
                    ("Capacidade", f"{info.get('disco_total_gb')} GB"),
                    ("Espaço livre", f"{info.get('disco_livre_gb')} GB ({livre_pct}%)"),
                ], fracao=1 - livre_pct / 100,
                   estado_barra="ok" if livre_pct >= 20 else "atencao").pack(fill="x")
                janela.update_idletasks()
                return

            sistema = cartao(corpo)
            sistema.pack(fill="x", pady=(0, 12))
            tk.Label(sistema, text=info.get("sistema") or "Sistema", bg=CARTAO,
                     fg=TEXTO, font=(FONTE, 18, "bold")).pack(anchor="w")
            tk.Label(sistema, text=info.get("sistema_detalhe") or info.get("arquitetura") or "",
                     bg=CARTAO, fg=MUTED, font=(FONTE, 11)).pack(anchor="w", pady=(2, 0))

            grade = tk.Frame(corpo, bg=FUNDO)
            grade.pack(fill="x", pady=(0, 12))
            ram_detalhe = " · ".join(str(p) for p in (
                info.get("ram_tipo"),
                f"{info['ram_pentes']} pentes" if info.get("ram_pentes") else None) if p)
            livre_pct = info.get("disco_livre_percentual") or 0
            cartoes = [
                ("Processador", [("Modelo", info.get("processador") or "não identificado"),
                                 ("Núcleos lógicos", info.get("nucleos_logicos") or "—")], None, "ok"),
                ("Memória RAM", [("Capacidade", f"{info.get('memoria_total_gb', '—')} GB"),
                                 ("Tipo", ram_detalhe or "não lido nesta leitura")], None, "ok"),
                ("Placa de vídeo", [("Modelo", info.get("gpu") or "não detectada nesta leitura"),
                                    ("Memória", f"{info['gpu_memoria_gb']} GB" if info.get("gpu_memoria_gb") else "—")], None, "ok"),
                ("Armazenamento", [("Unidade principal", info.get("unidade_principal") or "—"),
                                   ("Espaço livre", f"{info.get('disco_livre_gb')} GB de {info.get('disco_total_gb')} GB")],
                 1 - livre_pct / 100, "ok" if livre_pct >= 20 else "atencao"),
            ]
            for indice, (titulo_c, linhas, fracao, est) in enumerate(cartoes):
                caixa = cartao_hw(grade, titulo_c, linhas, fracao, est)
                caixa.grid(row=indice // 2, column=indice % 2, sticky="nsew",
                           padx=(0, 12) if indice % 2 == 0 else 0,
                           pady=(0, 12) if indice < 2 else 0)
            grade.columnconfigure(0, weight=1, uniform="meupc")
            grade.columnconfigure(1, weight=1, uniform="meupc")

            extras = [
                ("Placa-mãe e BIOS", info.get("placa_mae") or "não detectada nesta leitura"),
                ("Detalhes do sistema", info.get("sistema_detalhe") or info.get("versao") or "—"),
                ("Relatório de diagnóstico", "sem nome, nome do PC, números de série ou senhas"),
            ]
            for titulo_c, valor in extras:
                caixa = cartao(corpo)
                caixa.pack(fill="x", pady=(0, 10))
                linha(caixa, titulo_c, valor)
            janela.update_idletasks()

        acoes = {
            "Pós-formatação": texto_pos_formatacao,
        }

        # Ícones limpos, sem quadradinho atrás: glifo próprio em PNG
        # transparente, roxo claro no repouso e azul claro no ativo.
        janela._icones_menu = []
        for secao in SECOES:
            if secao == "Início":
                comando = mostrar_inicio
            elif secao == "Meu PC":
                comando = mostrar_meu_pc
            elif secao == "Programas":
                comando = mostrar_programas
            elif secao == "Otimizar":
                comando = mostrar_otimizar
            elif secao == "Diagnósticos":
                comando = mostrar_diagnosticos
            elif secao == "Recuperação":
                comando = mostrar_recuperacao
            elif secao == "Configurações":
                comando = mostrar_configuracoes
            else:
                comando = lambda s=secao: mostrar_texto(s, acoes[s]())
            linha = tk.Frame(menu, bg=MENU, cursor="hand2")
            linha.pack(fill="x", padx=8, pady=0)
            indicador = tk.Frame(linha, bg=MENU, width=3)
            indicador.pack(side="left", fill="y")
            img = tk.PhotoImage(data=icone_png_b64(secao, ICONE_MENU)).subsample(2, 2)
            img_ativo = tk.PhotoImage(data=icone_png_b64(secao, ICONE_ATIVO)).subsample(2, 2)
            janela._icones_menu += [img, img_ativo]
            icone = tk.Label(linha, image=img, bg=MENU)
            icone.pack(side="left", padx=(12, 10), pady=4)
            texto = tk.Label(linha, text=secao, bg=MENU, fg=TEXTO_MENU,
                             font=(FONTE, 12), anchor="w")
            texto.pack(side="left", fill="x", expand=True, pady=4)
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

        def verificar_update() -> None:
            """Botão de atualização: lê o manifesto, mostra a novidade
            e só baixa/abre após confirmação, com SHA-256 conferido."""
            from tkinter import messagebox

            def trabalho() -> None:
                try:
                    resultado = verificar_atualizacao()
                except ErroAtualizacao as exc:
                    janela.after(0, lambda: messagebox.showwarning(
                        "Atualização", str(exc), parent=janela))
                    return
                if resultado.estado != "disponivel" or resultado.manifesto is None:
                    janela.after(0, lambda: messagebox.showinfo(
                        "Atualização", resultado.mensagem, parent=janela))
                    return
                manifesto = resultado.manifesto
                texto = resultado.mensagem
                if manifesto.notas:
                    texto += f"\n\n{manifesto.notas}"
                texto += "\n\nBaixar agora? O arquivo só abre depois de conferir a assinatura SHA-256."

                def confirmar_download() -> None:
                    if not messagebox.askyesno("Atualização disponível", texto,
                                               parent=janela):
                        return

                    def baixar() -> None:
                        try:
                            caminho = baixar_atualizacao(manifesto)
                        except ErroAtualizacao as exc:
                            janela.after(0, lambda: messagebox.showerror(
                                "Atualização", str(exc), parent=janela))
                            return

                        def confirmar_abrir() -> None:
                            if messagebox.askyesno(
                                    "Download conferido",
                                    "Arquivo baixado e SHA-256 conferido.\n"
                                    "Abrir o atualizador agora?",
                                    parent=janela):
                                try:
                                    abrir_instalador(caminho)
                                except ErroAtualizacao as exc:
                                    messagebox.showinfo(
                                        "Atualização", str(exc), parent=janela)

                        janela.after(0, confirmar_abrir)

                    threading.Thread(target=baixar, daemon=True).start()

                janela.after(0, confirmar_download)

            threading.Thread(target=trabalho, daemon=True).start()

        rodape = tk.Frame(menu, bg=MENU)
        rodape.pack(side="bottom", fill="x", padx=6, pady=10)
        # Card Mira Certa Tech no rodapé do menu (nossa versão do card
        # promocional da referência): página, Instagram e grupo.
        # Etapa 3: cartão CLARO sobre o menu roxo profundo. Correção
        # do texto cortado da v1.1 ("ifertas de tecnologia, sem
        # err..."): o slogan agora tem wraplength e quebra em duas
        # linhas em vez de vazar do cartão; os botões de link
        # ganharam fonte/pad menores e o cartão usa quase toda a
        # largura do menu (que também cresceu 12px) — conferido no
        # smoke test: "Instagram @miracertatech" cabe inteiro.
        card_mira = tk.Frame(rodape, bg=CARD_MENU, padx=8, pady=10,
                             highlightbackground=BORDA, highlightthickness=1)
        card_mira.pack(fill="x", pady=(0, 8))
        tk.Label(card_mira, text="Mira Certa Tech", bg=CARD_MENU, fg=DESTAQUE,
                 font=(FONTE, 12, "bold")).pack(anchor="w")
        tk.Label(card_mira, text="Ofertas de tecnologia, sem erro.",
                 bg=CARD_MENU, fg=MUTED, font=(FONTE, 9), wraplength=180,
                 justify="left").pack(anchor="w", pady=(0, 6))
        for rotulo, chave in [("Página de ofertas", "pagina"),
                              ("Instagram @miracertatech", "instagram"),
                              ("Grupo de ofertas", "grupo_ofertas")]:
            tk.Button(card_mira, text=rotulo, anchor="w", bg=ROXO_BOTAO,
                      fg=TEXTO_MENU, activebackground=MENU_HOVER,
                      activeforeground=TEXTO_MENU, relief="flat",
                      font=(FONTE, 9, "bold"), padx=6, pady=5,
                      command=lambda c=chave: webbrowser.open(LINKS[c]),
                      ).pack(fill="x", pady=2)
        tk.Label(rodape, text=f"Mira Certa Tech · v{__version__}", bg=MENU,
                 fg=MENU_MUTED, font=(FONTE, 10, "bold")).pack(
                     anchor="w", pady=(0, 4))
        tk.Button(rodape, text="⟳ Verificar atualização", anchor="w", bg=AZUL,
                  fg="#ffffff", activebackground="#1d4ed8",
                  activeforeground="#ffffff", relief="flat",
                  font=(FONTE, 10, "bold"), padx=10, pady=6,
                  command=verificar_update).pack(fill="x")

        mostrar_inicio()

    montar(tema_inicial if tema_inicial in TEMAS else "claro")
    janela.mainloop()
    return 0
