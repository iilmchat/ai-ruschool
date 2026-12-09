"""Серверная проверка code-заданий через sandbox (S-26, ADR-016)."""

from domains.content.models import Exercise
from domains.sandbox.service import SandboxClient
from engine import Answer, Verdict
from engine.errors import InvalidExerciseError
from engine.service import make_verdict


def normalize_stdout(value: str) -> str:
    """Нормализовать stdout: CRLF→LF, убрать trailing whitespace/пустые хвосты."""
    text = value.replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.rstrip() for line in text.split("\n")]
    return "\n".join(lines).rstrip("\n")


async def check_code(
    exercise: Exercise,
    answer: Answer,
    client: SandboxClient,
    *,
    hints_used: int = 0,
    reveal_answer: bool = False,
) -> Verdict:
    """Прогнать все stdout-тесты; correct только при полном совпадении."""
    spec = exercise.check
    if spec.kind != "code":
        raise InvalidExerciseError("check_code: ожидался kind=code")
    tests = spec.tests or []
    if not tests:
        raise InvalidExerciseError("check_code: нужен 1–5 тестов")
    expected = [test.expectedStdout for test in tests]
    code = answer.code
    if not isinstance(code, str) or not code.strip():
        return make_verdict(
            exercise,
            0.0,
            hints_used,
            correct_answer=expected,
            reveal_answer=reveal_answer,
        )

    for test in tests:
        result = await client.run(
            code=code,
            stdin=test.stdin,
            timeout_s=spec.timeoutS,
        )
        if (
            result.exit_code != 0
            or result.truncated
            or normalize_stdout(result.stdout)
            != normalize_stdout(test.expectedStdout)
        ):
            return make_verdict(
                exercise,
                0.0,
                hints_used,
                correct_answer=expected,
                reveal_answer=reveal_answer,
            )
    return make_verdict(
        exercise,
        1.0,
        hints_used,
        correct_answer=expected,
        reveal_answer=reveal_answer,
    )
