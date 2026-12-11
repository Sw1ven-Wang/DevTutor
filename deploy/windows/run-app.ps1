[CmdletBinding()]
param(
    [string]$Model = 'gpt-6.1-terra',
    [ValidateSet('auto', 'webview', 'app-window', 'browser')][string]$Mode = 'auto',
    [int]$Port = 0
)
$ErrorActionPreference = 'Stop'
$sourceDir = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$runtimeDir = Join-Path $sourceDir 'private\local-runtime'
$pythonExe = Join-Path $sourceDir '.venv\Scripts\python.exe'
$careerforgeExe = Join-Path $sourceDir '.venv\Scripts\careerforge.exe'

if (!(Test-Path -LiteralPath (Join-Path $runtimeDir 'client.json'))) {
    throw 'Initialize the local workspace first. Run careerforge init --development.'
}

$env:CAREERFORGE_MODE = 'development'
$env:CAREERFORGE_STATE_DIR = $runtimeDir
$env:CAREERFORGE_DATABASE_URL = 'sqlite+pysqlite:///' + ((Join-Path $runtimeDir 'development.db') -replace '\\', '/')
$env:CAREERFORGE_API_URL = 'http://127.0.0.1:8000'
$env:MODEL_NAME = $Model
$env:CAREERFORGE_MODEL_TIMEOUT = '300'
$env:CAREERFORGE_MODEL_STREAMING = '1'
$env:CAREERFORGE_ROLE_MODELS = '{}'
$env:PYTHONIOENCODING = 'utf-8'

if (Test-Path -LiteralPath $careerforgeExe) {
    & $careerforgeExe app --port $Port --mode $Mode
} else {
    & $pythonExe -m careerforge.cli.main app --port $Port --mode $Mode
}
