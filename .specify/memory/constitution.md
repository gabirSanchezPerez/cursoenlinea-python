<!--
Sync Impact Report
Version: sin versión (plantilla) → 1.0.0 (adopción inicial en Spec Kit)
Principios modificados: ninguno
Principios incorporados:
- I. Stack y alcance de plataforma
- II. Despliegue y almacenamiento de archivos
- III. Arquitectura por dominio
- IV. Pruebas primero (NO NEGOCIABLE)
- V. Seguridad y datos
- VI. Migraciones de base de datos
- VII. Calidad y experiencia de uso
- VIII. Desarrollo guiado por especificaciones
Secciones incorporadas: Alcance del producto, Revisión de conformidad y Governance.
Secciones eliminadas: ninguna.
Pendientes: ninguno.
-->

# Constitución de la Plataforma de Cursos en Línea

## Core Principles

### I. Stack y alcance de plataforma

- El backend debe usar Python y la versión LTS vigente de Django. La base de datos debe ser
  MySQL 8 con el motor InnoDB y el juego de caracteres `utf8mb4`.
- La interfaz debe usar plantillas Django y Tailwind CSS. El producto debe ofrecer una web
  responsive y queda excluida la arquitectura SPA. Una app móvil podrá plantearse si el producto
  crece. Adoptar HTMX u otra librería JavaScript requiere registrar la decisión en un ADR.
- Las pruebas deben usar `pytest` y `pytest-django`.

### II. Despliegue y almacenamiento de archivos

- La v1 debe desplegarse en un servidor compartido o propio con almacenamiento en disco local.
  Todo acceso a archivos debe pasar por la capa de almacenamiento de Django, de modo que se pueda
  migrar a S3 mediante un cambio de backend sin reescribir la lógica de la aplicación.
- La v1 debe ejecutar tareas de forma síncrona o con cron. Quedan excluidos Redis, Celery, las
  colas y cualquier otra infraestructura adicional.
- Cada solicitud de acceso a un archivo subido debe comprobar la autorización del usuario.
  Queda prohibido exponer archivos subidos mediante URLs públicas adivinables.

### III. Arquitectura por dominio

- Cada dominio debe tener su propia app Django. La lógica de negocio debe residir en
  `services.py` y las vistas deben limitarse a gestionar la interacción HTTP y delegar la lógica.
- La lógica de negocio debe ser independiente de las plantillas y de `request` para que pueda
  reutilizarse en una API con Django REST Framework si se crea una app móvil.
- Las reglas de permisos deben centralizarse en `permissions.py`.

### IV. Pruebas primero (NO NEGOCIABLE)

- Toda lógica debe seguir el ciclo test-first. Primero se escribe y ejecuta una prueba que falla
  por el comportamiento pendiente, luego se escribe el código mínimo para que pase y, por último,
  se refactoriza con las pruebas en verde.
- El ciclo es obligatorio para modelos con reglas, servicios, permisos, formularios y vistas con
  comportamiento. Las pruebas deben cubrir el 100 % de las reglas de permisos.
- Cada tarea debe contar con pruebas que cubran sus criterios de aceptación. Está prohibido
  desactivar o borrar pruebas para hacer pasar un cambio.
- Antes de cerrar una tarea deben pasar `pytest`, `ruff check .` y `black --check .`.

### V. Seguridad y datos

- La autenticación debe usar Django con Argon2 para el hash de contraseñas. La autorización debe
  comprobar el rol y la pertenencia del recurso. Cada estudiante solo puede acceder a sus propios
  datos y a los recursos que le corresponden.
- Toda carga de archivos debe validar tipo, extensión y tamaño. Los secretos deben proporcionarse
  exclusivamente mediante variables de entorno. La protección CSRF y las cabeceras de seguridad
  deben estar activas.
- Las calificaciones deben tratarse como datos sensibles, con acceso limitado a quienes lo
  requieren y con cambios auditables. El borrado de usuarios, materias y entregas debe ser lógico.

### VI. Migraciones de base de datos

- Todo cambio de esquema debe incorporarse mediante migraciones revisadas. Está prohibido editar
  migraciones ya aplicadas.

### VII. Calidad y experiencia de uso

- Ruff debe comprobar el código y Black debe formatearlo. El código debe escribirse en inglés y
  los textos de interfaz deben escribirse en español y prepararse para internacionalización.
- La interfaz debe diseñarse primero para móvil. Los criterios de aceptación de interfaz deben
  incorporar las comprobaciones básicas de accesibilidad aplicables de WCAG nivel AA.

### VIII. Desarrollo guiado por especificaciones

- El orden de trabajo debe ser constitución → spec → clarificación → plan → tareas →
  implementación. Cada tarea de implementación debe ser trazable a un requisito de la spec.
- Si el código contradice la spec, primero debe corregirse la spec.
- Las decisiones técnicas relevantes deben registrarse como ADR en `docs/adr/`. Toda dependencia
  ajena al plan debe registrarse antes de incorporarse.

## Alcance del producto

La plataforma gestiona materias, estudiantes, materiales de curso, entregas de actividades y
calificaciones. Los materiales pueden ser videos propios, videos de YouTube o documentos.

## Revisión de conformidad

- La revisión del plan debe comprobar su conformidad con los principios de esta constitución y
  la revisión de tareas debe verificar la trazabilidad a los requisitos de la spec.
- La revisión de cada cambio debe verificar los principios aplicables, la cobertura de los
  criterios de aceptación y el resultado de las comprobaciones obligatorias antes del cierre.

## Governance

- Esta constitución rige las especificaciones, los planes, las tareas y la implementación.
- Toda enmienda debe documentar el cambio, su motivo y la fecha, obtener la aprobación de la
  persona responsable del proyecto e identificar cómo se adecuarán los artefactos y el código
  afectados cuando corresponda.
- La versión sigue `MAJOR.MINOR.PATCH`. Se incrementa `MAJOR` al eliminar o redefinir reglas de
  forma incompatible, `MINOR` al añadir principios o secciones o ampliar materialmente las
  reglas, y `PATCH` al aclarar o corregir la redacción sin cambiar obligaciones.
- Cada enmienda debe actualizar la versión y la fecha de última modificación y conservar la
  fecha de ratificación original.

**Version**: 1.0.0 | **Ratified**: 2026-11-30 | **Last Amended**: 2026-11-30
