# Otimizador de PC do Marcão — pontapé inicial

Pronto pra quando você chegar em casa, instalar o Price no PCzão bala e a gente meter ficha.

## Ideia central
Um otimizador **seguro e reversível**: nada de apagar coisa no escuro. Cada ajuste mostra o que faz, cria ponto de restauração/backup antes e tem botão de desfazer.

## MVP (primeira versão)
1. **Diagnóstico** — CPU, GPU, RAM, SSD, Windows, drivers, temperatura e processos pesados na inicialização.
2. **Latência pra jogo** — plano de energia alto desempenho, modo jogo, aceleração de GPU, mouse sem aceleração, rede (DNS e ajustes seguros), desativar overlay desnecessário.
3. **Debloat leve** — listar apps pré-instalados e serviços opcionais, você escolhe o que sai; nada removido sem confirmação.
4. **Inicialização** — mostrar o que abre com o Windows e o impacto de cada item.
5. **Limpeza** — temporários, cache e lixeira, com tamanho antes/depois.
6. **Desfazer** — restaurar qualquer ajuste feito pelo app.

## Regras que a gente não quebra
- Ponto de restauração antes de qualquer mudança séria.
- Sem “tweak milagroso” de registro sem prova e sem volta.
- Sem desativar segurança (Defender, firewall, atualizações) por padrão.
- Cada tela explica em português simples o ganho esperado e o risco.

## Caminho no GitHub
- Repositório próprio pro projeto, com README, lista de tarefas e versões.
- Começar simples (PowerShell + interface leve), testar no seu PC, medir antes/depois em jogo (FPS, frametime e ping) e só depois deixar bonito.

## Quando você chegar
1. Instala/abre o Price no PC de casa.
2. A gente roda o diagnóstico da máquina.
3. Você me conta o que seu app antigo fazia e o que quer manter.
4. Montamos a primeira versão juntos e testamos na live/jogo.
