param([switch]$Full)
$ErrorActionPreference = "Continue"
$checks = [ordered]@{}
$checks.Node = [bool](Get-Command node -ErrorAction SilentlyContinue)
$checks.Pnpm = [bool](Get-Command pnpm -ErrorAction SilentlyContinue)
$checks.Python = [bool](Get-Command python -ErrorAction SilentlyContinue)
$checks.Uv = [bool](Get-Command uv -ErrorAction SilentlyContinue)
$checks.Docker = [bool](Get-Command docker -ErrorAction SilentlyContinue)
$required = @("DATABASE_URL","AUTH_ISSUER","AUTH_AUDIENCE","AUTH_JWKS_URL","MODEL_PROVIDER","MODEL_ID","MODEL_API_KEY")
foreach ($name in $required) { $checks[$name] = [bool](Get-Item env:$name -ErrorAction SilentlyContinue) }
$checks.ApiLive = $false
$checks.Web = $false
try { $checks.ApiLive = (Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8000/health/live -TimeoutSec 2).StatusCode -eq 200 } catch {}
try { $checks.Web = (Invoke-WebRequest -UseBasicParsing http://127.0.0.1:3000/ -TimeoutSec 2).StatusCode -eq 200 } catch {}
$checks | ConvertTo-Json
if ($Full -and (-not $checks.Node -or -not $checks.Python)) { exit 2 }
if ($Full -and (-not $checks.ApiLive -or -not $checks.Web)) { exit 3 }
