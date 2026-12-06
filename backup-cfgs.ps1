# Backup das CFGs do CyberShoke sem instalar nada (usa o PowerShell que ja vem no Windows).
# Salva uma pasta "backup-cfgs-AAAA-MM-DD" ao lado deste arquivo, com um arquivo por jogador (Nome_SteamID).
$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$dados = 'https://raw.githubusercontent.com/aksunix/mira-e-viewmodel2/main/data/pro-settings.json'
$base  = 'https://cybershoke.net/api/api/v1/user/download/cfg/'
$pasta = Join-Path $PSScriptRoot ('backup-cfgs-' + (Get-Date -Format 'yyyy-MM-dd'))
New-Item -ItemType Directory -Force -Path $pasta | Out-Null

Write-Host 'Baixando a lista de jogadores...'
$json = (Invoke-WebRequest -UseBasicParsing $dados).Content | ConvertFrom-Json
$jogadores = @($json.players.PSObject.Properties | Where-Object { $_.Name -match '^\d{17}$' })
Write-Host ($jogadores.Count.ToString() + ' jogadores. Isso leva uns 35 minutos; pode deixar rodando.')

$ok = 0; $sem = 0; $erro = 0; $i = 0; $seguidos = 0
foreach ($p in $jogadores) {
    $i++
    $sid = $p.Name
    $nome = ($p.Value.name -replace '[^\w\-\.]', '_')
    if (-not $nome) { $nome = 'jogador' }
    Start-Sleep -Seconds 2
    try {
        $r = Invoke-WebRequest -UseBasicParsing -Uri ($base + $sid) -UserAgent 'pokedex-cfg-backup/1.0 (backup pessoal)'
        $ext = '.cfg'
        $cd = [string]$r.Headers['Content-Disposition']
        if ($cd -match 'filename\*?=(?:UTF-8'')?"?[^";]*(\.[A-Za-z0-9]{1,5})"?') { $ext = $Matches[1].ToLower() }
        [IO.File]::WriteAllBytes((Join-Path $pasta ($nome + '_' + $sid + $ext)), $r.RawContentStream.ToArray())
        $ok++; $seguidos = 0
    } catch {
        $code = 0
        if ($_.Exception.Response) { $code = [int]$_.Exception.Response.StatusCode }
        if ($code -eq 429) { Write-Host 'Muitas requisicoes (429). Parando; o que ja foi baixado fica salvo.'; break }
        if ($code -eq 403 -or $code -eq 404) { $sem++; $seguidos++; if ($seguidos -ge 25) { Write-Host '25 recusas seguidas: o site parece estar bloqueando. Parando.'; break } } else { $erro++; Write-Host ("Erro em " + $nome + ": " + $_.Exception.Message) }
    }
    if ($i % 50 -eq 0) { Write-Host "$i de $($jogadores.Count)..." }
}
Write-Host "Pronto. Baixadas: $ok | sem CFG: $sem | erros: $erro"
Write-Host "Pasta: $pasta"
