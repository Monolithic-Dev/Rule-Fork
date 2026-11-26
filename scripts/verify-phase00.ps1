$ErrorActionPreference = 'Stop'
function Run-Checked {
    & $args[0] @($args | Select-Object -Skip 1)
    if ($LASTEXITCODE -ne 0) { throw "Command failed with exit code ${LASTEXITCODE}: $($args -join ' ')" }
}
$root = Split-Path -Parent $PSScriptRoot
Push-Location (Join-Path $root 'apps/backend')
try {
    Run-Checked uv sync --locked
    Run-Checked uv run ruff format --check .
    Run-Checked uv run ruff check .
    Run-Checked uv run pyright
    Run-Checked uv run pytest -q
    Run-Checked uv run python ../../scripts/export-dev-openapi.py --check
} finally { Pop-Location }
Push-Location (Join-Path $root 'apps/web')
try {
    Run-Checked pnpm install --frozen-lockfile
    Run-Checked pnpm lint
    Run-Checked pnpm typecheck
    Run-Checked pnpm test
    Run-Checked pnpm build
} finally { Pop-Location }
Run-Checked docker compose -f (Join-Path $root 'infra/compose.yaml') config --quiet
Run-Checked git diff --check
