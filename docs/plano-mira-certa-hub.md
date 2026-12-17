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
9. **Rota do Jogo** — diagnóstico de ping/jitter/perda e rota até os servidores do jogo, com histórico e recomendação de região; evolução em fases até eventual rede própria de nós (detalhes abaixo).
10. **Sobre / Mira Certa** — links oficiais, transparência de afiliado, sugestões.

### MVP (primeira versão)
- Diagnóstico somente leitura + nota de saúde e itens de atenção.
- Modo Jogo/Latência com backup e desfazer (energia, rede/USB, Modo Jogo, mouse).
- Limpeza segura e inicialização com selos.
- Meu PC + copiar resumo.
- Central Desfazer + ponto de restauração antes de mudança séria.
- Benchmark/ping antes e depois.
- Rota do Jogo Fase 1: ping/jitter/perda, traceroute simplificado, diagnóstico de rede local e recomendação de região.
- Cartão Teczinho e atalhos Mira Certa discretos, com opção de ocultar.

### Fase 2
- Pós-formatação e kits de programas, bloatware, diagnósticos completos, recuperação guiada, overlay leve, manutenção automática opcional, papel de parede/tema Mira Certa opcional.
- Rota do Jogo Fase 2 (integração/parceria ou indicação transparente de serviço de rota existente), conforme seção própria abaixo.

## Módulo Rota do Jogo (inspirado em serviços de roteamento tipo GearUP)

Serviço de roteamento não é tweak local: ele desvia o tráfego do jogo por uma rede própria de nós para fugir de rota ruim do provedor. O ganho depende da rota atual de cada usuário — não aumenta velocidade da internet nem FPS, e pode até piorar se a rota local já for boa. Por isso o módulo entra em fases honestas, sem promessa de redução de ping garantida e sem copiar marca, código, textos ou assets de nenhum serviço existente.

### Fase 1 — local e honesta (entra no MVP/expansão próxima)
- Teste de ping, jitter e perda de pacotes para servidores/regiões dos jogos suportados, com histórico.
- Traceroute simplificado e legível, mostrando onde a rota engasga.
- Diagnóstico da rede local: Wi-Fi vs. cabo, sinal, DNS, e sugestões práticas.
- Recomendação de região/servidor com melhor resposta medida.
- Comparação antes/depois de qualquer ajuste, para provar ganho real em vez de prometer.

### Fase 2 — integração/parceria ou indicação transparente
- Indicar serviço de rota existente (com transparência de afiliado/parceria quando houver) para quem o diagnóstico mostrar rota ruim de provedor.
- Se houver parceria viável, integração oficial; nada de contornar termos de serviço alheio.

### Fase 3 — rede própria (só com audiência e receita)
- Nós próprios no Brasil, túnel apenas do tráfego do jogo, medição contínua e troca automática de rota.
- Só faz sentido com base de usuários e receita que paguem servidores, banda e suporte por jogo.

### Riscos registrados
- Custo recorrente de servidores e banda, que cresce com o uso.
- Suporte por jogo: cada título tem servidores, portas e comportamento próprios.
- Regras anti-cheat e termos dos jogos: túnel/roteamento precisa ser avaliado jogo a jogo para não gerar punição ao usuário.
- Privacidade do tráfego que passa pelos nós: política clara, mínimo de logs e transparência total.
- Latência pior quando a rota local já é boa: o módulo deve medir e recomendar não usar quando não compensar.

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
