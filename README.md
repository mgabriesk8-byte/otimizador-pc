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

## Como rodar o Mira Certa Hub (v0.1, somente leitura)

Requer Python 3.10+ e nenhuma dependência externa. Na pasta do projeto:

```bash
python -m app saude          # nota de saúde e itens de atenção
python -m app meu-pc         # resumo do hardware, sem dados pessoais
python -m app rota           # Rota do Jogo: ping/jitter/perda (alvos configuráveis)
python -m app inicializacao  # itens que abrem com o sistema
python -m app desfazer       # Central Desfazer
python -m app sobre          # Mira Certa Tech e links oficiais
python -m app gui            # interface gráfica (Tkinter, grafite/roxo/amarelo)
python -m unittest discover -s tests   # testes automatizados
```

Nesta versão **nada é aplicado**: analisar → mostrar → confirmar → aplicar
é a regra, e a etapa de aplicar entra depois, ajuste a ajuste, sempre com
valor original guardado na Central Desfazer.

## Como rodar o diagnóstico (somente leitura)

1. Baixe `scripts/diagnostico-somente-leitura.ps1`.
2. Clique com o botão direito no arquivo → **Executar com o PowerShell**.
3. O relatório é salvo na Área de Trabalho como `diagnostico-pczao.txt`.

O script **não altera nenhuma configuração** — só lê informações da máquina.

## Status

**v0.1 funcional (somente leitura)**: nota de saúde, Meu PC, Rota do Jogo
fase 1, Inicialização, Central Desfazer (registro) e interface Tkinter,
com testes automatizados. Próximos passos: rodar no PC alvo, leitura de
segurança/energia/Modo Jogo no Windows e primeiro ajuste reversível
(confirmar → aplicar → desfazer) medindo antes/depois.
