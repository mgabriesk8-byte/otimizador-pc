# Etapa 1 (v1.0) — Nova estrutura visual + Programas por categorias

Entregue em 23/12/2026. O app foi reestruturado na mesma ordem de
seções da referência de funções que o Marcos filmou (HUB Pro), com
código, textos, ícones e marca 100% próprios da Mira Certa Tech.
Continua valendo a regra do projeto: **analisar → mostrar → confirmar
→ aplicar** — nesta etapa, nada é aplicado, apagado ou instalado.

## O que entrou

### Estrutura e identidade
- Menu lateral **claro (roxinho claro + branco)** com, nesta ordem:
  Início, Pós-formatação, Programas, Otimizar, Meu PC, Diagnósticos,
  Recuperação e Configurações.
- **Teczinho no topo do menu** (asset próprio já existente, no tamanho
  exato de exibição) + nome "Mira Certa Hub".
- **Card Mira Certa Tech no rodapé do menu**: página
  miracertatech.com.br, Instagram @miracertatech e grupo de ofertas no
  WhatsApp, abrindo no navegador (links de `app/links.py`; o link da
  página foi atualizado para o domínio próprio).
- Tema escuro continua disponível (botão na seção Configurações).
- Ícones novos desenhados em código para Pós-formatação e
  Configurações; Modo Jogo e Sobre saíram do menu (ver abaixo).

### Início
- Nota de saúde e recomendações reaproveitados de
  `analysis.py`/`dashboard.py`, com o medidor já existente.
- Botão **Analisar PC** (reexecuta a análise), bloco **Meu
  computador** resumido (sistema, processador, RAM, disco livre) com
  atalho "Ver meu PC", e **acessos rápidos**: Pós-formatação,
  Programas, Testar internet (Diagnósticos) e Desfazer alterações
  (Recuperação).
- Cartões de hardware, "Merece atenção" e o cartão do Teczinho com a
  indicação do dia, como na v0.9.

### Programas por categorias (novo módulo `app/programas_catalogo.py`)
- Categorias decididas pelo Marcos: **Web** (Firefox, Chrome, Brave,
  Opera GX), **Compactadores** (7-Zip; WinRAR como site oficial),
  **Games** (Steam, Epic Games Launcher, EA app, Ubisoft Connect,
  GOG Galaxy; Battle.net como site oficial), **Básicos** (VLC, Adobe
  Acrobat Reader, LibreOffice, qBittorrent, Discord, Spotify,
  Telegram Desktop; WhatsApp Desktop como site oficial) e
  **Desenvolvedor** (VS Code, Git, Python, Node.js LTS, Windows
  Terminal). Total: 25 programas.
- Cada item tem nome, descrição curta em português e ID oficial do
  winget **somente quando conhecido**; sem ID confiável, o item fica
  marcado como "site oficial" — nenhum ID foi inventado.
- Tela com abas por categoria, checkboxes, contador de selecionados e
  aba **Revisar instalação**, que mostra a lista final e os comandos
  winget exatos que *seriam* executados. O botão de instalar fica
  desabilitado ("entra na próxima etapa") — **nada é instalado**.
- Aba **Instalados** mantém a lista somente leitura da v0.9.

### Seções migradas (sem perder função)
- **Otimizar**: análise de limpeza + inicialização com selos, como
  antes; a análise do **Modo Jogo** (que saiu do menu) foi anexada ao
  final desta tela, e o comando de CLI `modo-jogo` continua igual.
- **Meu PC**: cartões ricos e abas (Visão geral, Desempenho agora,
  Disco), copiar resumo e salvar relatório — idênticos à v0.9.
- **Diagnósticos**: Rota do Jogo + benchmark leve com histórico.
- **Recuperação**: Central Desfazer, como já existia.
- **Sobre**: o conteúdo (texto e transparência de afiliado) foi para
  dentro de **Configurações**.

### Pós-formatação
- Tela estruturada com as 7 etapas (Proteção, Atualizações, Ativação,
  Apps do Windows, Programas, Configurações, Revisão), cada uma
  descrita em português simples, deixando claro que a execução
  automática entra numa etapa futura.

### Configurações
- **Avisos inteligentes planejados** listados e marcados como
  "Planejado": espaço em disco, programa novo na inicialização, PC
  pesado por muito tempo e DNS trocado.
- **Verificar atualização** (o fluxo de `updater.py`, com confirmação
  e SHA-256) acessível aqui e também no rodapé do menu.
- Alternância de tema claro/escuro e o bloco Sobre.

## O que ficou para as próximas etapas
- **Instalar de verdade via winget**: confirmação explícita, ponto de
  restauração antes, registro na Central Desfazer e medição
  antes/depois.
- **Aplicar ajustes** um a um (limpeza com prévia e Lixeira,
  inicialização, energia/Modo Jogo), sempre reversível.
- **Consertos rápidos executáveis** na Recuperação (fila de impressão,
  DISM/SFC guiado etc.).
- **Pós-formatação executável**, com plano revisável e retomada.
- **Avisos inteligentes funcionando** (os interruptores de
  Configurações).
- Relatório "antes e depois" compartilhável com a marca Mira Certa.

## Como testar no Windows
1. Baixe/clone o repositório e abra a pasta do projeto.
2. Rode `python -m app gui` (Python 3.10+, sem dependências externas).
3. Confira: menu claro com o Teczinho no topo; as 8 seções abrem;
   em Programas, marque itens em categorias diferentes e abra
   "Revisar instalação" para ver os comandos winget (nada instala);
   em Configurações, use "Verificar atualização" e o tema escuro.
4. Testes automáticos: `python -m unittest discover -s tests`
   (56 testes, incluindo o novo `tests/test_programas_catalogo.py`).
5. A CLI continua igual: `python -m app saude`, `meu-pc`, `rota`,
   `otimizar`, `programas`, `diagnosticos`, `recuperacao`, `sobre`,
   `atualizar`.
