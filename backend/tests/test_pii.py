"""Тесты PII-маскирования LLM-промптов (S-22b, KI-011)."""

from domains.llm.pii import (
    ADDRESS,
    EMAIL,
    FILE,
    LOGIN,
    NAME,
    PHONE,
    file_extension,
    mask_meta,
    mask_text,
)


def test_mask_text_pii_and_idempotent() -> None:
    """Email/телефон/ФИО/login/файл/адрес маскируются; повтор не меняет."""
    raw = (
        "ФИО: Иванов Иван Иванович, email ivanov@example.com, "
        "логин: ivan42, тел +7 (999) 123-45-67, "
        "файл work_final.png, адрес: г. Москва, ул. Ленина, д. 5"
    )
    masked = mask_text(raw)
    assert EMAIL in masked
    assert PHONE in masked
    assert NAME in masked
    assert LOGIN in masked
    assert FILE + ".png" in masked
    assert ADDRESS in masked
    assert "ivanov@example.com" not in masked
    assert "123-45-67" not in masked
    assert "work_final" not in masked
    assert "Ленина" not in masked
    assert mask_text(masked) == masked


def test_mask_text_keeps_math_and_learning_text() -> None:
    """Математика и текст задания не портятся."""
    for value in (
        "Реши 2x+1",
        "Упрости x^2 + 2x + 1",
        "Найди log_2 8 и sin(30)",
        "Ответ: 42",
        "Улитка ползёт 2 см/мин",
    ):
        assert mask_text(value) == value


def test_mask_text_known_context_values() -> None:
    """Известные displayName/login/email из контекста заменяются."""
    raw = "Ученик Иван Петров (ivan_p, ivan@example.com) спрашивает про 2x+1"
    masked = mask_text(
        raw,
        names=("Иван Петров",),
        logins=("ivan_p",),
        emails=("ivan@example.com",),
    )
    assert "Иван Петров" not in masked
    assert "ivan_p" not in masked
    assert "ivan@example.com" not in masked
    assert NAME in masked
    assert LOGIN in masked
    assert EMAIL in masked
    assert "2x+1" in masked


def test_mask_meta_fields_and_extension() -> None:
    """mask_meta маскирует по именам полей, файл — только расширение."""
    masked = mask_meta(
        {
            "email": "student@example.com",
            "login": "student42",
            "displayName": "Пётр Сидоров",
            "originalName": "passport-scan.PNG",
            "phone": "+79991234567",
            "address": "г. Москва, ул. Тверская, 1",
            "size": 128,
            "nested": {"email": "parent@example.com"},
        }
    )
    assert masked["email"] == EMAIL
    assert masked["login"] == LOGIN
    assert masked["displayName"] == NAME
    assert masked["originalName"] == FILE + ".png"
    assert masked["phone"] == PHONE
    assert masked["address"] == ADDRESS
    assert masked["size"] == 128
    assert masked["nested"]["email"] == EMAIL
    assert file_extension("scan.PDF") == "pdf"
    assert file_extension("no-extension") == ""
