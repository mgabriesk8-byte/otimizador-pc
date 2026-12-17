# Plano do produto único — Mira Certa Hub

Data: 17/12/2026. Objetivo do Marcos: juntar em um só programa as funções de manutenção geral do HUB Pro e o foco gamer/latência do BalãoBoost, com nome e divulgação da **Mira Certa Tech** (página de ofertas, Instagram @miracertatech e grupo de ofertas). Código, textos, ícones e assets 100% próprios — referências servem só como inspiração de funções genéricas e fluxo.

## O que foi identificado nas referências

### HUB Pro (Mestres da Informática)
Janela aberta no PC, mas sem controles legíveis nem captura permitida pelo Windows; mapa completo já documentado em `docs/analise-hub-pro.md` a partir da página oficial. Resumo: central de manutenção com nota de saúde 0–100, pós-formatação, programas, otimizar, Meu PC, diagnósticos, recuperação e Central Desfazer.

### BalãoBoost v6.0 (o "balão")
Nome real confirmado pelo título da janela aberta pelo Marcos: **BalãoBoost v6.0**. A janela também não expôs controles (0 elementos) e a captura foi recusada, então nenhum clique às cegas foi feito e nada foi aplicado. Identificação por metadados, sem executar arquivo novo:
- Executável baixado pelo Marcos em Downloads, cerca de 27,6 MB.
- Pasta de dados antiga do app indica, pelos nomes dos arquivos de estado/backup: perfil de energia próprio, backup de energia de rede e de USB, ajustes de latência, "extras aplicados", registro de última otimização, cache de hardware, papel de parede próprio e licença.
- Leitura de produto: é um otimizador gamer enxuto, focado em latência/energia (rede, USB, plano de energia) com backup para desfazer — diferente do HUB Pro, que é manutenção geral ampla.
- Pesquisa web não encontrou página oficial pública clara do BalãoBoost; origem/reputação não confirmadas. Não copiar código/assets e não tratar como referência de segurança.

## Produto único: Mira Certa Hub

Nome de trabalho: **Mira Certa Hub** (alternativa: Teczinho Otimizador). Assinatura: "by Mira Certa Tech — Indicação sem erro". Identidade roxo escuro + amarelo, Teczinho como mascote, linguagem de sócio em português.

### Mapa de telas/módulos
1. **Início** — nota de saúde 0–100, "o que merece atenção", cartão do Teczinho com indicação do dia, atalhos para página/Instagram/grupo.
2. **Modo Jogo / Latência** (herança BalãoBoost) — perfil de energia gamer, energia de rede e USB sem suspensão, Modo Jogo, HAGS quando aplicável, mouse sem aceleração, overlays, ping antes/depois. Tudo com backup do valor original.
3. **Otimizar** (herança HUB Pro) — limpeza segura, liberar espaço com prévia, inicialização com selos e atraso, ajustes com selo de risco, energia.
4. **Meu PC** — hardware, desempenho ao vivo, copiar resumo sem dados pessoais, discos, drivers com backup, bateria.
5. **Programas** — kits via winget (Gamer/Mira Certa, Essencial, Escritório), atualizar/desinstalar em lote, bloatware com selos.
6. **Diagnósticos** — benchmark antes/depois, internet/ping/DNS com histórico, periféricos, mídia falsificada.
7. **Recuperação** — consertos rápidos, DISM/SFC guiado, pontos de restauração, **Central Desfazer** item a item, backup pré-formatação.
8. **Pós-formatação** — assistente em etapas com plano revisável e retomada após reiniciar.
9. **Sobre / Mira Certa** — links oficiais, transparência de afiliado, sugestões.

### MVP (primeira versão)
- Diagnóstico somente leitura + nota de saúde e itens de atenção.
- Modo Jogo/Latência com backup e desfazer (energia, rede/USB, Modo Jogo, mouse).
- Limpeza segura e inicialização com selos.
- Meu PC + copiar resumo.
- Central Desfazer + ponto de restauração antes de mudança séria.
- Benchmark/ping antes e depois.
- Cartão Teczinho e atalhos Mira Certa discretos, com opção de ocultar.

### Fase 2
- Pós-formatação e kits de programas, bloatware, diagnósticos completos, recuperação guiada, overlay leve, manutenção automática opcional, papel de parede/tema Mira Certa opcional.

## Regras de segurança e reversibilidade
- Analisar → mostrar → confirmar → aplicar; destrutivo nunca pré-marcado.
- Valor original guardado de cada ajuste; Central Desfazer item a item; arquivos só para a Lixeira.
- Nunca desligar Defender, Firewall, UAC, SmartScreen ou Windows Update.
- Sem promessa milagrosa de FPS/latência; ganho medido antes/depois.
- Divulgação Mira Certa nunca bloqueia função, sem pop-up repetitivo.

## Próximos passos de construção
1. Rodar o diagnóstico somente leitura no PC do Marcos e registrar a linha de base.
2. Definir stack da interface (app Windows leve) e estrutura do repositório.
3. Implementar MVP por módulos, começando por diagnóstico + Central Desfazer.
4. Testar cada ajuste com desfazer no PC alvo antes de liberar.
