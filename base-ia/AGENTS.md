# AGENTS.md — Instrucciones para Codex

Proyecto: plataforma de cursos en línea (Django + MySQL + Tailwind). Codex lee este archivo al iniciar en la raíz del repo.

## Contexto obligatorio
Lee `constitution.md` y, cuando existan, los archivos de `specs/` en el orden: `spec.md` → `plan.md` → `data-model.md` → `tasks.md`. Los documentos de `_borradores/` NO son vinculantes.

## Reglas
- **Test-first siempre**: escribe y ejecuta primero la prueba que falla, luego implementa, luego refactoriza.
- Trabaja una tarea de `tasks.md` a la vez y márcala `[x]` al terminar.
- No inventes requisitos: si algo es ambiguo, anótalo como pregunta abierta en la spec y pregunta.
- No agregues dependencias ni infraestructura (Redis, Celery, S3) sin ADR aprobado.
- Archivos siempre vía el storage de Django. Lógica en `services.py`; vistas delgadas.
- No edites migraciones aplicadas ni `.env`.
- Un commit por tarea: `T-xx: descripción (RF-xx)`.

## Comandos
- Pruebas: `pytest`
- Lint/formato: `ruff check . && black --check .`
- Migraciones: `python manage.py makemigrations && python manage.py migrate`

## Hecho significa
Pruebas nuevas y previas en verde, lint limpio, criterios de aceptación cumplidos y `tasks.md` actualizado.
