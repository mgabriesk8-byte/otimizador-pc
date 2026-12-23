# Mira Certa Hub — Otimizador de PC

Produto único da **Mira Certa Tech**: manutenção geral do Windows + modo jogo/latência, seguro, transparente e reversível. Nada de apagar coisa no escuro: cada ajuste mostra o que faz, cria ponto de restauração/backup antes e tem como desfazer.

Plano completo em [docs/plano-mira-certa-hub.md](docs/plano-mira-certa-hub.md) e análise de referência em [docs/analise-hub-pro.md](docs/analise-hub-pro.md).

## Princípios

- **Somente leitura primeiro**: o diagnóstico lê a máquina sem alterar configuração nenhuma.
- **Ponto de restauração** antes de qualquer mudança séria.
- **Reversível**: todo ajuste aplicado pelo app pode ser desfeito.
- **Sem tweak milagroso** de registro sem prova e sem volta.
- **Sem desativar segurança** (Defender, firewall, atualizações) por padrão.
- Explicações em português simples: ganho esperado e risco de cada ajuste.

## MVP (primeira versão)

1. **Diagnóstico** — CPU, GPU, RAM, SSD, Windows, drivers, plano de energia, Modo Jogo/HAGS, inicialização, ping e processos pesados.
2. **Latência pra jogo** — plano de energia alto desempenho, Modo Jogo, aceleração de GPU, mouse sem aceleração, rede (DNS e ajustes seguros), overlays desnecessários.
3. **Debloat leve** — listar apps pré-instalados e serviços opcionais; o usuário escolhe o que sai, nada é removido sem confirmação.
4. **Inicialização** — o que abre com o Windows e o impacto de cada item.
5. **Limpeza** — temporários, cache e lixeira, com tamanho antes/depois.
6. **Desfazer** — restaurar qualquer ajuste feito pelo app.

Detalhes em [docs/roteiro-mvp.md](docs/roteiro-mvp.md).

## Como rodar o Mira Certa Hub (v1.2 Etapa 3)

Requer Python 3.10+ e nenhuma dependência externa. Na pasta do projeto:

```bash
python -m app gui            # interface gráfica (estrutura nova v1.0)
python -m app saude          # nota de saúde e itens de atenção
python -m app meu-pc         # resumo do hardware, sem dados pessoais
python -m app rota           # Rota do Jogo: ping/jitter/perda (alvos configuráveis)
python -m app inicializacao  # itens que abrem com o sistema
python -m app modo-jogo      # energia/Modo Jogo/HAGS/mouse/rede-USB em análise
python -m app otimizar       # limpeza estimada + inicialização com selos
python -m app programas      # programas instalados, somente leitura
python -m app diagnosticos   # Rota do Jogo + benchmark leve com histórico
python -m app recuperacao    # Central Desfazer e ponto de restauração planejado
python -m app desfazer       # Central Desfazer
python -m app sobre          # Mira Certa Tech e links oficiais
python -m app atualizar      # verificar atualização (manifesto público)
python -m unittest discover -s tests   # testes automatizados
```

### Estrutura da interface (v1.2 Etapa 3)

Menu lateral em **roxo profundo** com degradê atrás do Teczinho,
texto branco, item ativo em pill branca e card claro da Mira Certa
Tech no rodapé do menu (slogan inteiro, sem corte), com as seções
nesta ordem: **Início** (nota de saúde, Analisar PC, Meu computador
resumido e acessos rápidos), **Pós-formatação** (assistente de 7
etapas descrito; execução em etapa futura), **Programas** (catálogo
por categorias — Web, Compactadores, Games, Básicos, Desenvolvedor —
com revisão e **instalação de verdade via winget**; aba Instalados
com a lista somente leitura), **Otimizar** (com **limpeza real**
dos temporários seguros), **Meu PC**, **Diagnósticos**,
**Recuperação** (Central Desfazer, com desinstalar de verdade) e
**Configurações** (avisos planejados, verificar atualização, tema
claro/escuro e Sobre). Detalhes em
[docs/etapa-1-estrutura.md](docs/etapa-1-estrutura.md),
[docs/etapa-2-fluidez-visual-aplicar.md](docs/etapa-2-fluidez-visual-aplicar.md)
e [docs/etapa-3-visual.md](docs/etapa-3-visual.md).

Etapa 3, em resumo: **só a roupa** — menu roxo profundo definido,
cartões brancos com sombra em camadas sobre o fundo quase branco,
cores saturadas e hierarquia tipográfica mais forte. Funções,
fluxos e textos são exatamente os da Etapa 2: **fluidez**
(leituras pesadas em thread, com "Analisar..." e a janela sempre
livre) e o **aplicar de verdade** — instalar programas via winget e
limpar temporários, sempre com confirmação explícita na tela,
resultado visível e registro na Central Desfazer. O atualizador do
app também ganhou canal: o manifesto público das releases do GitHub
(versões novas precisam sair como **release de tag** `v*`).

## Como rodar o diagnóstico (somente leitura)

1. Baixe `scripts/diagnostico-somente-leitura.ps1`.
2. Clique com o botão direito no arquivo → **Executar com o PowerShell**.
3. O relatório é salvo na Área de Trabalho como `diagnostico-pczao.txt`.

O script **não altera nenhuma configuração** — só lê informações da máquina.

## Status

**v1.2 Etapa 3**: redesenho visual do tema claro — menu lateral em
roxo profundo com degradê no topo e pill branca no item ativo,
cartões brancos com sombra em camadas sobre fundo quase branco,
cores saturadas, card do rodapé sem texto cortado e janela padrão
mais alta (1120x800) para a barra lateral caber inteira. Nenhuma
função mudou. 81 testes automatizados passando e GUI navegada
seção a seção nos dois temas em display virtual, sem exceções.
Detalhes em [docs/etapa-3-visual.md](docs/etapa-3-visual.md).

Histórico — **v1.1 Etapa 2**: fluidez (análises em thread, sem congelar a
janela), visual definido (contorno/sombra/cores saturadas),
instalação de verdade via winget com confirmação e desfazer na
Central, limpeza real dos temporários seguros com antes/depois
medido e canal de atualização publicado (manifesto das releases).
76 testes automatizados passando e GUI conferida seção a seção em
display virtual. Detalhes em
[docs/etapa-2-fluidez-visual-aplicar.md](docs/etapa-2-fluidez-visual-aplicar.md).

Histórico — **v1.0 Etapa 1 (somente leitura)**: nova estrutura visual
com menu lateral claro, Teczinho no topo, card Mira Certa Tech no
rodapé do menu e Programas por categorias com revisão de comandos
winget (sem instalar). 56 testes automatizados passando e GUI
conferida seção a seção. Detalhes em
[docs/etapa-1-estrutura.md](docs/etapa-1-estrutura.md).

Histórico — **v0.9 funcional (somente leitura)**: base do executável Windows
(PyInstaller em modo janela, ícone do Teczinho, script
`scripts/build-windows.ps1` e workflow de release no GitHub
Actions) e botão **Verificar atualização** com manifesto público,
confirmação do usuário e SHA-256 conferido antes de abrir o
atualizador — canal ainda não publicado, sem token no app; ver
[docs/release-e-atualizacao.md](docs/release-e-atualizacao.md).
Base da v0.8: Teczinho sem arco em volta,
gerado da arte própria 1600×1600 da página Mira Certa e exibido
nítido em 124×124 no tamanho exato (sem a redução borrada do
Tkinter), cartões/selos/barras com acabamento mais respirável.
Base da v0.7: Meu PC em cartões ricos
(sistema, processador com nome amigável, RAM com tipo/pentes quando
detectável, placa de vídeo, armazenamento com barra e placa-mãe),
abas Visão geral/Desempenho agora/Disco, botões Copiar resumo e
Salvar relatório sem dados pessoais, Teczinho maior e nítido no
cabeçalho com o título mais à direita e correção do TypeError da
medição de ping no Windows. Visual no espírito da página Mira
Certa — cabeçalho branco com o mascote Teczinho nítido e sem arco,
título em fonte limpa, fundo claro, cartões
brancos, menu lateral roxo com quina arredondada e azul como cor de
ação: botões em degradê azul próprio, medidor da nota em azul degradê
sem serrilhamento e amarelo só como selo pontual de atenção. Dashboard no Início
com medidor circular suave da nota de saúde (sem serrilhamento) e
tema claro/escuro alternável,
cartões de processador, RAM, disco e inicialização com mini barras de
dados reais, lista "merece atenção", cartão do Teczinho com indicação
do dia e atalhos da página, Instagram e grupo. Menu lateral com ícones limpos próprios, sem quadradinho atrás,
roxo claro no repouso e azul claro na seção ativa: Início,
Modo Jogo, Otimizar, Meu PC, Programas, Diagnósticos, Recuperação e
Sobre; análise de limpeza com tamanhos estimados sem apagar,
inicialização com selos, programas instalados, benchmark leve com
histórico local, Rota do Jogo fase 1 e Central Desfazer visível.
Testes automatizados cobrem a lógica pura. Próximo passo: primeiro ajuste
reversível, um por vez (confirmar → aplicar → desfazer), medindo
antes/depois.
