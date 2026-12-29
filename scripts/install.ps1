# Copies the agents to the user folder so they work in every project.
# A different agent with the same name is kept as .bak.
param([string]$Target = (Join-Path $env:USERPROFILE '.claude\agents'))
$ErrorActionPreference = 'Stop'

$source = Join-Path (Split-Path -Parent $PSScriptRoot) '.claude\agents'
New-Item -ItemType Directory -Force -Path $Target | Out-Null

foreach ($file in Get-ChildItem -LiteralPath $source -Filter *.md) {
    $dest = Join-Path $Target $file.Name
    if (Test-Path -LiteralPath $dest) {
        if ((Get-FileHash -LiteralPath $dest).Hash -eq (Get-FileHash -LiteralPath $file.FullName).Hash) {
            Write-Output "same      $($file.Name)"
            continue
        }
        $backup = "$dest.$(Get-Date -Format yyyyMMdd-HHmmss-fff).bak"
        Copy-Item -LiteralPath $dest -Destination $backup
        Write-Output "backup    $backup"
    }
    Copy-Item -LiteralPath $file.FullName -Destination $dest -Force
    Write-Output "installed $($file.Name)"
}
