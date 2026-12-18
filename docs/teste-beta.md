# Teste beta — Mira Certa Hub v0.9 (somente leitura)

Autorização do Marcos (17/12/2026): executar/testar versões beta no PC
dele a critério do Price, atualizando aos poucos. Limites combinados:

- Beta **somente leitura** primeiro: nada de aplicar otimização, limpeza
  ou ajuste sem confirmação específica do Marcos.
- **Nunca executar o BalãoBoost** — detectado como trojan pelo Kaspersky.
  As funções dele entram no Mira Certa Hub como código próprio, não como
  arquivo reaproveitado.
- Respeitar a verificação completa do Kaspersky: não sobrecarregar nem
  interromper a varredura. Teste beta só depois que ela terminar.

## Roteiro do primeiro teste no PC (quando a varredura acabar)

1. Confirmar no Kaspersky: proteção ativa e verificação completa concluída
   sem ameaça ativa. Se aparecer detecção nova, parar e tratar antes.
2. Baixar o repositório privado `otimizador-pc` (ZIP pelo GitHub ou clone)
   para uma pasta nova, sem misturar com downloads antigos.
3. Conferir Python 3.10+: `python --version`. Sem Python, instalar do
   site oficial python.org marcando "Add python.exe to PATH".
4. Na pasta do projeto, rodar um comando por vez e observar a saída:
   - `python -m app saude`
   - `python -m app meu-pc`
   - `python -m app inicializacao`
   - `python -m app rota`
   - `python -m app modo-jogo`
   - `python -m app otimizar`
   - `python -m app programas --limite 20`
   - `python -m app diagnosticos`
   - `python -m app recuperacao`
   - `python -m app gui`
5. Conferir: nota de saúde coerente com a máquina, Meu PC sem dado
   pessoal, inicialização listando itens reais, rota medindo ping e
   Central Desfazer vazia. Nenhum comando pede administrador nem altera
   configuração — se algo pedir, parar e avisar o Price.
6. Reportar ao Price: saída dos comandos ou print da GUI, qualquer erro
   e o que achou do visual. Ajustes entram em beta seguinte, um por vez,
   sempre com valor original guardado e desfazer testado.


## Novidades da v0.2 para conferir no beta

- Menu lateral: Início, Modo Jogo, Otimizar, Meu PC, Programas,
  Diagnósticos, Recuperação e Sobre.
- Otimizar mostra tamanhos estimados de temporários/cache conhecidos
  sem apagar nada e selos Manter/Opcional/Revisar na inicialização.
- Programas lista instalados somente leitura; Diagnósticos roda Rota
  do Jogo + benchmark leve e guarda histórico local comparável.
- Recuperação mostra Central Desfazer e ponto de restauração apenas
  como planejado. Nenhum ajuste é aplicado nesta versão.


## Novidades da v0.3 para conferir no beta

- Início virou dashboard: medidor circular da nota de saúde, cartões de
  processador/RAM/disco/inicialização com mini barras de dados reais,
  lista "merece atenção" com selos coloridos e cartão do Teczinho com
  indicação do dia e botões da página, Instagram e grupo de ofertas.
- Seções em cartões com selos de risco/estado; janela redimensionável
  com rolagem do conteúdo.
- Identidade visual própria Mira Certa (grafite/roxo/amarelo), inspirada
  só em padrões genéricos de dashboard — sem copiar visual, textos ou
  assets de outro programa.
- Continua somente leitura: nenhum ajuste é aplicado nesta versão.

## Novidades da v0.4 para conferir no beta

- Feedback visual do Marcos aplicado: cabeçalho superior branco com o
  mascote Teczinho ao lado do título Mira Certa Hub em fonte limpa
  (Segoe UI), fundo claro e cartões brancos no espírito da página
  Mira Certa, menu lateral roxo escuro.
- Medidor da nota de saúde renderizado com cobertura antisserrilhada:
  a barra verdinha não tem mais serrilhamento nas bordas.
- Atalhos da página, Instagram e grupo também no cabeçalho.
- Tema claro/escuro alternável no botão do cabeçalho (ou
  `python -m app gui --tema escuro`): claro com topo branco no
  espírito da página, escuro grafite/roxo para jogar à noite.
  Organização de dashboard em padrões genéricos, identidade Mira
  Certa própria — sem copiar visual, textos ou assets de outro
  programa.
- Continua somente leitura: nenhum ajuste é aplicado nesta versão.

## Caminho futuro: do Python ao aplicativo final

Hoje o beta roda via Python (`python -m app gui`), o que é ótimo para
testar rápido, mas ainda não é o aplicativo final para o público.
Caminho planejado, nesta ordem:

1. **Executável Windows** empacotado (PyInstaller ou Nuitka) gerando
   `MiraCertaHub.exe` único, sem exigir Python instalado, com ícone
   do Teczinho e versão embutida.
2. **Assinatura digital** do executável para reduzir alerta do
   SmartScreen/antivírus — programa novo sem assinatura que mexe em
   configurações sempre levanta suspeita, e confiança é o produto.
3. **Instalador** simples (Inno Setup) com atalho na Área de
   Trabalho, desinstalador limpo e atualização verificada.
4. **Distribuição pela Mira Certa**: download na página/Instagram/
   grupo, notas de versão e canal de feedback do beta.
5. Só depois, funções que aplicam ajuste — uma por vez, com
   confirmação, valor original guardado e desfazer testado.

## Novidades da v0.5 para conferir no beta

- Feedback do Marcos aplicado: ícones das guias do menu lateral
  limpos, sem barra/quadradinho atrás do ícone. Glifos próprios
  desenhados em código (casa, controle, velocímetro, monitor,
  grade, pulso, escudo e informação), PNG transparente com borda
  suave, roxo claro no repouso e amarelo na seção ativa, nos dois
  temas, com hover e indicador fino de seleção.
- Sem copiar ícones, imagens ou layout de outro programa: só o
  padrão genérico de ícone limpo ao lado do nome da seção, nas
  cores Mira Certa.
- Continua somente leitura: nenhum ajuste é aplicado nesta versão.


## Novidades da v0.6 para conferir no beta

- Feedback de cores do Marcos aplicado: o amarelão saiu dos botões
  do topo e do cartão do Teczinho — agora são azuis em degradê
  próprio com texto branco. Amarelo ficou só como selo pontual de
  atenção, em tom mais fechado.
- Medidor da nota sem o verde escuro/destacado: arco em azul
  degradê suave, sem serrilhamento, e rótulo "Máquina afiada" em
  azul legível nos dois temas.
- Arco circular decorativo em degradê azul/roxo em volta do
  mascote Teczinho no cabeçalho, sem cobrir o personagem.
- Menu lateral com quina/canto arredondado e transição suave para
  o conteúdo; ícones limpos mantidos, seção ativa em azul claro.
- Identidade própria Mira Certa, sem copiar paleta exata, ícones,
  imagens ou layout de outro programa.
- Continua somente leitura: nenhum ajuste é aplicado nesta versão.

## Novidades da v0.7 para conferir no beta

- Captura comparativa do Marcos aplicada com identidade própria:
  Teczinho bem maior e nítido no cabeçalho (arte própria em alta
  resolução, redução com qualidade), título deslocado para a
  direita e azul mantido como cor de ação.
- Meu PC em cartões ricos somente leitura: sistema, processador
  com nome amigável, RAM com tipo/pentes quando detectável, placa
  de vídeo, armazenamento com barra e placa-mãe/BIOS, com
  fallbacks honestos quando algo não é detectado.
- Abas Visão geral / Desempenho agora / Disco e botões Copiar
  resumo / Salvar relatório, sem nome, nome do PC, números de
  série ou senhas.
- Correção do TypeError da medição de ping visto no console do
  beta: saída vazia ou em bytes do Windows não derruba mais a
  Rota do Jogo (teste de regressão incluído).
- HUB Pro observado só pela captura enviada e tentativa de
  leitura da janela: controles/captura continuam inacessíveis,
  nenhum clique às cegas e nada copiado — só padrões genéricos
  de cartões, grade e abas.
- Continua somente leitura: nenhum ajuste é aplicado nesta versão.

## Novidades da v0.8 para conferir no beta

- Feedback do Marcos aplicado: arco em volta do Teczinho removido.
- Mascote gerado da arte própria 1600×1600 da página Mira Certa,
  recorte quadrado e redução de qualidade direto para 124×124, o
  tamanho exato de exibição. Sem redução posterior no Tkinter, que
  era o que deixava o bonequinho sem qualidade.
- Acabamento geral mais próximo de dashboard moderno, com
  identidade própria: cartões e selos mais respiráveis, mini barras
  com pontas arredondadas, azul/roxo Mira Certa nos dois temas.
- Funções/organização o mais próximo possível em padrões genéricos,
  sem copiar visual, ícones, textos ou assets de outro programa.
- Continua somente leitura: nenhum ajuste é aplicado nesta versão.


## Novidades da v0.9 para conferir no beta

- Base do executável Windows: `launcher.py` + PyInstaller em modo
  janela (`MiraCertaHub.exe`), ícone próprio do Teczinho gerado no
  build, script reproduzível `scripts/build-windows.ps1` e workflow
  `.github/workflows/release-windows.yml` que gera `.exe` +
  manifesto em tag `v*` ou manualmente.
- Botão **Verificar atualização** no rodapé do menu e comando
  `python -m app atualizar`: lê manifesto público (versão, URL
  HTTPS e SHA-256), mostra a novidade e só baixa/abre após
  confirmação, com hash conferido. Sem canal publicado, avisa com
  honestidade. Nada de atualização silenciosa nem token no app:
  repositório privado exige autenticação, o canal final é release
  pública ou servidor próprio da Mira Certa.
- Executável novo sem assinatura pode gerar alerta do
  SmartScreen/antivírus: não desativar proteção nem criar exceção.
  Assinatura digital é o próximo passo de confiança, com
  certificado fora do repositório.
- Continua somente leitura: nenhum ajuste é aplicado nesta versão.
