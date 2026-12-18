# Release e atualização — Mira Certa Hub

## Como funciona para o usuário

1. A gente faz a mudança no GitHub e publica uma release nova.
2. No programa, o botão **Verificar atualização** lê o manifesto
   público da release (versão, link de download e SHA-256).
3. Se houver versão nova, o programa mostra a novidade e pergunta.
4. Só após a confirmação ele baixa, confere o SHA-256 e pergunta de
   novo antes de abrir o instalador/atualizador.

Nada de atualização silenciosa como padrão e nenhum token dentro do
programa. Repositório privado exige autenticação para baixar, então
o canal para o público é **release pública** ou servidor próprio da
Mira Certa servindo manifesto + executável por HTTPS.

## Gerar o executável

Local, no Windows:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\build-windows.ps1
```

Gera `dist\MiraCertaHub.exe` (modo janela, ícone do Teczinho) e
imprime tamanho e SHA-256. PyInstaller e Pillow vêm só do PyPI
oficial, num ambiente virtual local de build.

Automático: o workflow `.github/workflows/release-windows.yml`
roda os testes, empacota numa máquina Windows do GitHub Actions e
publica o `.exe` + `update-manifest.json` como artefato; em tag
`v*` (ex.: `v0.9.0`) anexa os dois na release da tag.

## Manifesto de atualização

Exemplo em `update-manifest.example.json`:

```json
{
  "version": "0.9.0",
  "download_url": "https://exemplo-publico/MiraCertaHub.exe",
  "sha256": "<sha256 do arquivo>",
  "notes": "O que mudou nesta versão",
  "published_at": "2026-12-17"
}
```

Para ligar o canal, publique o manifesto por HTTPS público e
configure a URL em `URL_MANIFESTO_PADRAO` (`app/updater.py`), na
variável de ambiente `MIRA_CERTA_UPDATE_MANIFEST_URL` ou em
`~/.mira-certa-hub/update.json`. Sem canal configurado, o botão
avisa com honestidade que ainda não foi publicado.

## Assinatura digital (próximo passo de confiança)

Executável novo sem assinatura pode gerar alerta do SmartScreen e
desconfiança de antivírus — não desative proteção nem crie exceção
para contornar. O caminho certo é certificado de assinatura de
código em nome da Mira Certa, guardado fora do repositório, e
assinar o `.exe` no build antes de calcular o SHA-256 do manifesto.
