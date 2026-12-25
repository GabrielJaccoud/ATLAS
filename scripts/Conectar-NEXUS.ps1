# Run on the Windows 11 computer where Ollama and Qdrant are installed.
# No firewall changes, remote ports, installation or model downloads by default.
param(
    [string]$Database = "nexus-meta.sqlite3",
    [string]$Model = "embeddinggemma",
    [switch]$StartOllama,
    [switch]$StartQdrantContainer,
    [string]$QdrantContainer = "qdrant",
    [switch]$PullEmbedding,
    [switch]$Sync
)
$ErrorActionPreference = "Stop"
if ($Model -notmatch "^[A-Za-z0-9][A-Za-z0-9_.:/-]*$" -or $Model -match "cloud") { throw "Modelo local invalido." }
$root = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $root
if (-not (Test-Path -LiteralPath "atlas/worlds/nexus_local.py")) {
    throw "Execute este arquivo a partir do repositorio ATLAS (ramificacao NEXUS)."
}
function Test-Endpoint([string]$uri) {
    try { $null = Invoke-RestMethod -Uri $uri -TimeoutSec 3; return $true } catch { return $false }
}
$ollamaUrl = "http://127.0.0.1:11434/api/tags"
$qdrantUrl = "http://127.0.0.1:6333/collections"
$ollamaExe = Get-Command ollama -ErrorAction SilentlyContinue
if ($StartOllama -and -not (Test-Endpoint $ollamaUrl)) {
    if (-not $ollamaExe) { throw "Ollama nao encontrado no PATH. Abra o aplicativo instalado." }
    $env:OLLAMA_HOST = "127.0.0.1:11434"
    Start-Process -FilePath $ollamaExe.Source -ArgumentList "serve" -WindowStyle Minimized
}
if ($StartQdrantContainer -and -not (Test-Endpoint $qdrantUrl)) {
    $docker = Get-Command docker -ErrorAction SilentlyContinue
    if (-not $docker) { throw "Docker nao encontrado; inicie o Qdrant instalado manualmente." }
    $json = & $docker.Source inspect $QdrantContainer
    if ($LASTEXITCODE -ne 0) { throw "Container Qdrant existente nao encontrado." }
    $details = (($json -join [Environment]::NewLine) | ConvertFrom-Json)[0]
    if ($details.HostConfig.NetworkMode -eq "host") { throw "Container em rede host. Nao iniciado." }
    $ports = $details.HostConfig.PortBindings
    if (-not $ports) { throw "Container sem portas publicadas. Nao iniciado." }
    $safe = $false
    foreach ($property in $ports.PSObject.Properties) {
        foreach ($binding in $property.Value) {
            if ($binding.HostIp -notin @("127.0.0.1","::1")) {
                throw "Container publica porta fora de loopback. Nao iniciado."
            }
            if ($property.Name -eq "6333/tcp" -and $binding.HostPort -eq "6333") { $safe = $true }
        }
    }
    if (-not $safe) { throw "Container sem a porta 6333 local esperada. Nao iniciado." }
    & $docker.Source start $QdrantContainer
    if ($LASTEXITCODE -ne 0) { throw "Falha ao iniciar container Qdrant." }
}
if ($StartOllama -or $StartQdrantContainer) {
    for ($i=0; $i -lt 15; $i++) {
        if ((Test-Endpoint $ollamaUrl) -and (Test-Endpoint $qdrantUrl)) { break }
        Start-Sleep -Seconds 2
    }
}
if ($PullEmbedding) {
    if (-not $ollamaExe) { throw "Ollama nao encontrado no PATH." }
    if ($Model -match "cloud") { throw "Modelo remoto nao permitido." }
    if (-not (Test-Endpoint $ollamaUrl)) { throw "Inicie o Ollama antes de baixar o modelo." }
    # Explicit user opt-in; downloads a local embedding model only.
    $env:OLLAMA_HOST = "127.0.0.1:11434"
    & $ollamaExe.Source pull $Model
    if ($LASTEXITCODE -ne 0) { throw "Falha ao baixar o modelo." }
}
$py = Get-Command py -ErrorAction SilentlyContinue
if ($py) {
    $exe = $py.Source
    $prefix = @("-3")
} else {
    $python = Get-Command python -ErrorAction SilentlyContinue
    if (-not $python) { throw "Python 3.12+ nao encontrado." }
    $exe = $python.Source
    $prefix = @()
}
$mode = if ($Sync) { "--sync" } else { "--health" }
& $exe @prefix -m atlas.worlds.nexus_local --db $Database --model $Model $mode
exit $LASTEXITCODE
