# Copies the agents and skills to the user folder so they work in every project.
# A different agent with the same name is kept as .bak.
# A different skill with the same name is moved to skills-backup, outside the
# skills folder, so Claude Code does not load the old copy.
param(
    [string]$Target = (Join-Path $env:USERPROFILE '.claude\agents'),
    [string]$SkillsTarget = (Join-Path $env:USERPROFILE '.claude\skills')
)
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

function Get-FolderPrint([string]$Folder) {
    $root = (Resolve-Path -LiteralPath $Folder).ProviderPath
    $lines = Get-ChildItem -LiteralPath $root -Recurse -File -Force | ForEach-Object {
        $_.FullName.Substring($root.Length) + ' ' + (Get-FileHash -LiteralPath $_.FullName).Hash
    }
    return (@($lines) | Sort-Object) -join '|'
}

$skillsSource = Join-Path (Split-Path -Parent $PSScriptRoot) '.claude\skills'
if (Test-Path -LiteralPath $skillsSource) {
    New-Item -ItemType Directory -Force -Path $SkillsTarget | Out-Null
    foreach ($skill in Get-ChildItem -LiteralPath $skillsSource -Directory) {
        $dest = Join-Path $SkillsTarget $skill.Name
        if (Test-Path -LiteralPath $dest) {
            if ((Get-FolderPrint $dest) -eq (Get-FolderPrint $skill.FullName)) {
                Write-Output "same      skill $($skill.Name)"
                continue
            }
            $backupRoot = Join-Path (Split-Path -Parent $SkillsTarget) 'skills-backup'
            New-Item -ItemType Directory -Force -Path $backupRoot | Out-Null
            $backup = Join-Path $backupRoot "$($skill.Name).$(Get-Date -Format yyyyMMdd-HHmmss-fff)"
            Move-Item -LiteralPath $dest -Destination $backup
            Write-Output "backup    $backup"
        }
        Copy-Item -LiteralPath $skill.FullName -Destination $dest -Recurse
        Write-Output "installed skill $($skill.Name)"
    }
}
