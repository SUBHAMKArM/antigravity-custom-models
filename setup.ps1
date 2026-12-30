# One-command setup for Antigravity + Kilo Code AI Gateway MCP (Windows PowerShell)
# Does NOT contain or hardcode any API keys.

$ErrorActionPreference = "Stop"
$RepoDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$EnvFile = Join-Path $RepoDir ".env"
$EnvExample = Join-Path $RepoDir ".env.example"
$McpConfigPath = Join-Path $env:USERPROFILE ".gemini\config\mcp_config.json"
$CustomModelsPath = Join-Path $env:USERPROFILE ".gemini\antigravity\custom_models.json"
$CustomModelsExample = Join-Path $RepoDir "custom_models.example.json"

Write-Host "=== Antigravity + Kilo Code MCP Setup ===" -ForegroundColor Cyan

# 1. Check Python
$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) {
    Write-Host "Python 3 is required. Install Python from https://www.python.org/downloads/ and re-run." -ForegroundColor Red
    exit 1
}
Write-Host "[OK] Python found: $($py.Source)" -ForegroundColor Green

# 2. Create .env from .env.example if missing
if (-not (Test-Path $EnvFile)) {
    Copy-Item $EnvExample $EnvFile
    Write-Host "[CREATED] .env from .env.example -> Add your KILO_API_KEY inside .env" -ForegroundColor Yellow
} else {
    Write-Host "[OK] .env already exists (kept untouched)" -ForegroundColor Green
}

# 3. Register kilo-gateway in ~/.gemini/config/mcp_config.json (without secrets)
$McpDir = Split-Path -Parent $McpConfigPath
if (-not (Test-Path $McpDir)) { New-Item -ItemType Directory -Path $McpDir -Force | Out-Null }

$serverPy = Join-Path $RepoDir "server.py"
$pyPath = $py.Source
python -c "
import json, pathlib
cfg = pathlib.Path(r'$McpConfigPath')
data = json.loads(cfg.read_text(encoding='utf-8')) if cfg.exists() else {}
data.setdefault('mcpServers', {})['kilo-gateway'] = {
    'command': r'$pyPath',
    'args': [r'$serverPy']
}
cfg.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')
print('[OK] Registered kilo-gateway in', cfg)
"

# 4. Copy custom_models.example.json only if user doesn't already have custom_models.json
if (-not (Test-Path $CustomModelsPath)) {
    $cmDir = Split-Path -Parent $CustomModelsPath
    if (-not (Test-Path $cmDir)) { New-Item -ItemType Directory -Path $cmDir -Force | Out-Null }
    Copy-Item $CustomModelsExample $CustomModelsPath
    Write-Host "[CREATED] custom_models.json template -> Replace YOUR_*_API_KEY placeholders locally" -ForegroundColor Yellow
} else {
    Write-Host "[OK] custom_models.json already exists (kept untouched)" -ForegroundColor Green
}

Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "1. Open $EnvFile and paste your KILO_API_KEY (never commit .env!)."
Write-Host "2. (Optional) Check installed Ollama models: ollama list"
Write-Host "3. Restart Antigravity or refresh Settings -> MCP Servers."
