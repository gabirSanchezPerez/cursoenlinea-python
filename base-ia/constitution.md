# Constitución del Proyecto

Principios no negociables. Toda spec, plan y tarea debe respetarlos.
Cambiar un principio requiere editar este archivo explícitamente (con fecha y motivo en el historial).

## 1. Stack
- Backend: Python 3.12 + Django (LTS vigente).
- Base de datos: MySQL 8, motor InnoDB, charset `utf8mb4`.
- Frontend v1: plantillas Django + Tailwind CSS. Sin SPA. HTMX u otras librerías JS solo con decisión registrada en un ADR.
- Plataforma: solo web (responsive). App móvil solo si el producto crece (ver §3).
- Pruebas: pytest + pytest-django.

## 2. Despliegue y archivos
- Despliegue en servidor compartido o propio, con **almacenamiento en disco local**.
- Todo acceso a archivos pasa por la capa de storage de Django (nunca rutas de disco escritas a mano), para poder migrar a almacenamiento externo (S3) sin reescribir código.
- Sin dependencias de infraestructura adicional en la v1 (no Redis, no Celery, no colas). Las tareas deben ejecutarse de forma síncrona o con comandos programados (cron).
- Los archivos subidos se sirven solo a usuarios autorizados; nunca por URL pública adivinable.

## 3. Arquitectura
- Una app Django por dominio, con lógica de negocio en `services.py` y vistas delgadas.
- La lógica no debe depender de plantillas ni de `request`, para poder reutilizarla en una API (Django REST Framework) si se crea la app móvil.
- Permisos centralizados en `permissions.py`.

## 4. Pruebas (test-first obligatorio)
- **Toda lógica se desarrolla test-first**: primero una prueba que falla, luego el código mínimo que la hace pasar, luego refactor.
- Aplica a modelos con reglas, servicios, permisos, formularios y vistas con comportamiento.
- Ninguna tarea se considera terminada sin pruebas que cubran sus criterios de aceptación.
- Las reglas de permisos (quién ve/hace qué) se prueban al 100 %.
- No se desactivan ni se borran pruebas para hacer pasar un cambio.
- Todo debe pasar localmente (`pytest`, `ruff`, `black --check`) antes de dar una tarea por hecha.

## 5. Seguridad y datos
- Autenticación de Django; contraseñas con hash robusto (Argon2).
- Autorización por rol y por pertenencia: un estudiante solo accede a lo suyo.
- Validar tipo, extensión y tamaño de todo archivo subido.
- Secretos solo en variables de entorno; CSRF y cabeceras seguras activos.
- Calificaciones = datos sensibles: acceso mínimo y cambios auditables.
- Borrado lógico para usuarios, materias y entregas.

## 6. Base de datos
- Todo cambio de esquema mediante migraciones revisadas; nunca editar migraciones ya aplicadas.

## 7. Calidad y UX
- Estilo: ruff + black. Nombres de código en inglés; textos de interfaz en español (preparados para i18n).
- Interfaz mobile-first y accesible (WCAG AA básico).

## 8. Proceso SDD
- Orden: constitución → spec → clarificación → plan → tareas → implementación.
- Nada se implementa si no está trazado a un requisito de la spec.
- Si el código y la spec se contradicen, se corrige primero la spec.
- Las decisiones técnicas relevantes se registran en `docs/adr/`.
- No se agregan dependencias fuera del plan sin registrarlas.

## Historial
- v1.0 — Constitución inicial: Django + Tailwind, MySQL, disco local, test-first.
