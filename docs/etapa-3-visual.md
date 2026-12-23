# Etapa 3 (v1.2) — Visual definido de verdade: menu roxo profundo, sombra em camadas, cores saturadas

Entregue em 23/12/2026, a partir do feedback do Marcos ao testar a
v1.1: **"em relação a definição e cores não mudou nada"**. A Etapa 2
só tinha engrossado a borda do cartão e saturado o azul — o conjunto
continuou lavado (fundo lilás, menu clarinho, cartão branco sobre
fundo quase branco). A Etapa 3 é **só apresentação**: nenhuma
função, fluxo, texto de conteúdo ou trava de segurança mudou; a
fluidez da Etapa 2 (threads/`em_segundo_plano`) está intacta.
Referência de *nível de definição/contraste* apenas — visual,
paleta e componentes são próprios da Mira Certa (roxo + Teczinho),
nada copiado do programa de referência. Pedido do Marcos: "deixa
liso e bonito".

## 1. Menu lateral em roxo profundo

- Fundo sólido em **roxo profundo saturado `#4c1d95`** (antes:
  lilás claro `#ddcdfc` com texto roxo escuro).
- **Faixa em degradê vertical** atrás do Teczinho e do nome do app:
  de **`#6d28d9`** (topo) a **`#4c1d95`** (base), PNG gerado em
  código (`degrade_vertical_png_b64`, uma cor por linha, sem
  dependência). O degradê fica só na faixa do topo porque os itens
  do menu são quadros opacos — um degradê de altura inteira ficaria
  escondido atrás deles (limitação registrada no item 5).
- Texto do menu em **branco `#ffffff`**; subtítulo do topo e versão
  no rodapé em **lilás claro `#d6c8fa`** (nova chave `MENU_MUTED`) —
  o cinza-roxo antigo (`MUTED`) sumia sobre o roxo escuro.
- **Item ativo em pill branca** (`MENU_ATIVO #ffffff`) com ícone e
  texto em azul de ação `#1d4ed8` em negrito + barrinha lateral
  azul: é o elemento de maior contraste da tela, a seção atual se
  lê de relance. Item sob o mouse: roxo um tom acima
  (`MENU_HOVER #5b21b6`). Ícones em repouso em lilás claro
  `#c4b5fd`, bem visíveis sobre o roxo profundo.

## 2. Cartões que saltam: sombra em camadas

- Área de conteúdo em **quase branco `#f6f4fc`** (antes `#ece5fa`);
  cartões continuam brancos `#ffffff`.
- A "sombra" da Etapa 2 era uma faixa *dentro* do cartão. Agora o
  cartão tem **moldura de verdade** (`cartao()` monta 4 quadros):
  1. moldura externa na cor do fundo do pai (invisível);
  2. camada de sombra **suave `#e0d7f7`**, deslocada **2px** à
     direita e 2px embaixo;
  3. camada de sombra **firme `#c3b2e8`**, deslocada mais **3px**
     à direita e **4px** embaixo (total: 5px/6px);
  4. o cartão branco com **borda fina de 1px `#9a7fd0`** por cima.
- Resultado: o cartão se separa do fundo por sombra em dois tons +
  contorno, sem depender de cor de fundo parecida com a dele.
- Quem usa o cartão continua tratando ele como um quadro só: a
  classe `_Cartao` redireciona `pack`/`grid` para a moldura.
  **O `destroy` NÃO é redirecionado** — ver o bug no item 5.

## 3. Paleta completa do tema claro (valores exatos)

| Chave | Valor | Uso |
|---|---|---|
| `FUNDO` | `#f6f4fc` | fundo da área de conteúdo |
| `MENU` | `#4c1d95` | menu lateral (roxo profundo) |
| `MENU_TOPO` | `#6d28d9` | início do degradê do topo do menu |
| `MENU_MUTED` | `#d6c8fa` | textos secundários sobre o menu |
| `MENU_ATIVO` | `#ffffff` | pill do item ativo |
| `MENU_HOVER` | `#5b21b6` | item do menu sob o mouse |
| `ICONE_MENU` | `#c4b5fd` | ícones do menu em repouso |
| `ICONE_ATIVO` | `#1d4ed8` | ícone/texto/barrinha do item ativo |
| `CARTAO` | `#ffffff` | fundo dos cartões |
| `BORDA` | `#9a7fd0` | borda fina dos cartões e contornos |
| `SOMBRA` | `#c3b2e8` | camada firme da sombra do cartão |
| `SOMBRA_SUAVE` | `#e0d7f7` | camada suave da sombra do cartão |
| `TEXTO` | `#1c1130` | texto principal (quase preto arroxeado) |
| `TEXTO_MENU` | `#ffffff` | texto principal do menu |
| `MUTED` | `#51436e` | texto secundário sobre claro (cinza-azulado legível) |
| `DESTAQUE` | `#2b1650` | títulos e números em destaque |
| `TRILHA` | `#d3c6f3` | trilho das mini barras de progresso |
| `ROXO_BOTAO` | `#7c3aed` | botões de link do card Mira Certa (roxo saturado, texto branco) |
| `CABECALHO` | `#ffffff` | compatibilidade (chave mantida) |
| `CAB_TEXTO` | `#2b1650` | compatibilidade (chave mantida) |

Cores de ação (fora do dict de temas, inalteradas da Etapa 2):
azul primário `#1d4ed8` → fim do degradê `#0284c7` nos botões
`botao_degrade` (Analisar PC, Teczinho indica, Instalar, Limpar,
Verificar atualização, Copiar/Salvar relatório), com texto branco
em negrito. Medidor de saúde com o mesmo azul forte (âmbar
`#d97706`/`#f59e0b` e vermelho `#dc2626`/`#f43f5e` nas faixas
baixas, como na Etapa 2).

Tipografia: título da seção **21 → 24pt** em negrito, subtítulo
11 → 12pt, títulos internos dos cartões de texto 13 → 14pt;
números grandes (nota 44pt, valores dos cartões 17pt) já eram
fortes e ficaram. Selo **"desconhecido"** escureceu de `#b8a9d9`
para **`#8a74c4`** (`cor_estado` em `app/dashboard.py`): o selo
leva texto branco e o lilás antigo lavava a leitura. As demais
cores de estado não mudaram (a padrão de estado não reconhecido
continua `#b8a9d9`, fixada em teste).

## 4. Card Mira Certa do rodapé — texto sem truncar

Correção do corte visto na v1.1 ("ifertas de tecnologia, sem
err..."):

- O **slogan ganhou `wraplength=180`**: quebra em duas linhas
  ("Ofertas de tecnologia, sem / erro.") em vez de vazar do cartão.
- Botões de link com fonte **9pt negrito** e `padx=6` (antes 10pt,
  `padx=10`); o cartão usa quase toda a largura do menu
  (margens laterais 6px + 8px).
- O cartão agora é **claro sobre o menu escuro** (fundo branco,
  título escuro, botões em roxo saturado `#7c3aed` com texto
  branco) — inverteu o contraste e ganhou presença.
- Conferido por medição no smoke test (fonte substituta larga do
  Linux): botão "Instagram @miracertatech" com largura pedida
  **186px = largura disponível 186px** — cabe inteiro; na Segoe UI
  do Windows, mais estreita, a folga é maior.

## 5. Ajustes de layout (mínimos, só apresentação) e limitações

Ajustes de geometria/espaçamento — nenhum widget, fluxo ou texto
mudou:

1. **Quadro interno do menu: 204 → 216px** de largura (a forma
   roxa atrás é a mesma), para o card do rodapé caber sem truncar.
2. **Barra lateral compactada na vertical**: faixa do topo
   198 → 178px de altura, linhas do menu com `pady` 7 → 4, e
   respiros do rodapé reduzidos. A barra inteira pedia **869px**
   de altura e passou a pedir **761px**.
3. **Janela padrão: 1120x720 → 1120x800** (mínimo continua
   920x600). Motivo: na altura antiga, o fim da barra lateral —
   incluindo o botão "Verificar atualização" — ficava fora da
   tela (corte herdado das etapas anteriores, ~140px; com a
   compactação cairia para ~41px, e na nova altura padrão sobram
   ~19px). Em janelas mais baixas que ~780px o botão final pode
   cortar de novo; maximizar resolve, como antes.

Limitações do Tkinter encontradas/confirmadas:

- **Sem sombra com desfoque**: a sombra é simulada por camadas
  sólidas deslocadas (item 2) — é o melhor efeito sem dependência
  externa, mas não é um blur de sistema operacional.
- **Sem degradê em quadro comum**: degradê só via imagem gerada
  (topo do menu e botões) ou canvas; por isso o menu é roxo sólido
  com degradê apenas na faixa do topo.
- **Bug real pego pelo smoke test**: a primeira versão do
  `_Cartao` redirecionava `destroy()` para a moldura; ao trocar de
  seção, a destruição do corpo chamava o cartão como filho da
  moldura, que chamava a moldura de volta — **recursão infinita**
  (RecursionError) que travaria a troca de seções no app real.
  Correção: `destroy` padrão (ancestral destrói o cartão como
  filho) + método `remover()` para o único cartão removido
  avulso (o "Analisando..." da aba Instalados). Os testes
  unitários não constroem a GUI — foi o smoke em Xvfb que pegou.

## 6. Tema escuro

Ajuste mínimo, como combinado: ganhou as três chaves novas
(`MENU_TOPO #2e1a52`, `MENU_MUTED #c2b2e2`, `SOMBRA_SUAVE
#100a1a`), a mesma sombra em camadas nos cartões (tons escuros
sobre o fundo `#17121f`) e o topo do menu com degradê sutil. O
restante da paleta escura é o da Etapa 2, funcional e coerente;
o foco do redesenho é o tema claro.

## 7. Testes

`python -m unittest discover -s tests` — **81 testes passando**
(76 da Etapa 2 + 5 novos):

- `tests/test_dashboard.py` — nova classe `TestVisualEtapa3`:
  menu claro em roxo profundo + pill branca, fundo quase branco e
  sombra em duas camadas distintas, chaves novas nos dois temas,
  PNG do degradê vertical válido (216x198, RGB opaco) e selo
  "desconhecido" em `#8a74c4`.
- Ajuste em teste antigo: `test_versao_11` → `test_versao_12`
  (`__version__` 1.1.0 → 1.2.0). Nenhum outro teste de cor mudou:
  `AZUL #1d4ed8`, `AZUL_CLARO #0284c7`, `CABECALHO` claro
  `#ffffff` e as cores de estado fixadas (`ok #2f7df6`,
  `problema #ff5a6e`, padrão `#b8a9d9`) são os mesmos.
- **Smoke test em Xvfb** (script de navegação real, fora da suíte):
  abre a GUI, clica nas **8 seções nos dois temas** (incluindo a
  troca de tema pelo botão de verdade e as abas de Programas e
  Meu PC), confere o rodapé (slogan em 2 linhas; botão do
  Instagram sem corte) e fecha sem **nenhuma exceção** de
  callback. Print do Início no tema claro conferido visualmente:
  menu profundo definido, pill branca no ativo, cartões saltando
  do fundo e rodapé completo na altura padrão da janela.

## 8. Como conferir no Windows

1. Rode `python -m app gui` (ou o executável da release v1.2).
2. **Menu**: lateral roxa profunda, degradê atrás do Teczinho,
   "Início" numa pill branca; passe o mouse nos itens (roxo mais
   claro) e troque de seção (a pill acompanha).
3. **Cartões**: brancos, com sombra roxa suave embaixo/à direita
   sobre o fundo quase branco — compare com a v1.1 lado a lado.
4. **Rodapé do menu**: card branco da Mira Certa Tech com o slogan
   inteiro em duas linhas, os três botões roxos completos
   ("Instagram @miracertatech" sem corte), a versão e o botão azul
   "Verificar atualização" — tudo visível sem rolar, na janela
   como ela abre.
5. **Funções idênticas**: Analisar PC, instalar o 7-Zip pela
   revisão, rodar a Limpeza e verificar atualização devem se
   comportar exatamente como na v1.1 — só a roupa mudou.
6. **Tema escuro**: Configurações → "Mudar para tema escuro" e
   volte; confira se nada quebrou de layout nos dois temas.
