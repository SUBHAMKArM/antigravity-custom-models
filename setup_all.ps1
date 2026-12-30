# One-Script Setup: Antigravity Custom Models (MCP + Optional Native Dropdown Patch)
# Zero secrets or API keys included. Runs safely on Windows PowerShell 5.1+.

param(
    [switch]$WithDropdownPatch
)

$ErrorActionPreference = "Stop"
$RepoDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ParentDir = Split-Path -Parent $RepoDir

Write-Host "=== Antigravity Custom Models — All-in-One Setup ===" -ForegroundColor Cyan

# Step 1: Run MCP + safe .env/template setup
$setupPs1 = Join-Path $RepoDir "setup.ps1"
if (Test-Path $setupPs1) {
    powershell -ExecutionPolicy Bypass -File $setupPs1
} else {
    Write-Host "[ERROR] setup.ps1 not found in $RepoDir" -ForegroundColor Red
    exit 1
}

# Step 2 (Optional): Install native dropdown patch from SUBHAMKArM/antigravity-add-model
if (-not $WithDropdownPatch) {
    $ans = Read-Host "Install native Model Selection dropdown patch too? (y/N)"
    if ($ans -match '^(y|yes)$') {
        $WithDropdownPatch = $true
    }
}

if ($WithDropdownPatch) {
    Write-Host ""
    Write-Host "=== Step 2: Setting up Model Selection Dropdown Patch ===" -ForegroundColor Cyan
    $PatchDir = Join-Path $ParentDir "antigravity-add-model"
    if (-not (Test-Path $PatchDir)) {
        git clone https://github.com/SUBHAMKArM/antigravity-add-model.git $PatchDir
    } else {
        Write-Host "[OK] antigravity-add-model folder already exists at $PatchDir" -ForegroundColor Green
    }

    Push-Location $PatchDir
    try {
        npm ci --ignore-scripts
        npm run build
        node scripts/deploy.mjs --check
        Write-Host ""
        Write-Host "Close Antigravity completely before deploying." -ForegroundColor Yellow
        $deployNow = Read-Host "Is Antigravity closed now? Run deploy.mjs? (y/N)"
        if ($deployNow -match '^(y|yes)$') {
            node scripts/deploy.mjs
        } else {
            Write-Host "Skipped deploy. Later run: cd `"$PatchDir`" ; node scripts/deploy.mjs" -ForegroundColor Yellow
        }
    } finally {
        Pop-Location
    }
}

Write-Host ""
Write-Host "=== Done! Next: Paste Step 2 Prompt from README.md into Antigravity ===" -ForegroundColor Green
