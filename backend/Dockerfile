FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /srv/backend

# Зависимости — только из hash-lock (RULES § 5.7): requirements.lock генерируется
# `pip-compile --generate-hashes --extra dev` от pyproject.toml в контейнере.
# Dev-инструменты (ruff/mypy/pytest) включены в lock — CI-контур без host-pip.
COPY requirements.lock pyproject.toml ./
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir --require-hashes -r requirements.lock

COPY . .

# Непривилегированный пользователь (паттерн ai_chessclass S-93).
RUN useradd --uid 1000 --create-home --shell /usr/sbin/nologin appuser
USER appuser

EXPOSE 8040

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8040"]
