"""Divulgação discreta da Mira Certa Tech dentro do app.

Regra: nunca bloquear função, sem pop-up repetitivo, com transparência
de afiliado. Links oficiais já conhecidos do projeto.
"""

NOME_APP = "Mira Certa Hub"
ASSINATURA = "by Mira Certa Tech — Indicação sem erro"
MASCOTE = "Teczinho"

LINKS = {
    "pagina": "https://muse.ai/s/tech-e-games-do-magnata-xdi6xjh5e2uxbv/9f8VUOiHz4uv0f6ziWMAiZiitRXgDxdnyZIXTQ97tt0",
    "instagram": "https://instagram.com/miracertatech",
    "grupo_ofertas": "https://chat.whatsapp.com/Ctgl13MEAbVEtmqQ9DgPlK?s=cl&p=a&iam=2",
}

TRANSPARENCIA = (
    "A Mira Certa Tech indica ofertas de lojas parceiras e pode receber "
    "comissão pelas compras feitas pelos links, sem custo extra para você. "
    "Preço sempre conferido na loja antes de comprar."
)


def texto_sobre() -> str:
    return (
        f"{NOME_APP} {ASSINATURA}\n"
        f"O {MASCOTE} cuida do seu PC: diagnóstico somente leitura primeiro, "
        "ajuste só com confirmação e desfazer item a item.\n\n"
        f"Página de ofertas: {LINKS['pagina']}\n"
        f"Instagram: {LINKS['instagram']}\n"
        f"Grupo de ofertas: {LINKS['grupo_ofertas']}\n\n"
        f"{TRANSPARENCIA}"
    )
