# Tareas — Spec 001

Formato: `[ ] T-xx (RF-xx)` · Una tarea = un commit pequeño con su prueba.

## Fase 0 — Fundamentos
- [ ] T-01 Crear proyecto Django, settings base/dev/prod, `.env`, Docker Compose con MySQL.
- [ ] T-02 Configurar ruff, black, pytest, CI.
- [ ] T-03 (RF-01, 02) App `accounts`: usuario custom con `role`, login/logout/reset.

## Fase 1 — Materias
- [ ] T-04 (RF-03) Modelo y CRUD de `Course` para instructor.
- [ ] T-05 (RF-04) Catálogo público de materias publicadas.
- [ ] T-06 (RF-05) Inscripción y baja (`Enrollment`) + permisos.

## Fase 2 — Materiales
- [ ] T-07 (RF-06) Modelo `Material` con validaciones por tipo.
- [ ] T-08 (RF-07) Servicio para parsear/validar URL de YouTube + embed.
- [ ] T-09 (RF-06) Subida de video y documentos con validación de tipo/tamaño.
- [ ] T-10 (RF-08) Servir archivos solo a inscritos/instructor/admin.
- [ ] T-11 (RF-09) `MaterialProgress` y % de avance.

## Fase 3 — Actividades
- [ ] T-12 (RF-10) CRUD de `Activity` para instructor.
- [ ] T-13 (RF-11) Entrega de archivos (`Submission`, `SubmissionFile`) con validaciones.
- [ ] T-14 (RF-12) Lógica de fecha límite y entregas tardías.

## Fase 4 — Calificaciones
- [ ] T-15 (RF-13) Calificar entrega con validación de puntaje máximo.
- [ ] T-16 (RF-16) `GradeHistory` y auditoría.
- [ ] T-17 (RF-14) Vista de notas del estudiante.
- [ ] T-18 (RF-15) Reporte por materia y exportación CSV.

## Fase 5 — Cierre MVP
- [ ] T-19 Panel admin configurado para todos los modelos.
- [ ] T-20 (RNF-03) Pruebas de carga básicas y optimización de consultas (`select_related`).
- [ ] T-21 (RNF-05) Script de respaldo y guía de despliegue.

## Fase 6 — Futuro (móvil)
- [ ] T-22 Exponer API REST con DRF sobre `services/` + JWT.
- [ ] T-23 Documentar API con OpenAPI.
