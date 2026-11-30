[CmdletBinding()]
param(
    [string]$BinaryPath,
    [string]$InputPath,
    [string]$OutputPath,
    [switch]$Watch
)

$ErrorActionPreference = 'Stop'
$tailwindVersion = '4.3.5'
$expectedSha256 = '2803583268c53f4713e89943e211081fddb186c0a4a7d07b5c342c6ae853ec95'

$root = Split-Path -Parent $PSScriptRoot
if (!$BinaryPath) { $BinaryPath = Join-Path $root '.tools/tailwindcss.exe' }
if (!$InputPath) { $InputPath = Join-Path $root 'assets/css/input.css' }
if (!$OutputPath) { $OutputPath = Join-Path $root 'static/css/app.css' }

if (!(Test-Path -LiteralPath $BinaryPath -PathType Leaf)) {
    throw "Install Tailwind $tailwindVersion Windows x64 in .tools/tailwindcss.exe."
}

$binary = (Resolve-Path -LiteralPath $BinaryPath).ProviderPath
$actualSha256 = (Get-FileHash -LiteralPath $binary -Algorithm SHA256).Hash
if ($actualSha256 -ne $expectedSha256) {
    throw "Tailwind $tailwindVersion SHA-256 mismatch."
}

$source = (Resolve-Path -LiteralPath $InputPath).ProviderPath
$output = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputPath)
[void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($output))
$cliArguments = @('-i', $source, '-o', $output)
if ($Watch) {
    $cliArguments += '--watch'
} else {
    $cliArguments += '--minify'
}

& $binary @cliArguments
if ($LASTEXITCODE -ne 0) {
    throw "Tailwind exited with code $LASTEXITCODE."
}
