# Plan técnico — Spec 001

## 1. Stack
| Capa | Tecnología |
|---|---|
| Lenguaje | Python 3.12 |
| Framework | Django 5 LTS + Django REST Framework (fase móvil) |
| BD | MySQL 8 (`mysqlclient`), utf8mb4 |
| Frontend | Plantillas Django + HTMX + Tailwind (o Bootstrap) |
| Archivos | `django-storages` (local → S3/MinIO) |
| Tareas async | Celery + Redis (correos, procesamiento de video) — opcional en MVP |
| Tests | pytest, pytest-django, factory_boy |
| Servidor | Gunicorn + Nginx, Docker |
| CI | GitHub Actions: ruff, black, pytest |

## 2. Estructura del proyecto
```
config/                 # settings (base, dev, prod), urls, wsgi
apps/
  accounts/             # usuario custom + roles
  courses/              # materias
  materials/            # materiales (video, youtube, documento)
  enrollments/          # inscripciones y progreso
  activities/           # actividades y entregas
  grades/               # calificaciones y auditoría
    models.py
    services.py         # lógica de negocio
    permissions.py
    views.py / urls.py
    tests/
templates/
static/
docs/adr/
specs/
```

## 3. Decisiones clave
- **Usuario custom** (`AbstractUser` + campo `role`) desde la primera migración.
- **Permisos**: clases/mixins por rol y pertenencia a la materia.
- **Archivos protegidos**: los materiales y entregas se sirven por vista autorizada (en prod, `X-Accel-Redirect` de Nginx), no por URL pública.
- **Videos propios**: MVP con descarga progresiva en `<video>`; evolución a HLS/CDN si crece.
- **YouTube**: guardar `youtube_id`; embed con `youtube-nocookie.com`.
- **Auditoría de notas**: modelo `GradeHistory` creado desde `grades/services.py`.
- **API futura**: DRF sobre los mismos `services/`, autenticación por token/JWT.

## 4. Trazabilidad
| Requisito | App | Componentes |
|---|---|---|
| RF-01, 02 | accounts | User, vistas auth |
| RF-03–05 | courses, enrollments | Course, Enrollment |
| RF-06–09 | materials, enrollments | Material, MaterialProgress |
| RF-10–12 | activities | Activity, Submission |
| RF-13–16 | grades | Grade, GradeHistory, export CSV |

## 5. Despliegue
Docker Compose (web, mysql, redis, nginx). Variables en `.env`. Backups diarios (`mysqldump` + archivos).

## 6. Riesgos
| Riesgo | Mitigación |
|---|---|
| Archivos de video pesados | Límites, almacenamiento externo, plan para HLS/CDN |
| Acceso indebido a archivos | Servir vía vistas autorizadas |
| Crecimiento a móvil | Servicios desacoplados + DRF |
