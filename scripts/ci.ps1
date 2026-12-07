# Локальный CI-прогон ai-ruschool (RULES § 4.5/§ 9): backend-контур в контейнере.
#
# S-23c: контур детерминирован и не трогает dev-БД.
#   1) preflight: docker ps + отказ, если есть незавершённые ruschool-*-run-*;
#   2) отдельная БД ruschool_test: drop/create → alembic upgrade head;
#   3) ruff → mypy → pytest (REDIS_URL — отдельный индекс 15);
#   4) finally: удалить контейнеры прогона, drop тестовой БД, снять lock.
# Dev-БД (ruschool) не читается и не пишется; seeds в тестовой БД не нужны.
#
# Диагностика: artifacts/ci-<timestamp>/ci.log + pytest.log + docker-infra.log
# (последние при падении). Явные таймауты: pytest и docker-шаги.
#
# Запуск: pwsh scripts/ci.ps1
#         pwsh scripts/ci.ps1 -PytestFilter no_such_test   # проверка диагностики
#         pwsh scripts/ci.ps1 -CleanupStale                # снять остатки прошлых прогонов

param(
    # Таймаут pytest, секунды (по умолчанию 45 мин: 561 урок ≈ 20–30 мин локально).
    [int]$PytestTimeoutSec = 2700,
    # Имя изолированной тестовой БД (создаётся и удаляется прогоном).
    [string]$TestDb = "ruschool_test",
    # Дополнительный -k фильтр pytest — только для проверки диагностики/падений.
    [string]$PytestFilter = "",
    # Удалить контейнеры ruschool-*-run-* от прерванных прогонов и продолжить.
    [switch]$CleanupStale
)

$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
$compose = "docker-compose.dev.yml"
$runPattern = "^ruschool-.*-run-"
$pytestTimeoutSec = [Math]::Max(60, $PytestTimeoutSec)
$redisTestUrl = "redis://redis:6379/15"

if ($TestDb -notmatch "^[a-z][a-z0-9_]{0,62}$") {
    throw "[ci] некорректное имя тестовой БД: $TestDb (нужно [a-z][a-z0-9_]* )"
}
if ($PytestFilter -and $PytestFilter -notmatch "^[A-Za-z0-9_ /\-]+$") {
    throw "[ci] некорректный -PytestFilter: $PytestFilter"
}

$runId = Get-Date -Format "yyyyMMdd-HHmmss"
$runDir = Join-Path (Get-Location) "artifacts/ci-$runId"
New-Item -ItemType Directory -Force -Path $runDir | Out-Null

$lockPath = Join-Path (Get-Location) "artifacts/.ci.lock"
$lock = $null
$transcript = $false
$ownsRun = $false
$failedStep = $null
$dbUser = ""
$startedAt = Get-Date

function Get-RunContainers {
    $names = @(docker ps -a --format "{{.Names}}" 2>$null)
    return @($names | Where-Object { $_ -match $runPattern })
}

function Get-OurContainers {
    $names = @(docker ps -a --filter "label=ruschool.ci.run=$runId" --format "{{.Names}}" 2>$null)
    return @($names)
}

function Get-ForeignCiContainers {
    $names = @(docker ps -a --filter "label=ruschool.ci=true" --format "{{.Names}}" 2>$null)
    return @($names)
}

function Invoke-ComposeStep {
    param([string]$Label, [string[]]$Arguments, [int]$TimeoutSec = 900)
    Write-Host "[ci] $Label (timeout ${TimeoutSec}s)..."
    if ($Arguments[0] -eq "run") {
        # Метки — чтобы finally снял только контейнеры ЭТОГО прогона (RULES § 5.9).
        $labels = @(
            "run", "--label", "ruschool.ci=true",
            "--label", "ruschool.ci.run=$runId"
        )
        & docker compose -f $compose @labels @($Arguments | Select-Object -Skip 1)
    } else {
        & docker compose -f $compose @Arguments
    }
    if ($LASTEXITCODE -ne 0) {
        throw "$Label failed (exit $LASTEXITCODE)"
    }
}

function Get-TestDbUrl {
    $config = docker compose -f $compose config --format json | ConvertFrom-Json
    $envDb = $config.services.db.environment
    $user = [string]$envDb.POSTGRES_USER
    $password = [string]$envDb.POSTGRES_PASSWORD
    $encodedUser = [uri]::EscapeDataString($user)
    $encodedPassword = [uri]::EscapeDataString($password)
    return "postgresql+asyncpg://${encodedUser}:${encodedPassword}@db:5432/$TestDb"
}

function Set-TestDatabase {
    param([string]$Action)
    if (-not $script:dbUser) {
        $config = docker compose -f $compose config --format json | ConvertFrom-Json
        $script:dbUser = [string]$config.services.db.environment.POSTGRES_USER
    }
    $sql = if ($Action -eq "create") {
        @("DROP DATABASE IF EXISTS `"$TestDb`" WITH (FORCE);", "CREATE DATABASE `"$TestDb`";")
    } else {
        @("DROP DATABASE IF EXISTS `"$TestDb`" WITH (FORCE);")
    }
    foreach ($statement in $sql) {
        docker compose -f $compose exec -T db psql -U $script:dbUser -d postgres `
            -v ON_ERROR_STOP=1 -c $statement | Out-Null
        if ($LASTEXITCODE -ne 0) {
            throw "test db $Action failed (exit $LASTEXITCODE)"
        }
    }
}

function Save-Diagnostics {
    Write-Host "[ci] сбор диагностики в $runDir..."
    try {
        docker ps -a --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" 2>&1 |
            Out-File -Encoding utf8 (Join-Path $runDir "docker-ps.txt")
        docker compose -f $compose logs --no-color --tail=400 db redis minio 2>&1 |
            Out-File -Encoding utf8 (Join-Path $runDir "docker-infra.log")
    } catch {
        Write-Host "[ci] предупреждение: часть docker-логов не собрана: $_"
    }
    $pytestLog = Join-Path $runDir "pytest.log"
    if (Test-Path $pytestLog) {
        Write-Host "[ci] последние падения pytest:"
        $lines = @(
            Select-String -Path $pytestLog -Pattern `
                "^FAILED |^ERROR |^E   |short test summary|^=+ .*(failed|error)|[0-9]+ (failed|deselected)" |
                Select-Object -Last 40 |
                ForEach-Object { $_.Line }
        )
        if ($lines.Count -eq 0) {
            $lines = @(Get-Content $pytestLog -Tail 20)
        }
        $lines | ForEach-Object { Write-Host "      $_" }
    }
}

function Remove-RunContainers {
    $names = Get-OurContainers
    if ($names.Count -gt 0) {
        Write-Host "[ci] удаляю контейнеры прогона: $($names -join ', ')"
        docker rm -f @names 2>&1 | Out-Null
    }
}

try {
    try {
        $lock = [System.IO.File]::Open(
            $lockPath, [System.IO.FileMode]::CreateNew,
            [System.IO.FileAccess]::Write, [System.IO.FileShare]::None
        )
    } catch {
        throw "[ci] уже идёт другой прогон (lock: $lockPath). Дождитесь завершения."
    }

    Start-Transcript -Path (Join-Path $runDir "ci.log") -Force | Out-Null
    $transcript = $true
    Write-Host "[ci] run dir: $runDir"

    Write-Host "[ci] docker ps (проверка соседей, RULES 5.1)..."
    docker ps --format "table {{.Names}}\t{{.Ports}}"

    $stale = Get-RunContainers
    $foreignCi = Get-ForeignCiContainers
    if ($stale.Count -gt 0 -or $foreignCi.Count -gt 0) {
        $found = @($stale + $foreignCi | Sort-Object -Unique)
        if ($CleanupStale) {
            Write-Host "[ci] -CleanupStale: удаляю остатки: $($found -join ', ')"
            docker rm -f @found 2>&1 | Out-Null
        } else {
            throw (
                "[ci] найдены незавершённые контейнеры другого прогона: " +
                "$($found -join ', '). Они могут писать в БД. " +
                "Дождитесь завершения или запустите с -CleanupStale."
            )
        }
    }
    $ownsRun = $true

    Write-Host "[ci] compose config..."
    docker compose -f $compose config -q
    if ($LASTEXITCODE -ne 0) { throw "compose config failed" }

    Invoke-ComposeStep "ensure infra (db/redis/minio)" @(
        "up", "-d", "db", "redis", "minio"
    ) 300

    $testDbUrl = Get-TestDbUrl
    Write-Host "[ci] test db: $TestDb (dev-БД ruschool не затрагивается)"
    Set-TestDatabase "create"

    Invoke-ComposeStep "alembic upgrade head (test db)" @(
        "run", "--rm", "-e", "DATABASE_URL=$testDbUrl",
        "migrate", "timeout", "600", "alembic", "upgrade", "head"
    ) 700

    Invoke-ComposeStep "ruff check" @(
        "run", "--rm", "api", "timeout", "600", "ruff", "check", "--no-cache", "."
    ) 700

    Invoke-ComposeStep "mypy" @(
        "run", "--rm", "api", "timeout", "900", "mypy",
        "--cache-dir=/tmp/mypy-cache", "."
    ) 1000

    $artifactMount = "$((Resolve-Path $runDir).Path):/artifacts"
    $pytestFilterArg = if ($PytestFilter) { "-k '$PytestFilter' " } else { "" }
    $pytestCommand = (
        "set -o pipefail; timeout --signal=INT --kill-after=60 $pytestTimeoutSec " +
        "python -m pytest -q --tb=short --durations=15 -p no:cacheprovider " +
        "$pytestFilterArg" +
        "2>&1 | tee /artifacts/pytest.log"
    )
    Write-Host "[ci] pytest (timeout ${pytestTimeoutSec}s, log: $runDir/pytest.log)..."
    docker compose -f $compose run --rm `
        --label "ruschool.ci=true" `
        --label "ruschool.ci.run=$runId" `
        -v "${artifactMount}" `
        -e "DATABASE_URL=$testDbUrl" `
        -e "REDIS_URL=$redisTestUrl" `
        api bash -c $pytestCommand
    if ($LASTEXITCODE -ne 0) {
        throw "pytest failed (exit $LASTEXITCODE)"
    }
} catch {
    $failedStep = $_.Exception.Message
} finally {
    if ($failedStep) { Save-Diagnostics }

    if ($ownsRun) { Remove-RunContainers }

    if ($ownsRun) {
        try {
            Set-TestDatabase "drop"
            Write-Host "[ci] test db $TestDb удалена"
        } catch {
            Write-Host "[ci] предупреждение: тестовая БД не удалена: $_"
        }
    }

    if ($lock -ne $null) {
        $lock.Dispose()
        Remove-Item $lockPath -Force -ErrorAction SilentlyContinue
    }
    if ($transcript) {
        try { Stop-Transcript | Out-Null } catch { }
    }
    $elapsed = [int](((Get-Date) - $startedAt).TotalSeconds)
    Write-Host "[ci] elapsed: ${elapsed}s; artifacts: $runDir"
}

if ($failedStep) {
    Write-Host "[ci] FAILED: $failedStep" -ForegroundColor Red
    Write-Host "[ci] диагностика: $runDir (ci.log, pytest.log, docker-infra.log)"
    exit 1
}
Write-Host "[ci] OK"
exit 0
