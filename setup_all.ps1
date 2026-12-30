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

    # Pre-check git
    $gitCmd = Get-Command git -ErrorAction SilentlyContinue
    if (-not $gitCmd) {
        Write-Host "[ERROR] Git is required to clone antigravity-add-model. Install Git from https://git-scm.com/ and re-run." -ForegroundColor Red
        exit 1
    }
    Write-Host "[OK] Git found: $($gitCmd.Source)" -ForegroundColor Green

    # Pre-check Node.js >= 22.12.0
    $nodeCmd = Get-Command node -ErrorAction SilentlyContinue
    if (-not $nodeCmd) {
        Write-Host "[ERROR] Node.js >= 22.12.0 is required. Install it from https://nodejs.org/ and re-run." -ForegroundColor Red
        exit 1
    }
    $nodeVerRaw = (& $nodeCmd.Source --version).Trim().TrimStart('v')
    $nodeVer = $null
    try {
        $nodeVer = [Version]$nodeVerRaw
    } catch {
        Write-Host "[WARN] Could not parse Node.js version '$nodeVerRaw'; continuing anyway." -ForegroundColor Yellow
    }
    if ($nodeVer -and $nodeVer -lt [Version]"22.12.0") {
        Write-Host "[ERROR] Node.js >= 22.12.0 is required (found v$nodeVerRaw). Upgrade Node.js and re-run." -ForegroundColor Red
        exit 1
    }
    Write-Host "[OK] Node.js found: v$nodeVerRaw" -ForegroundColor Green

    # Pre-check npm
    $npmCmd = Get-Command npm -ErrorAction SilentlyContinue
    if (-not $npmCmd) {
        Write-Host "[ERROR] npm is required to build antigravity-add-model. Ensure npm is on PATH and re-run." -ForegroundColor Red
        exit 1
    }
    Write-Host "[OK] npm found: $($npmCmd.Source)" -ForegroundColor Green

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
        Write-Host "Note: Supports the standalone Electron Antigravity app only (not the VS Code-based IDE)." -ForegroundColor Yellow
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
