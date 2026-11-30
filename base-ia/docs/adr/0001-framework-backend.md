# ADR 0001 — Elección de framework backend

**Estado:** Aceptado · **Decisión:** Django (+ DRF)

## Contexto
Plataforma de cursos con usuarios/roles, panel administrativo, subida de archivos, calificaciones, MySQL, web primero y posible app móvil.

## Comparativa

| Criterio | Django | Flask | FastAPI |
|---|---|---|---|
| Autenticación, roles, permisos | Incluido | Extensiones (Flask-Login, etc.) | Manual / librerías |
| Panel de administración | Incluido (Admin) | Flask-Admin | No |
| ORM + migraciones | Incluido | SQLAlchemy + Alembic | SQLAlchemy + Alembic |
| Subida de archivos / formularios | Incluido | Manual | Manual |
| Plantillas web (HTML) | Incluido | Jinja2 | Jinja2 (secundario) |
| API para móvil | DRF (maduro) | Manual | Excelente (nativo) |
| Soporte MySQL | Oficial | Vía SQLAlchemy | Vía SQLAlchemy |
| Velocidad de desarrollo del MVP | Alta | Media | Media |

## Decisión
**Django**, porque el proyecto es un sistema de gestión con mucha lógica CRUD, roles y administración: Django lo trae resuelto, lo que reduce tiempo y riesgo del MVP. Para la futura app móvil se añade DRF reutilizando los servicios.

## Consecuencias
- (+) MVP más rápido, admin gratis, seguridad por defecto.
- (+) Camino claro a API con DRF.
- (−) Menos "ligero" que Flask/FastAPI; mejor rendimiento async en FastAPI, que aquí no es crítico.

## Cuándo reconsiderar
Si aparece una carga con mucho tiempo real/streaming propio, se puede extraer ese módulo a un microservicio FastAPI.
