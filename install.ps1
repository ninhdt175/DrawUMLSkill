<#
.SYNOPSIS
  Install DrawUMLSkill (draw-uml-visual-paradigm) for AI coding agents & IDEs on Windows.

.EXAMPLE
  .\install.ps1 -Target all
  .\install.ps1 -Target claude
  .\install.ps1 -Target antigravity -DryRun
#>
[CmdletBinding()]
param(
    [ValidateSet("all", "claude", "codex", "antigravity", "gemini", "cursor", "windsurf", "copilot", "agents")]
    [string]$Target = "all",
    [switch]$DryRun,
    [string]$HomeRoot = $HOME
)

$ErrorActionPreference = "Stop"

$SkillName = "draw-uml-visual-paradigm"
$SourceDir = Join-Path $PSScriptRoot "skills\$SkillName"

if (-not (Test-Path (Join-Path $SourceDir "SKILL.md"))) {
    throw "Skill source not found at: $SourceDir"
}

$TargetMap = @{
    claude      = @(".claude\skills\$SkillName")
    codex       = @(".codex\skills\$SkillName", ".agents\skills\$SkillName")
    antigravity = @(".gemini\config\skills\$SkillName")
    gemini      = @(".gemini\skills\$SkillName")
    cursor      = @(".cursor\skills\$SkillName")
    windsurf    = @(".codeium\windsurf\skills\$SkillName")
    copilot     = @(".copilot\skills\$SkillName")
    agents      = @(".agents\skills\$SkillName")
}

$SelectedKeys = if ($Target -eq "all") {
    @("claude", "codex", "antigravity", "gemini", "cursor", "windsurf", "copilot")
} else {
    @($Target)
}

$Destinations = New-Object System.Collections.Generic.List[string]
foreach ($k in $SelectedKeys) {
    foreach ($rel in $TargetMap[$k]) {
        $full = Join-Path $HomeRoot $rel
        if (-not $Destinations.Contains($full)) {
            $Destinations.Add($full)
        }
    }
}

foreach ($dest in $Destinations) {
    if ($DryRun) {
        Write-Host "[DRY-RUN] Would install $SkillName -> $dest"
        continue
    }
    $parent = Split-Path -Parent $dest
    if (-not (Test-Path $parent)) {
        New-Item -ItemType Directory -Path $parent -Force | Out-Null
    }
    if (Test-Path $dest) {
        Remove-Item -Path $dest -Recurse -Force
    }
    Copy-Item -Path $SourceDir -Destination $dest -Recurse -Force
    Write-Host "[INSTALLED] $dest"
}

if (-not $DryRun) {
    Write-Host ""
    Write-Host "Done. Ensure Pillow is installed in Python: pip install pillow"
}
