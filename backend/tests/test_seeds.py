"""Проверка демо-данных seeds: email проходят EmailStr (S-04/S-05)."""

from pydantic import EmailStr, TypeAdapter

from db.seeds import DEMO


def test_demo_emails_are_valid() -> None:
    """Демо-email не должны попадать в special-use домены (.local и т.п.)."""
    adapter: TypeAdapter[str] = TypeAdapter(EmailStr)
    for key in ("admin_email", "teacher_email", "parent_email"):
        email = DEMO[key]
        assert adapter.validate_python(email) == email
        assert not email.endswith(".local")
