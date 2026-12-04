<#
.SYNOPSIS
    Installs all skills located in +skills to .agents/skills/ (or specified destination).
.PARAMETER Target
    Destination directory (default: .agents/skills)
.PARAMETER DryRun
    Preview changes without copying
#>
param(
    [string]$Target = ".agents/skills",
    [switch]$DryRun
)

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$repoRoot = Split-Path -Parent (Split-Path -Parent $scriptDir)
$pythonScript = Join-Path $scriptDir "install-skills.py"

$argsList = @($pythonScript, "--target", $Target)
if ($DryRun) {
    $argsList += "--dry-run"
}

python @argsList
