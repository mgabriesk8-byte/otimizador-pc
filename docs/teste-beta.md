# Teste beta — Mira Certa Hub v0.3 (somente leitura)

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
