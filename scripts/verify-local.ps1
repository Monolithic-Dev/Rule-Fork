param(
  [switch]$Backend,
  [switch]$Web,
  [switch]$Containers
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$results = [ordered]@{}

function Invoke-Check([string]$Name, [scriptblock]$Action) {
  try {
    & $Action
    if ($LASTEXITCODE -and $LASTEXITCODE -ne 0) {
      throw "native command exited with code $LASTEXITCODE"
    }
    $script:results[$Name] = 'passed'
  } catch {
    $script:results[$Name] = "failed: $($_.Exception.Message)"
  }
}

Invoke-Check 'git_diff_check' { git -C $root diff --check }

if ($Backend -or (-not $Backend -and -not $Web -and -not $Containers)) {
  if (Get-Command uv -ErrorAction SilentlyContinue) {
    Invoke-Check 'backend_ruff' { Push-Location "$root/apps/backend"; try { uv run ruff format --check .; uv run ruff check . } finally { Pop-Location } }
    Invoke-Check 'backend_pytest' { Push-Location "$root/apps/backend"; try { uv run pytest -q } finally { Pop-Location } }
  } else { $results.backend = 'skipped: uv is not installed' }
}

if ($Web -or (-not $Backend -and -not $Web -and -not $Containers)) {
  if (Get-Command npm.cmd -ErrorAction SilentlyContinue) {
    Invoke-Check 'web_typecheck' { Push-Location "$root/apps/web"; try { npm.cmd run typecheck } finally { Pop-Location } }
    Invoke-Check 'web_lint' { Push-Location "$root/apps/web"; try { npm.cmd run lint } finally { Pop-Location } }
  } else { $results.web = 'skipped: npm is not installed' }
}

if ($Containers) {
  if (Get-Command docker -ErrorAction SilentlyContinue) {
    Invoke-Check 'container_config' { docker compose -f "$root/infra/compose.yaml" config | Out-Null }
  } else { $results.containers = 'skipped: docker is not installed' }
}

$results | ConvertTo-Json
if ($results.Values | Where-Object { $_ -is [string] -and $_ -like 'failed:*' }) { exit 1 }
