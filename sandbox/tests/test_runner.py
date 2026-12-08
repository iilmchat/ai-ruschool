"""Тесты runner песочницы (S-25): лимиты, truncate, timeout, API."""

from fastapi.testclient import TestClient

from app import MAX_CODE_BYTES, MAX_OUTPUT_BYTES, app, execute_python

client = TestClient(app)


def test_execute_simple_and_stdin() -> None:
    """Код исполняется, stdin передаётся, exitCode 0."""
    result = execute_python("name = input()\nprint(f'Hi, {name}!')", "Ada")
    assert result.exit_code == 0
    assert result.stdout == "Hi, Ada!\n"
    assert result.stderr == ""
    assert result.truncated is False


def test_execute_empty_env_and_tmp_cwd() -> None:
    """Пустое окружение и cwd во временном /tmp."""
    result = execute_python(
        "import os\nprint('HOME' in os.environ)\nprint(os.getcwd())"
    )
    assert result.exit_code == 0
    lines = result.stdout.splitlines()
    assert lines[0] == "False"
    assert lines[1].startswith("/tmp/run-")


def test_execute_truncates_output() -> None:
    """Вывод ограничен 16 КБ и помечен truncated."""
    result = execute_python("print('x' * 20000)")
    assert result.truncated is True
    assert len(result.stdout.encode("utf-8")) <= MAX_OUTPUT_BYTES
    assert result.stdout.startswith("x")


def test_execute_timeout() -> None:
    """Бесконечный цикл убивается по timeout (exitCode 124)."""
    result = execute_python("while True:\n    pass", timeout_s=0.3)
    assert result.exit_code == 124
    assert result.duration_ms >= 200


def test_execute_syntax_error() -> None:
    """Ошибка компиляции возвращается в stderr, exitCode ≠ 0."""
    result = execute_python("def broken(:\n    pass")
    assert result.exit_code != 0
    assert "SyntaxError" in result.stderr


def test_run_endpoint_success_and_validation() -> None:
    """POST /run исполняет код; язык/размер кода валидируются (422)."""
    ok = client.post(
        "/run",
        json={"language": "python", "code": "print(2 + 2)"},
    )
    assert ok.status_code == 200
    body = ok.json()
    assert body["stdout"] == "4\n"
    assert body["exitCode"] == 0
    assert body["truncated"] is False
    assert set(body) == {
        "stdout",
        "stderr",
        "exitCode",
        "durationMs",
        "truncated",
    }

    bad_lang = client.post(
        "/run", json={"language": "javascript", "code": "print(1)"}
    )
    assert bad_lang.status_code == 422

    too_large = client.post(
        "/run",
        json={"language": "python", "code": "x" * (MAX_CODE_BYTES + 1)},
    )
    assert too_large.status_code == 422
