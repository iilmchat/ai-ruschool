"""Изолированный runner песка кода (S-25, ADR-016).

Сервис не имеет доступа в интернет (internal-сеть compose), работает non-root
с read-only rootfs. Код ученика исполняется отдельным процессом с лимитами
CPU/AS/NPROC, пустым окружением и cwd во временном каталоге; stdout/stderr
ограничены 16 КБ.
"""

import os
import resource
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

MAX_CODE_BYTES = 20 * 1024
MAX_OUTPUT_BYTES = 16 * 1024
CPU_LIMIT_S = 3
MEMORY_LIMIT_BYTES = 256 * 1024 * 1024
NPROC_LIMIT = 32
TIMEOUT_S = 5
FSIZE_LIMIT_BYTES = 1024 * 1024

app = FastAPI(title="ruschool-sandbox", version="1.0")


class RunIn(BaseModel):
    """Запрос на исполнение Python-кода."""

    language: str = Field(min_length=1, max_length=32)
    code: str = Field(min_length=1, max_length=MAX_CODE_BYTES)
    stdin: str | None = Field(default=None, max_length=MAX_CODE_BYTES)
    timeoutS: float | None = Field(default=None, ge=1, le=TIMEOUT_S)


class RunOut(BaseModel):
    """Результат исполнения; вывод уже обрезан до 16 КБ."""

    stdout: str
    stderr: str
    exitCode: int
    durationMs: int
    truncated: bool


@dataclass(frozen=True)
class RunResult:
    """Внутренний результат execute_python."""

    stdout: str
    stderr: str
    exit_code: int
    duration_ms: int
    truncated: bool


def _apply_limits() -> None:
    """Лимиты дочернего процесса (вызывается в child до exec)."""
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_LIMIT_S, CPU_LIMIT_S))
    resource.setrlimit(
        resource.RLIMIT_AS, (MEMORY_LIMIT_BYTES, MEMORY_LIMIT_BYTES)
    )
    resource.setrlimit(resource.RLIMIT_NPROC, (NPROC_LIMIT, NPROC_LIMIT))
    resource.setrlimit(
        resource.RLIMIT_FSIZE, (FSIZE_LIMIT_BYTES, FSIZE_LIMIT_BYTES)
    )
    resource.setrlimit(resource.RLIMIT_NOFILE, (64, 64))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    os.umask(0o077)


def _read_capped(path: Path, limit: int) -> tuple[bytes, bool]:
    """Прочитать не более limit+1 байта; True, если файл длиннее."""
    with path.open("rb") as handle:
        data = handle.read(limit + 1)
    return data[:limit], len(data) > limit


def execute_python(
    code: str,
    stdin: str | None = None,
    *,
    timeout_s: float = TIMEOUT_S,
) -> RunResult:
    """Исполнить Python-код в временном каталоге с лимитами."""
    workdir = Path(tempfile.mkdtemp(prefix="run-", dir="/tmp"))
    code_path = workdir / "main.py"
    out_path = workdir / "stdout.bin"
    err_path = workdir / "stderr.bin"
    code_path.write_bytes(code.encode("utf-8"))
    stdin_bytes = (stdin or "").encode("utf-8")
    timed_out = False
    started = time.monotonic()
    try:
        with out_path.open("wb") as out, err_path.open("wb") as err:
            proc = subprocess.Popen(
                [sys.executable, "-I", str(code_path)],
                cwd=workdir,
                env={},
                stdin=subprocess.PIPE,
                stdout=out,
                stderr=err,
                start_new_session=True,
                preexec_fn=_apply_limits,
            )
            try:
                proc.communicate(input=stdin_bytes, timeout=timeout_s)
            except subprocess.TimeoutExpired:
                timed_out = True
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                proc.wait(timeout=2)
        duration_ms = int((time.monotonic() - started) * 1000)
        if timed_out:
            exit_code = 124
        elif proc.returncode is None:
            exit_code = 1
        else:
            exit_code = proc.returncode

        stdout_bytes, stdout_truncated = _read_capped(
            out_path, MAX_OUTPUT_BYTES
        )
        remaining = MAX_OUTPUT_BYTES - len(stdout_bytes)
        stderr_bytes, stderr_truncated = _read_capped(err_path, remaining)
        return RunResult(
            stdout=stdout_bytes.decode("utf-8", errors="replace"),
            stderr=stderr_bytes.decode("utf-8", errors="replace"),
            exit_code=exit_code,
            duration_ms=duration_ms,
            truncated=stdout_truncated or stderr_truncated,
        )
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


@app.get("/healthz")
def healthz() -> dict[str, str]:
    """Healthcheck для compose."""
    return {"status": "ok"}


@app.post("/run", response_model=RunOut)
def run(payload: RunIn) -> RunOut:
    """Проверить запрос и выполнить Python-код."""
    if payload.language != "python":
        raise HTTPException(status_code=422, detail="unsupported language")
    if len(payload.code.encode("utf-8")) > MAX_CODE_BYTES:
        raise HTTPException(status_code=422, detail="code too large")
    if payload.stdin is not None and (
        len(payload.stdin.encode("utf-8")) > MAX_CODE_BYTES
    ):
        raise HTTPException(status_code=422, detail="stdin too large")
    result = execute_python(
        payload.code,
        payload.stdin,
        timeout_s=payload.timeoutS or TIMEOUT_S,
    )
    return RunOut(
        stdout=result.stdout,
        stderr=result.stderr,
        exitCode=result.exit_code,
        durationMs=result.duration_ms,
        truncated=result.truncated,
    )
