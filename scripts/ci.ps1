# Локальный CI-прогон ai-ruschool (RULES § 4.5/§ 9): backend-контур в контейнере.
# Последовательность: compose config → alembic → seeds → ruff → mypy → pytest.
# RULES § 5.1: перед docker-действием показываем docker ps; соседние проекты не трогаем.
# Запуск из любой директории: pwsh scripts/ci.ps1 [-SkipStack]

param(
    [switch]$SkipStack  # пропустить миграции/seeds (только lint+typecheck+tests)
)

$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
$compose = "docker-compose.dev.yml"

Write-Host "[ci] docker ps (проверка соседей, RULES 5.1)..."
docker ps --format "table {{.Names}}\t{{.Ports}}"

Write-Host "[ci] compose config..."
docker compose -f $compose config -q
if ($LASTEXITCODE -ne 0) { throw "compose config failed" }

Write-Host "[ci] ensure infra (db/redis/minio) для lifespan тестов..."
docker compose -f $compose up -d db redis minio
if ($LASTEXITCODE -ne 0) { throw "infra up failed" }

if (-not $SkipStack) {
    Write-Host "[ci] alembic upgrade head..."
    docker compose -f $compose run --rm migrate
    if ($LASTEXITCODE -ne 0) { throw "migrate failed" }
    Write-Host "[ci] seeds (заглушка S-01)..."
    docker compose -f $compose run --rm seed
    if ($LASTEXITCODE -ne 0) { throw "seed failed" }
}

Write-Host "[ci] ruff + mypy + pytest (в контейнере)..."
docker compose -f $compose run --rm api sh -c "ruff check --no-cache . && mypy --cache-dir=/tmp/mypy-cache . && python -m pytest -q -p no:cacheprovider"
if ($LASTEXITCODE -ne 0) { throw "backend ci failed" }

Write-Host "[ci] re-seed dev data (pytest очищает БД)..."
docker compose -f $compose run --rm seed
if ($LASTEXITCODE -ne 0) { throw "reseed failed" }

Write-Host "[ci] OK"
