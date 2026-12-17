# Otimizador do Marcao - Diagnostico SOMENTE LEITURA
# Nao altera configuracao nenhuma. So le informacoes da maquina
# e salva um relatorio em texto na Area de Trabalho.
# Como rodar: clique com o botao direito > Executar com o PowerShell

$ErrorActionPreference = "SilentlyContinue"
$relatorio = Join-Path ([Environment]::GetFolderPath("Desktop")) "diagnostico-pczao.txt"
$linhas = New-Object System.Collections.Generic.List[string]

function Add-Linha($texto) { $linhas.Add($texto) }
function Add-Secao($titulo) { Add-Linha ""; Add-Linha "===== $titulo =====" }

Add-Linha "DIAGNOSTICO DO PCZAO - $(Get-Date -Format 'dd/MM/yyyy HH:mm')"
Add-Linha "Somente leitura: nenhuma configuracao foi alterada."

Add-Secao "Windows"
$os = Get-CimInstance Win32_OperatingSystem
Add-Linha "$($os.Caption) - build $($os.BuildNumber)"
Add-Linha "Ultima inicializacao: $($os.LastBootUpTime)"

Add-Secao "Processador"
$cpu = Get-CimInstance Win32_Processor | Select-Object -First 1
Add-Linha "$($cpu.Name) - $($cpu.NumberOfCores) nucleos / $($cpu.NumberOfLogicalProcessors) threads"

Add-Secao "Memoria RAM"
$ramTotal = [math]::Round($os.TotalVisibleMemorySize / 1MB, 1)
$ramLivre = [math]::Round($os.FreePhysicalMemory / 1MB, 1)
Add-Linha "Total: $ramTotal GB | Livre agora: $ramLivre GB"
Get-CimInstance Win32_PhysicalMemory | ForEach-Object {
  Add-Linha "Pente: $([math]::Round($_.Capacity / 1GB)) GB @ $($_.Speed) MHz ($($_.Manufacturer))"
}

Add-Secao "Placa de video"
Get-CimInstance Win32_VideoController | ForEach-Object {
  Add-Linha "$($_.Name) - driver $($_.DriverVersion)"
}

Add-Secao "Discos"
Get-CimInstance Win32_LogicalDisk -Filter "DriveType=3" | ForEach-Object {
  Add-Linha "$($_.DeviceID) $([math]::Round($_.Size / 1GB)) GB total, $([math]::Round($_.FreeSpace / 1GB)) GB livres"
}

Add-Secao "Plano de energia ativo"
Add-Linha ((powercfg /getactivescheme) -join " ")

Add-Secao "Modo Jogo e aceleracao de GPU (leitura do registro)"
$gameMode = (Get-ItemProperty "HKCU:\Software\Microsoft\GameBar" -Name AllowAutoGameMode).AllowAutoGameMode
Add-Linha "Modo Jogo automatico: $gameMode (1 = ligado, 0 = desligado, vazio = padrao do Windows)"
$hags = (Get-ItemProperty "HKLM:\SYSTEM\CurrentControlSet\Control\GraphicsDrivers" -Name HwSchMode).HwSchMode
Add-Linha "Agendamento de GPU por hardware (HAGS): $hags (2 = ligado, 1 = desligado, vazio = padrao)"

Add-Secao "Programas que abrem com o Windows"
Get-CimInstance Win32_StartupCommand | ForEach-Object {
  Add-Linha "- $($_.Name)"
}

Add-Secao "Rede - ping medio (4 pacotes)"
foreach ($alvo in @("1.1.1.1", "8.8.8.8")) {
  $ping = Test-Connection $alvo -Count 4
  if ($ping) {
    $media = [math]::Round(($ping | Measure-Object ResponseTime -Average).Average, 1)
    Add-Linha "$alvo : $media ms de media"
  } else {
    Add-Linha "$alvo : sem resposta"
  }
}

Add-Secao "Processos usando mais memoria agora"
Get-Process | Sort-Object WorkingSet64 -Descending | Select-Object -First 10 | ForEach-Object {
  Add-Linha "$($_.ProcessName): $([math]::Round($_.WorkingSet64 / 1MB)) MB"
}

$linhas | Out-File -FilePath $relatorio -Encoding utf8
Write-Host ""
Write-Host "Pronto, guerreiro! Relatorio salvo em:"
Write-Host $relatorio
Write-Host "Nenhuma configuracao foi alterada - foi so leitura."
Write-Host ""
Read-Host "Aperte Enter para fechar"
