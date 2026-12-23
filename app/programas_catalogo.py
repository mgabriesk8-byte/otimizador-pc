"""Catálogo curado de programas para instalar (Etapa 1, v1.0).

Decisão do Marcos (23/12/2026): a seção Programas é organizada por
categorias temáticas, não numa grade única. Cada item tem nome,
descrição curta em português e, quando existe ID oficial conhecido
no winget, esse ID. Item sem ID confiável fica marcado como
"site oficial" — ID de winget nunca é inventado.

Desde a Etapa 2 (v1.1), itens com ID do winget podem ser instalados
de verdade a partir da tela de revisão — sempre com confirmação
explícita, um por vez, com o resultado de cada um na tela e registro
na Central Desfazer (ver `app/instalacao.py`). Itens "site oficial"
continuam só informativos. Regra do projeto: analisar → mostrar →
confirmar → aplicar.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ProgramaCatalogo:
    nome: str
    descricao: str
    winget_id: str | None = None  # None = baixar no site oficial

    @property
    def fonte(self) -> str:
        return "winget" if self.winget_id else "site oficial"

    def comando_instalar_args(self) -> list[str] | None:
        """Argumentos exatos da instalação via winget (Etapa 2)."""
        if not self.winget_id:
            return None
        return [
            "winget", "install", "--id", self.winget_id, "-e",
            "--accept-source-agreements", "--accept-package-agreements",
        ]

    def comando_desinstalar_args(self) -> list[str] | None:
        """Argumentos para desfazer a instalação (Central Desfazer)."""
        if not self.winget_id:
            return None
        return [
            "winget", "uninstall", "--id", self.winget_id, "-e",
            "--accept-source-agreements",
        ]

    def comando_winget(self) -> str | None:
        """Comando de instalação como texto, para mostrar na tela."""
        argumentos = self.comando_instalar_args()
        return " ".join(argumentos) if argumentos else None


# Ordem das categorias = ordem das abas na tela de Programas.
CATALOGO: dict[str, list[ProgramaCatalogo]] = {
    "Web": [
        ProgramaCatalogo(
            "Mozilla Firefox",
            "Navegador rápido e focado em privacidade.",
            "Mozilla.Firefox",
        ),
        ProgramaCatalogo(
            "Google Chrome",
            "Navegador do Google, o mais usado no dia a dia.",
            "Google.Chrome",
        ),
        ProgramaCatalogo(
            "Brave",
            "Navegador com bloqueio de anúncios embutido.",
            "Brave.Brave",
        ),
        ProgramaCatalogo(
            "Opera GX",
            "Navegador pensado para quem joga, com limitadores de uso.",
            "Opera.OperaGX",
        ),
    ],
    "Compactadores": [
        ProgramaCatalogo(
            "7-Zip",
            "Compactador gratuito e leve: abre ZIP, RAR, 7Z e mais.",
            "7zip.7zip",
        ),
        ProgramaCatalogo(
            "WinRAR",
            "Compactador clássico de ZIP e RAR. Baixar no site oficial "
            "da RARLAB (sem ID de winget confiável no catálogo).",
            None,
        ),
    ],
    "Games": [
        ProgramaCatalogo(
            "Steam",
            "A maior loja e biblioteca de jogos de PC.",
            "Valve.Steam",
        ),
        ProgramaCatalogo(
            "Epic Games Launcher",
            "Loja da Epic, com jogos grátis toda semana.",
            "EpicGames.EpicGamesLauncher",
        ),
        ProgramaCatalogo(
            "EA app",
            "Loja e biblioteca dos jogos da Electronic Arts.",
            "ElectronicArts.EADesktop",
        ),
        ProgramaCatalogo(
            "Ubisoft Connect",
            "Loja e biblioteca dos jogos da Ubisoft.",
            "Ubisoft.Connect",
        ),
        ProgramaCatalogo(
            "GOG Galaxy",
            "Biblioteca da GOG que junta seus jogos num lugar só.",
            "GOG.Galaxy",
        ),
        ProgramaCatalogo(
            "Battle.net",
            "Loja e biblioteca da Blizzard (Diablo, WoW, CoD). "
            "Baixar no site oficial da Blizzard.",
            None,
        ),
    ],
    "Básicos": [
        ProgramaCatalogo(
            "VLC media player",
            "Toca praticamente qualquer vídeo ou música.",
            "VideoLAN.VLC",
        ),
        ProgramaCatalogo(
            "Adobe Acrobat Reader",
            "Leitor de PDF da Adobe.",
            "Adobe.Acrobat.Reader.64-bit",
        ),
        ProgramaCatalogo(
            "LibreOffice",
            "Textos, planilhas e apresentações, gratuito.",
            "TheDocumentFoundation.LibreOffice",
        ),
        ProgramaCatalogo(
            "qBittorrent",
            "Cliente de torrent leve e sem propaganda.",
            "qBittorrent.qBittorrent",
        ),
        ProgramaCatalogo(
            "Discord",
            "Voz e chat das comunidades e dos jogos.",
            "Discord.Discord",
        ),
        ProgramaCatalogo(
            "Spotify",
            "Música e podcasts no PC.",
            "Spotify.Spotify",
        ),
        ProgramaCatalogo(
            "WhatsApp Desktop",
            "WhatsApp no computador. Baixar no site oficial do WhatsApp.",
            None,
        ),
        ProgramaCatalogo(
            "Telegram Desktop",
            "Telegram no computador.",
            "Telegram.TelegramDesktop",
        ),
    ],
    "Desenvolvedor": [
        ProgramaCatalogo(
            "Visual Studio Code",
            "Editor de código leve e cheio de extensões.",
            "Microsoft.VisualStudioCode",
        ),
        ProgramaCatalogo(
            "Git",
            "Controle de versão dos seus projetos.",
            "Git.Git",
        ),
        ProgramaCatalogo(
            "Python",
            "Linguagem de programação (versão 3.13).",
            "Python.Python.3.13",
        ),
        ProgramaCatalogo(
            "Node.js LTS",
            "JavaScript fora do navegador, versão de suporte longo.",
            "OpenJS.NodeJS.LTS",
        ),
        ProgramaCatalogo(
            "Windows Terminal",
            "Terminal moderno do Windows.",
            "Microsoft.WindowsTerminal",
        ),
    ],
}


def categorias() -> list[str]:
    """Nomes das categorias, na ordem de exibição."""
    return list(CATALOGO)


def programas_da_categoria(categoria: str) -> list[ProgramaCatalogo]:
    return list(CATALOGO.get(categoria, []))


def todos_programas() -> list[ProgramaCatalogo]:
    return [item for itens in CATALOGO.values() for item in itens]


def plano_revisao(selecionados: list[ProgramaCatalogo]) -> list[str]:
    """Linhas da tela de revisão: o que será feito, antes de confirmar."""
    linhas = [
        f"{len(selecionados)} programa(s) selecionado(s) para revisão.",
        "A instalação só acontece quando você confirmar na tela, um "
        "programa por vez, e cada instalação fica registrada na Central "
        "Desfazer (Recuperação) para desinstalar quando quiser.",
        "",
    ]
    for item in selecionados:
        comando = item.comando_winget()
        if comando:
            linhas.append(f"- {item.nome} (winget)")
            linhas.append(f"    {comando}")
        else:
            linhas.append(f"- {item.nome} (site oficial)")
            linhas.append("    Sem comando: baixar manualmente no site oficial.")
    return linhas
