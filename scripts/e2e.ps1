# ai-ruschool — общий e2e-контур (S-11b, KI-014; RULES § 9).
#
# Playwright + axe-core в mock-режиме (VITE_API_MODE=mock): backend, PostgreSQL
# и Redis НЕ нужны — это отдельный лёгкий контур, а не dev-стек. Отдельные
# db/redis по ADR-008 здесь не поднимаются: mock-режим не ходит в API, поэтому
# «чистые данные» не требуются; dev-стек не переиспользуется и не мутируется.
#
# Порт — 3221 (playwright.config.ts; отделён от ручного просмотра 3220/3210).
# Контейнер — официальный образ Playwright (браузеры предустановлены).
#
# Запуск:  pwsh scripts/e2e.ps1 test
#          pwsh scripts/e2e.ps1 cleanup
#          pwsh scripts/e2e.ps1 test -Local      # без Docker (host node_modules)
#
# Код возврата: 0 — e2e зелёный; 1 — падение/ошибка окружения.

param(
    [Parameter(Position = 0)]
    [ValidateSet("test", "cleanup")]
    [string]$Action = "test",

    # Локальный прогон на хосте (нужны node + node_modules + браузеры Playwright).
    [switch]$Local,

    # Не удалять артефакты прошлого прогона (по умолчанию чистим перед тестом).
    [switch]$KeepArtifacts
)

$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot -Parent
Set-Location $root
$frontend = Join-Path $root "frontend"
$port = 3221
$image = "mcr.microsoft.com/playwright:v1.65.1-noble"
$volume = "ruschool_e2e_node_modules"

function Remove-Artifacts {
    foreach ($name in @("test-results", "playwright-report")) {
        $path = Join-Path $frontend $name
        if (Test-Path $path) {
            Write-Host "[e2e] cleanup: $path"
            Remove-Item -Recurse -Force $path
        }
    }
}

function Assert-PortFree {
    if ($port -ne 3221) { throw "e2e-порт должен быть 3221 (playwright.config.ts)" }
    if ($env:OS -eq "Windows_NT") {
        $busy = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
        if ($busy) { throw "[e2e] порт $port занят: остановите чужой сервер (RULES § 5.9)" }
    } else {
        $busy = (ss -ltn 2>$null | Select-String -Pattern ":$port\s")
        if ($busy) { throw "[e2e] порт $port занят: остановите чужой сервер (RULES § 5.9)" }
    }
}

if ($Action -eq "cleanup") {
    Remove-Artifacts
    Write-Host "[e2e] cleanup done"
    exit 0
}

Write-Host "[e2e] docker ps (проверка соседей, RULES 5.1)..."
docker ps --format "table {{.Names}}\t{{.Ports}}"
if ($LASTEXITCODE -ne 0 -and -not $Local) { throw "[e2e] docker недоступен" }

if (-not $KeepArtifacts) { Remove-Artifacts }
Assert-PortFree

try {
    if ($Local) {
        Write-Host "[e2e] локальный прогон (host node, mock, порт $port)..."
        Push-Location $frontend
        try {
            $env:CI = "1"
            $env:VITE_API_MODE = "mock"
            $env:VITE_API_BASE = "/api/v1"
            npx playwright test
            if ($LASTEXITCODE -ne 0) { throw "[e2e] Playwright упал" }
        } finally {
            Pop-Location
        }
    } else {
        Write-Host "[e2e] контур: $image, mock-режим, порт $port..."
        # node_modules — в именованном volume: не засоряем host Windows-бинарники.
        docker run --rm --ipc=host `
            -v "${root}:/work" `
            -v "${volume}:/work/frontend/node_modules" `
            -w /work/frontend `
            -e CI=1 `
            -e VITE_API_MODE=mock `
            -e VITE_API_BASE=/api/v1 `
            $image sh -lc "npm ci --no-audit --no-fund && npx playwright test"
        if ($LASTEXITCODE -ne 0) { throw "[e2e] Playwright упал (код $LASTEXITCODE)" }
    }
} catch {
    Write-Host "[e2e] FAILED: $_" -ForegroundColor Red
    Write-Host "[e2e] артефакты: frontend/playwright-report, frontend/test-results"
    exit 1
}

Write-Host "[e2e] OK — отчёт: frontend/playwright-report/index.html"
exit 0
