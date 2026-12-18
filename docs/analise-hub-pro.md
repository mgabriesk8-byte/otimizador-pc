# Análise de referência — HUB Pro (para inspirar o otimizador do Magnata)

Data: 17/12/2026. Método: janela do HUB Pro aberta pelo Marcos no PC de casa foi trazida para frente e observada somente leitura; nenhuma otimização, limpeza ou ajuste foi aplicado. A captura de imagem da janela foi recusada pelo Windows e a árvore de controles veio vazia (app provavelmente como administrador / WPF sem acessibilidade exposta), então o mapa de módulos foi completado pela página oficial pública do programa. Nada de código, textos longos, ícones ou assets copiados — só layout, módulos e fluxo como inspiração para produto próprio.

## O que é a referência

HUB Pro, do canal brasileiro Mestres da Informática: central de manutenção do Windows 10/11 com mais de 25 ferramentas numa janela só, em português, tema claro/escuro, atualização automática e busca de ferramentas (Ctrl+F). Versão pública citada: 0.3.79.

## Mapa de telas/módulos (7 áreas no menu)

1. **Início / Visão geral** — nota de saúde do PC de 0 a 100 após "Analisar PC" (arquivos inúteis, inicialização, ajustes, saúde do Windows, drivers, discos, espaço, programas desatualizados); quadro "o que merece atenção" só com itens acionáveis e botão para a tela certa; "Corrigir tudo" abre revisão com escolha item a item, cria ponto de restauração e corrige um por vez; análise profunda opcional (15–40 min). Vídeo novo do canal no topo.
2. **Pós-formatação** — assistente em 7 etapas (proteção, Windows Update, ativação, limpeza, programas, configurações, revisão), barra de progresso, cartão "Seu plano" antes de executar, perfis Leve/Equilibrado/Extremo desmarcáveis, retoma de onde parou após reiniciar. Programas via winget oficial.
3. **Programas** — instalar em lote com kits prontos (Essencial, Gamer, Escritório, Criador, Programador, Técnico) e busca no catálogo winget/Store; aba Atualizar (um por vez, aviso se programa aberto impede); Desinstalar em lote com sobras, filtro "sem uso", maiores programas, jogos pelo launcher próprio e "mira" para arrastar até janela/ícone; Apps do Windows (bloatware) com selo Pode remover/Opcional/Não remova e reinstalação posterior.
4. **Otimizar** — Limpeza (analisar → itens com selo Recomendado já marcados → limpar selecionados; documentos/fotos/senhas intocados), memória RAM, manutenção automática; Liberar espaço com prévia, mapa do disco em blocos com filtros e duplicados por conteúdo com prévia (nada marcado, vai para Lixeira, nunca apaga todas as cópias); Ajustes do Windows com selo Seguro/Moderado/Avançado, explicação e valor original guardado; Energia (Economia/Equilibrado/Desempenho máximo, tempos de tela/suspensão); Inicialização com tempo de boot, gráfico, selo de segurança por programa e atraso de 30s a 5min.
5. **Meu PC** — hardware (Windows, placa-mãe, CPU, RAM, GPU, discos), desempenho ao vivo, processos/serviços, "Copiar resumo" e relatório sem dados pessoais; Discos com saúde S.M.A.R.T., temperatura, desgaste, teste de leitura, TRIM/desfragmentação conforme tipo; Drivers com defeito/ausentes, busca via Windows Update, GPU pelo instalador oficial, backup/restauração de drivers, ignorar aparelho; Bateria; Modo jogo (pausa programas escolhidos, energia máxima, desfaz ao desligar); requisitos do Windows 11 item a item com orientação.
6. **Diagnósticos** — Benchmark em 8 categorias com referência 1.000 pontos = PC médio e comparação antes/depois; Internet (download/upload, ping, DNS, perda de pacotes, histórico, sub-aba Conexão com conserto em 3 passos); Vírus (verificação do antivírus do Windows, só verifica); Periféricos (teclado ABNT2, mouse, controle, tela, áudio, microfone, webcam); Pendrive original (teste rápido/completo de capacidade real, identificação USB).
7. **Recuperação** — Consertos rápidos (17 correções), Reparar Windows com ferramentas oficiais (chkdsk, DISM, SFC etc.) com botão Verificar que marca só o reparo necessário; Restauração (pontos, espaço, criar ponto); Instalar Windows (pendrive de instalação); Reiniciar especial (BIOS, Modo de Segurança, reparo); **Central Desfazer** listando tudo que o programa mudou para restaurar item a item; Backup pré-formatação de drivers e Wi-Fi.
- **Configurações/Sobre** — tema, idioma, avisos com programa fechado, acessibilidade (zoom até 150%, leitor de tela), barra da área de trabalho com CPU/RAM/GPU ao vivo e botão de otimizar por perfil, verificação de atualização e voltar versão, redes/ofertas do canal.
- **Tarefas em segundo plano** — troca de tela sem parar a tarefa, progresso ao lado da busca, ponto no menu, aviso ao terminar; só uma tarefa que altera o PC por vez.

## Padrões de UX que valem inspirar

- **Analisar → mostrar → confirmar → aplicar** em tudo; nada muda antes do clique final.
- **Selos de risco/estado** em cada item (Seguro/Moderado/Avançado; Pode remover/Opcional/Não remova; Recomendado pré-marcado, destrutivo nunca pré-marcado).
- **Reversibilidade como produto**: ponto de restauração antes, valor original guardado, Central Desfazer item a item, arquivos só para a Lixeira.
- **Regras de segurança declaradas**: nunca desligar Defender, Firewall, UAC, SmartScreen, Windows Update ou Store.
- **Nota de saúde 0–100 + lista curta de atenção** como porta de entrada para leigo; profundidade disponível sem obrigar.
- **Busca de ferramentas** com tolerância a erro de digitação; tela "Todas as ferramentas" agrupada pelas áreas do menu.
- **Progresso e estado sempre visíveis**: barra de etapas, tarefas em segundo plano, aviso de conclusão, histórico para comparar antes/depois.
- **Linguagem simples em português**, explicação curta por item, sem promessa milagrosa; benchmark com referência compreensível.
- **Relatório compartilhável sem dados pessoais** (copiar resumo) — ótimo para suporte/comunidade.

## Proposta Magnata

Nome de trabalho: **Magnata Control Center** (já existe pasta com esse nome no PC do Marcos) ou **Magnata Hub**. Identidade: gamer escura (grafite/preto + amarelo ou roxo da Mira Certa), mascote Ghost/Teczinho próprio sem copiar assets, linguagem de sócio ("bora deixar esse PC bala, guerreiro"), foco em latência/jogo sem abandonar manutenção geral.

### MVP (primeira versão)
- Início com nota de saúde 0–100 e "o que merece atenção" (diagnóstico somente leitura já existe como script).
- Meu PC: hardware, desempenho ao vivo, copiar resumo sem dados pessoais.
- Otimizar: limpeza segura, inicialização com selos, ajustes gamer com selo de risco (energia, modo jogo, aceleração de mouse, HAGS quando aplicável), tudo com valor original guardado.
- Central Desfazer + ponto de restauração antes de qualquer mudança.
- Benchmark simples antes/depois (CPU, memória, disco, rede/ping) com comparação.
- Busca de ferramentas e tema escuro gamer.

### Fase 2
- Pós-formatação em etapas com kits via winget (kit Gamer/Magnata).
- Programas: instalar/atualizar/desinstalar em lote, bloatware com selos.
- Diagnósticos: internet/ping para jogo, periféricos, discos S.M.A.R.T., drivers.
- Recuperação: consertos rápidos, DISM/SFC guiado, backup de drivers.
- Barra/overlay leve de CPU/RAM/GPU que some em tela cheia; manutenção automática opcional.
- Espaço reservado para as funcionalidades do aplicativo do amigo do Marcos (nome ditado como "balão", ainda não confirmado) assim que ele confirmar nome/pasta e a inspeção segura for feita — entram como módulos próprios, sem copiar código/assets de terceiros.

## Segunda passagem autorizada — 17/12/2026, noite

Marcos autorizou clicar nas opções do HUB Pro aberto para ver as funções. Tentativa refeita: janela localizada e trazida para frente, mas a árvore de controles continuou vazia (0 elementos) e a captura da janela foi recusada pelo Windows. Sem controles legíveis, nenhum clique às cegas foi feito e nenhuma ação de alteração foi executada. O mapa abaixo detalha as funções por seção a partir da página oficial pública, registrado só como estrutura/fluxo genérico para produto próprio.

### Funções por seção (detalhe)

- **Início:** análise rápida com nota 0–100, itens de atenção com atalho para a tela certa, correção em lote com revisão item a item e ponto de restauração, análise profunda opcional, busca de ferramentas tolerante a erro, conteúdo do canal no topo.
- **Pós-formatação:** assistente em etapas com progresso, plano revisável antes de executar, perfis de intensidade desmarcáveis, retomada após reiniciar, instalação de programas por gerenciador oficial.
- **Programas:** kits de instalação por perfil, busca em catálogo oficial, atualização em lote um por vez, desinstalação em lote com sobras e filtro de sem uso, mira para identificar programa pela janela/ícone, apps pré-instalados com selo de risco e reinstalação.
- **Otimizar:** limpeza com recomendados pré-marcados, liberar memória, manutenção automática, liberar espaço com prévia, mapa do disco com filtros, duplicados por conteúdo com prévia e proteção contra apagar todas as cópias, ajustes com selo de risco e valor original, energia, inicialização com tempo de boot, selos e atraso programado.
- **Meu PC:** hardware, desempenho ao vivo, processos/serviços, copiar resumo e relatório sem dados pessoais, saúde de discos, drivers com backup/restauração e ignorar aparelho, bateria, modo jogo reversível, requisitos do sistema novo item a item.
- **Diagnósticos:** benchmark em categorias com referência simples e comparação antes/depois, internet com histórico e sub-aba de conexão, verificação com antivírus do sistema, testes de periféricos, teste de mídia removível falsificada.
- **Recuperação:** consertos rápidos, reparo guiado com verificação prévia, pontos de restauração, mídia de instalação, reiniciar especial, Central Desfazer item a item, backup pré-formatação de drivers e redes.
- **Configurações/Sobre:** tema, idioma, avisos, acessibilidade, barra de desempenho, atualização e voltar versão, redes sociais e ofertas do canal, tarefas em segundo plano com progresso visível.

## Marca Mira Certa Tech dentro do otimizador

Ideia do Marcos: em vez da marca do canal de referência, o nosso otimizador divulga a **Mira Certa Tech** — página de ofertas, Instagram @miracertatech e grupo de ofertas no WhatsApp — sem poluir a experiência.

- **Nome sugerido:** **Mira Certa Hub** ou **Teczinho Otimizador** (decisão do Marcos). Assinatura discreta: "by Mira Certa Tech — Indicação sem erro".
- **Topo da tela Início:** cartão pequeno do Teczinho com uma oferta/indicação do dia e botão para a página — equivalente funcional ao cartão de conteúdo do canal na referência, mas com a nossa marca e sem travar o uso.
- **Menu lateral, rodapé:** três atalhos fixos e discretos — Página de ofertas, Instagram e Grupo no WhatsApp — com os ícones próprios da Mira Certa.
- **Tela Sobre:** história curta da Mira Certa, links oficiais, transparência de afiliado e botão de sugestões.
- **Momentos naturais de divulgação:** após benchmark ("quer peça nova? confere as indicações"), após diagnóstico de disco cheio ou hardware fraco (sugestão de upgrade com link da página), e no relatório compartilhável (assinatura Mira Certa no rodapé do texto copiado).
- **Regras de UX:** divulgação nunca bloqueia função, sem pop-up repetitivo, opção de ocultar o cartão de ofertas nas configurações, links sempre para os canais oficiais já existentes.
- **Identidade visual:** roxo escuro + amarelo da Mira Certa, Teczinho como mascote próprio, linguagem de sócio em português, código e assets 100% nossos.

## Espaço reservado — aplicativo do amigo ("balão")

Marcos vai baixar um aplicativo do amigo, nome ditado como "balão" (ainda não confirmado). Verificação em 17/12/2026 à noite: nenhum arquivo novo óbvio com esse nome na Área de Trabalho ou Downloads; nada foi baixado nem executado por nós.

Quando o arquivo estiver no PC:
1. Inspecionar metadados e origem sem executar; conferir reputação e, se possível, hash/antivírus.
2. Só abrir com autorização do Marcos e navegar somente leitura pelas funções.
3. Registrar as funções úteis como ideias genéricas para módulos próprios do nosso otimizador, sem copiar código, textos ou assets.
4. Priorizar o que a referência principal não tem — especialmente foco gamer/latência — para diferenciar o produto.

## Terceira passagem — 17/12/2026, 21h13

Marcos pediu navegação guia por guia no HUB Pro aberto, com prints. Nova tentativa: duas janelas do programa localizadas e trazidas para frente, mas ambas com árvore de controles vazia (0 elementos) e captura de janela recusada pelo Windows. Nenhum clique às cegas e nenhuma alteração feita. O mapa de funções por guia acima segue válido; para refinar cartões/ícones/abas com fidelidade visual, os prints abaixo do Marcos são o caminho.

### Prints pedidos ao Marcos (um por guia, janela maximizada, sem dados pessoais)

1. **Início** — nota de saúde, itens de atenção e cartões do topo.
2. **Pós-formatação** — etapas do assistente e cartão do plano.
3. **Programas** — abas (instalar/atualizar/desinstalar/apps do Windows) e um cartão de kit.
4. **Otimizar** — subseções de limpeza, ajustes, energia e inicialização, com selos visíveis.
5. **Meu PC** — já recebido em 17/12 (visão geral); faltam Desempenho agora, Discos, Drivers, Bateria e Windows 11.
6. **Diagnósticos** — benchmark, internet, vírus, periféricos e pendrive.
7. **Recuperação** — consertos rápidos, reparar, restauração e Central Desfazer.
8. **Configurações/Sobre** — tema, acessibilidade e barra de desempenho.
9. **Menu lateral inteiro** — ícones de cada guia em tamanho legível, tema claro e escuro.

Com esses prints, o Mira Certa Hub replica as funções e a organização genérica de cartões/abas com identidade, cores e ícones próprios.
