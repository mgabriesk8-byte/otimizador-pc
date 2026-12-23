# Etapa 2 (v1.1) — Fluidez, visual definido, instalar e limpar de verdade

Entregue em 23/12/2026, a partir do feedback do Marcos ao testar a
v1.0 no PC dele: (1) o app **travava** enquanto analisava; (2) o
visual ficou **pálido/lavado** perto da referência ("mais definição
nas cores e contornos"). A etapa ataca os dois pontos e liga o
primeiro "aplicar de verdade": instalar programas e limpeza real.
A regra continua: **analisar → mostrar → confirmar → aplicar**.

## 1. Fluidez — nada de janela congelada

- Toda leitura pesada roda em **thread separada**: análise de saúde
  do **Início**, **Meu PC** (componentes e desempenho), **Otimizar**
  (medição das pastas + inicialização), **Diagnósticos** (ping da
  Rota do Jogo + benchmark) e a aba **Instalados** de Programas.
- A tela afetada mostra um cartão **"⏳ Analisando..."** e a janela
  continua livre (dá para trocar de seção no meio da leitura).
- O resultado volta para a thread principal via `after(0, ...)`.
  Um contador de navegação invalida conclusões atrasadas: se o
  usuário trocou de seção, a thread antiga **não desenha por cima**
  da tela atual.
- Os dados e textos são os mesmos da v1.0 — só mudou onde/quando
  a conta é feita. Instalar, desinstalar e limpar também rodam em
  thread, com progresso desenhado na tela (nada escondido).

## 2. Visual definido (mesma identidade, com presença)

- Identidade mantida: roxinho claro + branco, Teczinho no topo,
  estrutura da Etapa 1. Nada foi copiado do visual da referência.
- O que mudou para "definir":
  - **Contorno**: borda dos cartões de 1px lavado para **2px em roxo
    firme** (`#9d83d6` no claro) + **faixa-sombra** inferior em tom
    mais escuro, simulando a elevação do cartão.
  - **Cores saturadas**: azul de ação `#2563eb → #1d4ed8`, fim do
    degradê `#38bdf8 → #0284c7`; medidor de saúde com degradês mais
    fortes (azul, âmbar `#d97706` e vermelho `#dc2626`).
  - **Contraste**: texto principal `#1c1130`, texto secundário
    `#52436f`, fundo e menu mais presentes (`#ece5fa` / `#ddcdfc`).
  - Tema escuro mantido e funcional, com bordas/sombra ajustadas.

## 3. Programas — instalar de verdade (só Windows)

Novo módulo `app/instalacao.py`. Na aba **Revisar instalação**:

- O botão **Instalar selecionados (N)** só habilita para itens com
  **ID oficial do winget**. Item "site oficial" continua só
  informativo, listado à parte como "baixar no site oficial".
- Fora do Windows, ou sem winget no PC, o botão fica desabilitado
  **com o motivo escrito na tela**.
- Fluxo obrigatório: a revisão mostra a lista e os comandos exatos →
  **diálogo de confirmação** com cada programa e cada comando →
  execução de `winget install --id <ID> -e
  --accept-source-agreements --accept-package-agreements`, **um por
  vez**, com o resultado de cada um (✅/❌ e código) desenhado na
  tela → cada sucesso é registrado na **Central Desfazer**.
- **Desfazer instalação**: na Recuperação, cada instalação aplicada
  tem o botão "↩️ Desfazer (desinstalar)", que mostra o comando
  `winget uninstall --id <ID> -e --accept-source-agreements`, pede
  confirmação e só então executa; sucesso marca o registro como
  desfeito.
- Falha de um programa não interrompe os demais; o resumo final diz
  quantos de quantos instalaram.

## 4. Limpeza real e segura (Otimizar)

Novo módulo `app/limpeza.py`. Escopo travado no seguro:

- **Somente**: temporários do usuário (`%TEMP%`), temporários do
  Windows (`C:\Windows\Temp`, o que o sistema permitir) e miniaturas/
  cache de ícones do Explorer. **Sem** registro do Windows, **sem**
  Lixeira nesta etapa, **sem** nenhuma outra pasta.
- A tela mostra cada pasta com arquivos e tamanho e o **total** →
  botão "Limpar temporários agora" → **confirmação** com a lista e o
  total → apaga só arquivos (em uso/sem permissão são **pulados e
  contados**, nunca forçados; links simbólicos ficam de fora) →
  resultado com **antes/depois medido** e o espaço liberado de
  verdade.
- **Honestidade**: a tela avisa que arquivo temporário apagado **não
  volta**. Por isso a limpeza entra na Central Desfazer apenas como
  **histórico informativo** (`desfazivel=False`), fora da lista de
  pendentes desfazíveis.

## 5. Atualizador dentro do app — canal publicado

O mecanismo existia desde a v0.9 (`app/updater.py`: manifesto →
mostra a novidade → confirma → baixa → confere SHA-256 → oferece
abrir), mas a URL padrão era vazia. Agora:

- `URL_MANIFESTO_PADRAO` =
  `https://github.com/mgabriesk8-byte/otimizador-pc/releases/latest/download/update-manifest.json`
  — é o `update-manifest.json` que o workflow `release-windows.yml`
  já gera (version, download_url, sha256, notes, published_at) e
  anexa às releases; `releases/latest/download/` aponta sempre para
  a release mais recente.
- Overrides continuam com prioridade sobre o padrão, nesta ordem:
  variável de ambiente `MIRA_CERTA_UPDATE_MANIFEST_URL`, depois
  `~/.mira-certa-hub/update.json`.
- Fluxo: comparar versão → se houver mais nova, mostrar versão e
  notas → confirmar → baixar o `.exe` da release → conferir SHA-256
  → oferecer abrir o atualizador. Sem novidade: **"Você está na
  versão mais recente"**. Erros de rede/manifesto aparecem em
  português simples; a verificação roda em thread (botão em
  Configurações e no rodapé do menu), sem travar a interface.
- **Pré-requisito operacional**: as próximas versões precisam sair
  como **release de tag** (`v*`) no GitHub para o atualizador
  enxergar. Build por `workflow_dispatch` gera só o artefato
  `MiraCertaHub-windows`, **sem release e sem manifesto público** —
  serve para teste manual, não para atualizar os usuários.

## Testes

`python -m unittest discover -s tests` — **76 testes passando**
(56 da v1.0 + 20 novos):

- `tests/test_limpeza.py` (7): medição de pasta de teste, seleção de
  arquivos apagáveis (recursiva, sem link simbólico) e execução com
  antes/depois medido — tudo em pastas temporárias injetadas.
- `tests/test_instalacao.py` (6): montagem dos comandos
  install/uninstall a partir do catálogo, um por vez, falha de um
  sem parar os outros, item "site oficial" nunca executa, erro do
  executor — com executor fake injetado (nenhum winget roda).
- `tests/test_programas_catalogo.py` (+2): `comando_instalar_args` /
  `comando_desinstalar_args` e item sem ID sem argumentos.
- `tests/test_updater.py` (+5): URL padrão configurada, prioridade
  dos overrides (ambiente > arquivo > padrão) e parsing do manifesto
  no formato exato do workflow.
- Ajustes em testes antigos: a frase da revisão ("nada será
  instalado nesta etapa" → instalação com confirmação), a versão
  (1.0.0 → 1.1.0) e o azul de ação saturado da Etapa 2.
- Smoke test manual em display virtual (Xvfb): as **8 seções**
  renderizam, incluindo os fluxos assíncronos (Início com nota,
  Otimizar com a limpeza, Diagnósticos com a Rota do Jogo), nos
  temas claro e escuro.

## Como testar no Windows

1. Rode `python -m app gui` (ou o executável da release).
2. **Sem travar**: abra o app e troque de seção enquanto o Início
   mostra "Analisando..." — a janela responde na hora; a nota de
   saúde aparece quando a leitura termina.
3. **Visual**: compare com a v1.0 — cartões com contorno e sombra,
   azul forte nos botões e no medidor, texto bem legível.
4. **Instalar um programa pequeno**: em Programas → Compactadores,
   marque **7-Zip** → aba "Revisar instalação" → confira o comando →
   **Instalar selecionados (1)** → confirme no diálogo → veja o ✅
   na tela. Depois abra **Recuperação**: a instalação do 7-Zip está
   lá com o botão "Desfazer (desinstalar)".
5. **Limpeza**: em Otimizar, confira as pastas e o total → **Limpar
   temporários agora** → confirme → veja o **antes/depois** e o
   espaço liberado; a Recuperação mostra a limpeza como histórico
   (sem botão de desfazer, como o aviso promete).
6. **Atualização**: em Configurações → "Verificar atualização". Com
   a v1.1 publicada como release de tag, quem estiver numa versão
   anterior vê a novidade; na própria v1.1, o aviso é "Você está na
   versão mais recente".

## Decisões e limitações

- A sombra do cartão é simulada com borda forte + faixa inferior
  (Tkinter não tem sombra nativa) — definição sem dependência nova.
- Instalar/desinstalar exige Windows + winget (App Installer);
  noutros sistemas a tela explica o motivo e não finge executar.
- A limpeza não remove pastas vazias nem toca na Lixeira; cache de
  navegadores e relatórios de erro ficaram fora do escopo seguro
  desta etapa.
- Ponto de restauração antes de instalar continua planejado (a
  Recuperação diz isso na tela); o desfazer da instalação é o
  `winget uninstall` do próprio programa.
