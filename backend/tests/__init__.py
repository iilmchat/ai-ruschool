"""Пакет тестов backend (общие хелперы — ``tests.helpers``)."""

import os

# S-23d: Argon2 в тестах не должен доминировать по времени. Параметры
# понижаются только если окружение не задало свои (production/dev не здесь).
os.environ.setdefault("ARGON2_TIME_COST", "1")
os.environ.setdefault("ARGON2_MEMORY_COST", "8192")
os.environ.setdefault("ARGON2_PARALLELISM", "1")
