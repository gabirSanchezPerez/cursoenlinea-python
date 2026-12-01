---
description: "Tareas de implementación de la plataforma web de cursos en línea"
---

# Tasks: Plataforma web de cursos en línea

**Input** — [Especificación](spec.md), [plan](plan.md), [modelo de datos](data-model.md), [contrato web](contracts/web.md), [investigación](research.md) y [guía de validación](quickstart.md).

**Tests** — Cada par consta de una tarea de prueba y una de implementación. Escribir y ejecutar la prueba primero. Confirmar que falla por la capacidad pendiente y guardar el rojo en el commit local de prueba. La siguiente tarea añade el código mínimo, repite la prueba y refactoriza con la suite en verde. Ejecutar pytest, Ruff y Black antes de marcar como completadas las tareas del par. En la preparación, utilizar unittest hasta configurar pytest y ejecutar las tres comprobaciones al cerrar la fase. Revisar las migraciones en MySQL 8.4 y conservar las migraciones aplicadas.

## Format: `[ID] [P?] [Story] Description`

- `[P]` identifica pares que pueden avanzar juntos después de sus dependencias, en archivos disjuntos. Cada implementación depende de su propio rojo. Integrar cada par en verde. Cada tarea corresponde a un commit.
- `[US1]` a `[US5]` identifican las historias de la especificación. Las rutas son relativas a la raíz del proyecto.
- La versión entrega avisos dentro de la plataforma en la primera calificación y en cada corrección.

## Phase 1 — Preparación del proyecto

**Objetivo** — Arrancar Django en Windows y validar configuración, MySQL, calidad y CSS.

**Prueba independiente** — Ejecutar los checks y el build de Windows. Confirmar MySQL con SELECT 1, los perfiles dev/prod y el CSS generado. Aplicar la primera migración en Fase 2, después de registrar AUTH_USER_MODEL.

### Pares test-first

- [X] T001 [FR-012] Prueba en rojo. Caracterizar con unittest el arranque del proyecto, WSGI y check de Django; comprobar que el punto de entrada falta al iniciar. Archivos — `tests/setup/test_bootstrap.py`. Ejecutar el primer rojo con `py -3.12 -m unittest discover -s tests/setup -p test_bootstrap.py`.
- [X] T002 [FR-012] Implementación. Crear el proyecto Django, declarar dependencias de ejecución y registrar la raíz de rutas. Archivos — `manage.py`, `config/__init__.py`, `config/wsgi.py`, `config/urls.py`, `config/settings/__init__.py`, `config/settings/base.py`, `requirements/base.txt`. Depende de T001.
- [X] T003 [FR-006, FR-012] Prueba en rojo. Probar lectura de variables, separación dev/prod y rechazo de arranque prod sin secreto o hosts. Archivos — `tests/setup/test_settings.py`. Depende de T002. Usar unittest hasta cerrar la configuración de pytest.
- [X] T004 [FR-006, FR-012] Implementación. Separar settings, parametrizar entorno, ISO/zona de fechas, staticfiles y endurecer sesiones, CSRF, HTTPS y proxy de confianza. Archivos — `config/settings/base.py`, `config/settings/dev.py`, `config/settings/prod.py`, `manage.py`, `config/wsgi.py`, `.gitignore`. Depende de T003.
- [X] T005 [P] [FR-007, FR-009, FR-011] Prueba en rojo. Probar configuración MySQL y SELECT 1 en el servicio local, charset y modo estricto, sin crear tablas. Archivos — `tests/setup/test_mysql_connection.py`. Depende de T004. Usar unittest hasta cerrar la configuración de pytest.
- [X] T006 [P] [FR-007, FR-009, FR-011] Implementación. Configurar MySQL 8 compatible con Django, mysqlclient, InnoDB, utf8mb4, modo estricto y READ COMMITTED; documentar variables para desarrollo. Archivos — `config/settings/base.py`, `docs/desarrollo-mysql.md`. Depende de T005.
- [X] T007 [P] [FR-012] Prueba en rojo. Probar que pytest descubre las pruebas, pytest-django carga settings y los comandos Ruff/Black aceptan archivos conformes y rechazan sus muestras inválidas. Archivos — `tests/setup/test_toolchain.py`. Depende de T004. Usar unittest hasta cerrar la configuración de pytest.
- [X] T008 [P] [FR-012] Implementación. Configurar pytest-django, coverage.py con ramas, Playwright de desarrollo, Ruff y Black con dependencias fijadas. Archivos — `pyproject.toml`, `requirements/dev.txt`. Depende de T007.
- [X] T009 [P] [FR-012] Prueba en rojo. Probar en PowerShell la detección de clases literales, verificación SHA-256 y generación del CSS estático. Archivos — `tests/setup/test_tailwind_build.py`. Depende de T004. Usar unittest hasta cerrar la configuración de pytest.
- [X] T010 [P] [FR-012] Implementación. Fijar Tailwind 4.3.5 y su hash, crear build/watch de Windows y entregar el CSS minificado. Archivos — `assets/css/input.css`, `scripts/build-css.ps1`, `static/css/app.css`. Depende de T009.

## Phase 2 — Fundamentos compartidos

**Objetivo** — Establecer el usuario personalizado, sesiones, un punto de entrada para las políticas y el almacenamiento privado.

**Prueba independiente** — Migrar una base MySQL vacía, iniciar sesión con una cuenta activa, comprobar que una cuenta inactiva se rechaza y almacenar/leer un archivo de prueba mediante Storage en una raíz privada.

### Pares test-first

- [X] T011 [FR-003, FR-006] Prueba en rojo. Probar en MySQL la migración inicial intercambiable, las restricciones de usuario, los tres roles y el hash Argon2. Archivos — `tests/integration/test_user_model.py`. Depende de T006, T008.
- [X] T012 [FR-003, FR-006] Implementación. Crear User y su gestor; registrar AUTH_USER_MODEL y Argon2 antes de aplicar la primera migración. Archivos — `apps/__init__.py`, `apps/accounts/__init__.py`, `apps/accounts/apps.py`, `apps/accounts/models.py`, `apps/accounts/managers.py`, `apps/accounts/migrations/__init__.py`, `apps/accounts/migrations/0001_initial.py`, `config/settings/base.py`. Depende de T011. Modelo — [data-model.md](data-model.md#user) para `User.id`, `User.username`, `User.first_name`, `User.last_name`, `User.email`, `User.password`, `User.last_login`, `User.date_joined`, `User.is_active`, `User.is_staff`, `User.is_superuser`, `User.role`.
- [X] T013 [P] [FR-003, FR-006] Prueba en rojo. Parametrizar las ramas para anónimo, administrador, docente, estudiante y cuenta desactivada. Archivos — `tests/permissions/test_account_permissions.py`. Depende de T012.
- [X] T014 [P] [FR-003, FR-006] Implementación. Centralizar los predicados de cuenta activa y rol que consumen las políticas de dominio; mantener la política independiente de request. Archivos — `apps/accounts/permissions.py`. Depende de T013.
- [X] T015 [P] [FR-006, FR-008] Prueba en rojo. Probar con raíz temporal guardar, abrir, medir y borrar vía backend privado; comprobar rutas, claves generadas y separación frente a estáticos. Archivos — `tests/unit/test_private_storage.py`. Depende de T012.
- [X] T016 [P] [FR-006, FR-008] Implementación. Configurar el alias private, raíz y temporales privados, prefijos de dominio y adaptador basado en Django Storage. Archivos — `config/settings/base.py`, `config/settings/dev.py`, `config/settings/prod.py`, `apps/materials/__init__.py`, `apps/materials/storage.py`. Depende de T015.
- [X] T017 [FR-003, FR-006, FR-012] Prueba en rojo. Verificar contrato de inicio/cierre, CSRF y rechazo de una sesión de cuenta desactivada. Archivos — `tests/web/test_session_contract.py`. Depende de T014, T016, T010.
- [X] T018 [FR-003, FR-006, FR-012] Implementación. Conectar sesión Django y las rutas del contrato; crear plantilla base y formulario accesible de login. Archivos — `apps/accounts/urls.py`, `config/urls.py`, `templates/base.html`, `templates/registration/login.html`. Depende de T017.

## Phase 3 — US1 · Publicar materias, materiales y actividades (P1)

**Objetivo** — El administrador crea y asigna materias. El docente asignado prepara y publica cada elemento de forma independiente.

**Prueba independiente** — Con fixtures de dos docentes y un estudiante inscrito, crear una materia, los tres materiales y una actividad. Publicar por separado y comprobar visibilidad con matriz de borradores, acceso directo y docente no asignado.

### Pares test-first

- [X] T019 [US1] [FR-001, FR-005, FR-006] Prueba en rojo. Comprobar los campos, restricciones e índices de materia/asignación en MySQL, junto con conservación de referencias tras baja lógica. Archivos — `tests/integration/test_subject_models.py`. Depende de T018.
- [X] T020 [US1] [FR-001, FR-005, FR-006] Implementación. Crear la app courses y sus modelos de materia y asignación con migración revisada. Archivos — `apps/courses/__init__.py`, `apps/courses/apps.py`, `apps/courses/models.py`, `apps/courses/migrations/__init__.py`, `apps/courses/migrations/0001_initial.py`, `config/settings/base.py`. Depende de T019. Modelo — [data-model.md](data-model.md#subject) para `Subject.id`, `Subject.title`, `Subject.description`, `Subject.created_by`, `Subject.created_at`, `Subject.updated_at`, `Subject.published_at`, `Subject.deleted_at`. [data-model.md](data-model.md#teachingassignment) para `TeachingAssignment.id`, `TeachingAssignment.subject`, `TeachingAssignment.teacher`, `TeachingAssignment.assigned_by`, `TeachingAssignment.assigned_at`, `TeachingAssignment.revoked_at`.
- [X] T021 [US1] [FR-002, FR-005, FR-008] Prueba en rojo. Verificar con migraciones MySQL las combinaciones válidas e inválidas de YouTube y archivos propios, tamaños e índices. Archivos — `tests/integration/test_material_model.py`. Depende de T020.
- [X] T022 [US1] [FR-002, FR-005, FR-008] Implementación. Crear y registrar Material con publicación propia y checks de tipo, campos y tamaño. Archivos — `apps/materials/apps.py`, `apps/materials/models.py`, `apps/materials/migrations/__init__.py`, `apps/materials/migrations/0001_initial.py`, `config/settings/base.py`. Depende de T021. Modelo — [data-model.md](data-model.md#material) para `Material.id`, `Material.subject`, `Material.created_by`, `Material.title`, `Material.kind`, `Material.youtube_id`, `Material.created_at`, `Material.updated_at`, `Material.published_at`, `Material.storage_key`, `Material.original_name`, `Material.content_type`, `Material.size_bytes`, `Material.sha256`.
- [X] T023 [US1] [FR-001, FR-005, FR-007] Prueba en rojo. Verificar con MySQL plazo obligatorio, relación, estado de publicación e índices de Activity. Archivos — `tests/integration/test_activity_model.py`. Depende de T022.
- [X] T024 [US1] [FR-001, FR-005, FR-007] Implementación. Crear Activity con plazo y publicación propios, y preparar su migración. Archivos — `apps/activities/__init__.py`, `apps/activities/apps.py`, `apps/activities/models.py`, `apps/activities/migrations/__init__.py`, `apps/activities/migrations/0001_initial.py`, `config/settings/base.py`. Depende de T023. Modelo — [data-model.md](data-model.md#activity) para `Activity.id`, `Activity.subject`, `Activity.created_by`, `Activity.title`, `Activity.instructions`, `Activity.due_at`, `Activity.created_at`, `Activity.updated_at`, `Activity.published_at`.
- [X] T025 [US1] [FR-004, FR-005, FR-006] Prueba en rojo. Probar unicidad de pareja, fechas y actor de revocación bajo MySQL. Archivos — `tests/integration/test_enrollment_model.py`. Depende de T024.
- [X] T026 [US1] [FR-004, FR-005, FR-006] Implementación. Crear Enrollment para sembrar inscripciones antes de que US2 exponga sus operaciones. Archivos — `apps/enrollments/__init__.py`, `apps/enrollments/apps.py`, `apps/enrollments/models.py`, `apps/enrollments/migrations/__init__.py`, `apps/enrollments/migrations/0001_initial.py`, `config/settings/base.py`. Depende de T025. Modelo — [data-model.md](data-model.md#enrollment) para `Enrollment.id`, `Enrollment.subject`, `Enrollment.student`, `Enrollment.granted_by`, `Enrollment.granted_at`, `Enrollment.revoked_at`, `Enrollment.revoked_by`.
- [X] T027 [P] [US1] [FR-001, FR-005, FR-006] Prueba en rojo. Parametrizar permisos de crear/asignar/publicar respecto a rol, asignación, inactividad, borrado y publicación. Comprobar transiciones de los tres recursos. Archivos — `tests/permissions/test_publication_permissions.py`, `tests/integration/test_publication_services.py`. Depende de T026.
- [X] T028 [P] [US1] [FR-001, FR-005, FR-006] Implementación. Implementar creación/asignación de materia, publicación individual y políticas de ámbito para publicar y organizar elementos. Archivos — `apps/courses/permissions.py`, `apps/courses/services.py`, `apps/materials/permissions.py`, `apps/activities/permissions.py`, `apps/activities/services.py`. Depende de T027.
- [X] T029 [P] [US1] [FR-002, FR-008] Prueba en rojo. Probar validación por categoría, firma, extensión, estructuras anómalas, tamaño máximo exacto y limpieza de temporales sin escritura definitiva. Archivos — `tests/unit/test_upload_validation.py`. Depende de T026.
- [X] T030 [P] [US1] [FR-002, FR-008] Implementación. Implementar validación y spool privado acotado con un archivo por formulario, límites exactos, lectura estructural limitada y Pillow para imágenes. Archivos — `apps/materials/validators.py`, `apps/materials/upload_handlers.py`. Depende de T029. Modelo — [data-model.md](data-model.md#material) para `Material.kind`, `Material.storage_key`, `Material.original_name`, `Material.content_type`, `Material.size_bytes`, `Material.sha256`.
- [ ] T031 [US1] [FR-001, FR-002, FR-008] Prueba en rojo. Probar creación de los tres tipos, validación del ID y URL de YouTube y compensación de archivo tras error SQL. Archivos — `tests/unit/test_youtube_id.py`, `tests/integration/test_material_creation.py`. Depende de T028, T030.
- [ ] T032 [US1] [FR-001, FR-002, FR-008] Implementación. Implementar normalización de ID, persistencia de metadatos y creación de materiales autorizados. Reutilizar validadores y Storage. Archivos — `apps/materials/youtube.py`, `apps/materials/services.py`. Depende de T031. Modelo — [data-model.md](data-model.md#material) para `Material.kind`, `Material.youtube_id`, `Material.storage_key`, `Material.original_name`, `Material.content_type`, `Material.size_bytes`, `Material.sha256`.
- [ ] T033 [US1] [FR-001, FR-002, FR-005, FR-008] Prueba en rojo. Probar contrato de gestión docente/administrativa: GET/POST, errores y publicación independiente con una inscripción de fixture. En las rutas multipart con CSRF activo, subir archivos válidos al límite por categoría y rechazar un byte adicional sin dejar temporales ni registros. Archivos — `tests/web/test_authoring_contract.py`. Depende de T032.
- [ ] T034 [US1] [FR-001, FR-002, FR-005, FR-008] Implementación. Publicar pantallas de gestión y publicar cada recurso con formularios y vistas delgadas. Conectar el manejador privado a la carga de materiales antes de procesar el multipart, manteniendo CSRF activo. Archivos — `apps/courses/forms.py`, `apps/courses/views.py`, `apps/courses/urls.py`, `apps/materials/forms.py`, `apps/activities/forms.py`, `config/urls.py`, `templates/courses/manage_subjects.html`, `templates/courses/teach_subject.html`, `templates/courses/author_form.html`. Depende de T033.
- [ ] T035 [US1] [FR-005, FR-006] Prueba en rojo. Probar en una materia de fixture el acceso del estudiante a la ficha y la exclusión de borradores, de otros estudiantes y de cuentas inactivas. Archivos — `tests/permissions/test_catalog_permissions.py`, `tests/web/test_subject_preview.py`. Depende de T032.
- [ ] T036 [US1] [FR-005, FR-006] Implementación. Agregar detalle autorizable de materia e incluir solo elementos publicados; validar la misma política para coincidencia de listados y objeto. Archivos — `apps/courses/permissions.py`, `apps/courses/queries.py`, `apps/courses/views.py`, `apps/courses/urls.py`, `templates/courses/subject_detail.html`. Depende de T035.
- [ ] T037 [US1] [FR-002, FR-005, FR-006] Prueba en rojo. Comprobar que un alumno inscrito puede abrir un archivo publicado y que los borradores, revocaciones y peticiones de actores ajenos obtienen denegación sin bytes. Archivos — `tests/permissions/test_material_publication_access.py`, `tests/web/test_published_material.py`. Depende de T034, T036.
- [ ] T038 [US1] [FR-002, FR-005, FR-006] Implementación. Enlazar en el detalle un archivo publicado servido por vista autorizada y un enlace construido desde el ID de YouTube. Dejar el procesamiento de rangos y el reproductor embebido para US3. Archivos — `apps/materials/permissions.py`, `apps/materials/views.py`, `apps/materials/urls.py`, `config/urls.py`, `templates/courses/subject_detail.html`. Depende de T037. Modelo — [data-model.md](data-model.md#material) para `Material.published_at`, `Material.storage_key`, `Material.youtube_id`.
- [ ] T039 [US1] [FR-005, FR-006] Prueba en rojo. Ejecutar la baja lógica de una materia publicada y comprobar fecha de baja, conservación de asignaciones, inscripciones y materiales, y exclusión de la ficha y descargas ordinarias. Archivos — `tests/integration/test_subject_soft_delete.py`. Depende de T038.
- [ ] T040 [US1] [FR-005, FR-006] Implementación. Crear el servicio interno que registra la baja lógica de la materia y conserva sus relaciones. Aplicar la exclusión mediante las políticas de acceso. Archivos — `apps/courses/services.py`, `apps/courses/permissions.py`, `apps/materials/permissions.py`. Depende de T039. Modelo — [data-model.md](data-model.md#subject) para `Subject.deleted_at`.

## Phase 4 — US2 · Gestionar estudiantes y acceso (P1)

**Objetivo** — El administrador gestiona cuentas y el docente asignado puede conceder y retirar acceso.

**Prueba independiente** — Crear y editar al estudiante, desactivar y reactivar preservando el historial de prueba. Con dos materias, conceder y retirar acceso como docente asignado y verificar que otro docente queda bloqueado.

### Pares test-first

- [ ] T041 [P] [US2] [FR-003, FR-006] Prueba en rojo. Probar las cuatro operaciones y sus ramas de permiso, incluido que el cambio de estado preserve referencias y que docentes y estudiantes carezcan de acceso administrativo. Archivos — `tests/permissions/test_student_management_permissions.py`, `tests/integration/test_student_management.py`. Depende de T040.
- [ ] T042 [P] [US2] [FR-003, FR-006] Implementación. Implementar alta, edición, desactivación y reactivación de estudiantes. Mantener el control de acceso en accounts/permissions.py. Archivos — `apps/accounts/permissions.py`, `apps/accounts/services.py`. Depende de T041. Modelo — [data-model.md](data-model.md#user) para `User.username`, `User.is_active`, `User.role`.
- [ ] T043 [P] [US2] [FR-004, FR-006] Prueba en rojo. Probar concesión, revocación, reactivación, bloqueo por asignación y la negativa del administrador de cuentas sin permiso docente. Archivos — `tests/permissions/test_enrollment_permissions.py`, `tests/integration/test_enrollment_services.py`. Depende de T040.
- [ ] T044 [P] [US2] [FR-004, FR-006] Implementación. Implementar permisos y transiciones de Enrollment con bloqueo y reutilización de fila. Archivos — `apps/enrollments/permissions.py`, `apps/enrollments/services.py`. Depende de T043. Modelo — [data-model.md](data-model.md#enrollment) para `Enrollment.subject`, `Enrollment.student`, `Enrollment.granted_by`, `Enrollment.granted_at`, `Enrollment.revoked_at`, `Enrollment.revoked_by`.
- [ ] T045 [P] [US2] [FR-003, FR-006, FR-012] Prueba en rojo. Verificar los formularios, CSRF, redirección, errores y acceso tras desactivar o reactivar usando sesiones separadas. Archivos — `tests/web/test_student_management_contract.py`. Depende de T042, T044.
- [ ] T046 [P] [US2] [FR-003, FR-006, FR-012] Implementación. Agregar pantallas y rutas de gestión de estudiantes al módulo de cuentas. Archivos — `apps/accounts/forms.py`, `apps/accounts/views.py`, `apps/accounts/urls.py`, `templates/accounts/student_list.html`, `templates/accounts/student_form.html`. Depende de T045.
- [ ] T047 [P] [US2] [FR-004, FR-005, FR-006] Prueba en rojo. Verificar POST de concesión/retiro y acceso a la materia antes y después del cambio, con otros actores y permisos. Archivos — `tests/web/test_enrollment_contract.py`. Depende de T042, T044.
- [ ] T048 [P] [US2] [FR-004, FR-005, FR-006] Implementación. Enlazar el contrato de accesos de la materia con el servicio y su formulario. Archivos — `apps/enrollments/forms.py`, `apps/enrollments/views.py`, `apps/courses/urls.py`, `templates/courses/teach_enrollments.html`. Depende de T047.

## Phase 5 — US3 · Consultar contenidos de una materia (P1)

**Objetivo** — Mostrar catálogo autorizado y reproducir material privado o embebido con controles de acceso.

**Prueba independiente** — Sembrar una materia publicada con video propio, documento y YouTube, y dos estudiantes. Probar visibilidad selectiva, saltos en el MP4, revocación entre rangos y el mensaje de YouTube no disponible.

### Pares test-first

- [ ] T049 [P] [US3] [FR-005, FR-006, FR-012] Prueba en rojo. Verificar lista y detalle solo para inscripciones vigentes, estados publicados y cuenta activa; plantar archivos y enlaces en borrador para cubrir intentos directos. Archivos — `tests/web/test_catalog_contract.py`. Depende de T046, T048.
- [ ] T050 [P] [US3] [FR-005, FR-006, FR-012] Implementación. Agregar catálogo del estudiante y enlaces de consulta al detalle, con filtros y controles accesibles. Archivos — `apps/courses/queries.py`, `apps/courses/views.py`, `apps/courses/urls.py`, `templates/courses/catalog.html`, `templates/courses/subject_detail.html`. Depende de T049.
- [ ] T051 [P] [US3] [FR-005, FR-006] Prueba en rojo. Comprobar GET, HEAD, 206 en rangos explícito, abierto y sufijo, 416, If-Range, ignorar multirangos, longitud y cierre del descriptor. Archivos — `tests/unit/test_private_ranges.py`. Depende de T046, T048.
- [ ] T052 [P] [US3] [FR-005, FR-006] Implementación. Crear adaptador HTTP reusable para GET/HEAD privado y rangos simples por Storage, con ETag de contenido y cabeceras del contrato. Archivos — `apps/materials/http_files.py`. Depende de T051.
- [ ] T053 [P] [US3] [FR-002, FR-005, FR-012] Prueba en rojo. Simular en navegador onError 100/101/150 y fallos temporales; comprobar tarjeta, anuncio accesible y resto del contenido. Archivos — `tests/browser/test_youtube_player.py`. Depende de T046, T048. En esta prueba montar la plantilla en una ruta de prueba e inyectar una API IFrame simulada.
- [ ] T054 [P] [US3] [FR-002, FR-005, FR-012] Implementación. Implementar iframe con ID, origin y adaptador API oficial; dejar la tarjeta visible con el mensaje aprobado y CSP/referrer según ADR. Archivos — `templates/materials/youtube.html`, `static/js/youtube-player.js`, `config/settings/prod.py`. Depende de T053.
- [ ] T055 [US3] [FR-005, FR-006] Prueba en rojo. Probar descargas directas con matriz de permisos, metadatos en denegación, revocación entre rangos y reproducir y hacer seek en navegador con un MP4 de referencia. Simular un fallo de reproducción del video propio y comprobar el mensaje y el acceso al resto de los materiales. Archivos — `tests/permissions/test_material_download_permissions.py`, `tests/web/test_material_download_contract.py`, `tests/browser/test_private_video.py`. Depende de T050, T052, T054.
- [ ] T056 [US3] [FR-005, FR-006] Implementación. Integrar rangos del video privado y reproductor de YouTube en las vistas autorizadas del catálogo. Escuchar el evento de error del video propio y mostrar «No se pudo reproducir este video» en la tarjeta visible. Archivos — `apps/materials/permissions.py`, `apps/materials/views.py`, `templates/courses/subject_detail.html`, `templates/materials/file.html`, `static/js/private-video.js`. Depende de T055. Modelo — [data-model.md](data-model.md#material) para `Material.storage_key`, `Material.content_type`, `Material.size_bytes`, `Material.sha256`.

## Phase 6 — US4 · Entregar una actividad (P2)

**Objetivo** — Aceptar una entrega válida por estudiante y actividad dentro del plazo y proteger el archivo.

**Prueba independiente** — Con una materia y una actividad publicadas, probar un archivo admitido, un intento inválido que deja el cupo libre, una carrera de dos solicitudes, una entrega tardía y la descarga privada.

### Pares test-first

- [ ] T057 [US4] [FR-006, FR-007, FR-008] Prueba en rojo. Comprobar unicidad incondicional, tamaño, persistencia y protección de referencias en MySQL, incluso tras borrado lógico. Archivos — `tests/integration/test_submission_model.py`. Depende de T056.
- [ ] T058 [US4] [FR-006, FR-007, FR-008] Implementación. Crear Submission con migración revisada y su metadato de archivo privado. Archivos — `apps/activities/models.py`, `apps/activities/migrations/0002_submission.py`. Depende de T057. Modelo — [data-model.md](data-model.md#submission) para `Submission.id`, `Submission.activity`, `Submission.student`, `Submission.submitted_at`, `Submission.deleted_at`, `Submission.storage_key`, `Submission.original_name`, `Submission.content_type`, `Submission.size_bytes`, `Submission.sha256`.
- [ ] T059 [P] [US4] [FR-006] Prueba en rojo. Probar autorización y revocación para GET y HEAD de una entrega por titular, docente, anónimo y otros actores. Comprobar el contrato y baja lógica. Archivos — `tests/permissions/test_submission_file_permissions.py`, `tests/web/test_submission_file_contract.py`. Depende de T058.
- [ ] T060 [P] [US4] [FR-006] Implementación. Conectar la descarga GET/HEAD en su ruta privada y su política en permissions.py reutilizando el adaptador de Storage. Archivos — `apps/activities/permissions.py`, `apps/activities/files.py`, `apps/activities/urls.py`, `config/urls.py`. Depende de T059.
- [ ] T061 [P] [US4] [FR-007, FR-008, FR-012] Prueba en rojo. Probar formulario de un archivo, casos sin archivo, varios archivos, límites y etiquetas en español. Archivos — `tests/unit/test_submission_form.py`. Depende de T058.
- [ ] T062 [P] [US4] [FR-007, FR-008, FR-012] Implementación. Crear el formulario de entrega reutilizando validación de cargas por categoría. Archivos — `apps/activities/forms.py`. Depende de T061.
- [ ] T063 [US4] [FR-006, FR-007, FR-008] Prueba en rojo. Probar plazo exacto y tardío, duplicados por concurrencia en MySQL, autorización antes de aceptar y compensación de archivos tras rollback. Usar reloj controlado y conexiones independientes. Archivos — `tests/permissions/test_submission_create_permissions.py`, `tests/integration/test_submission_service.py`. Depende de T058, T060.
- [ ] T064 [US4] [FR-006, FR-007, FR-008] Implementación. Implementar aceptación transaccional con revalidación de permisos y plazo, Storage y bloqueo de inscripción con unicidad final. Archivos — `apps/activities/permissions.py`, `apps/activities/services.py`. Depende de T063. Modelo — [data-model.md](data-model.md#activity) para `Activity.due_at`, `Activity.published_at`. [data-model.md](data-model.md#submission) para `Submission.activity`, `Submission.student`, `Submission.submitted_at`, `Submission.deleted_at`, `Submission.storage_key`, `Submission.size_bytes`.
- [ ] T065 [US4] [FR-006, FR-007, FR-008, FR-012] Prueba en rojo. Probar contrato de detalle y POST multipart, incluyendo CSRF activo, un archivo válido por formato en el límite y rechazo por un byte adicional. Verificar limpieza del temporal, ausencia de registro y que el rechazo deja disponible el único intento válido. Archivos — `tests/web/test_submission_contract.py`. Depende de T064, T060, T062.
- [ ] T066 [US4] [FR-006, FR-007, FR-008, FR-012] Implementación. Conectar detalle, formulario y descarga de entrega con rutas y plantillas accesibles. Activar el manejador privado para la entrega antes de procesar el multipart, manteniendo CSRF activo. Archivos — `apps/activities/views.py`, `apps/activities/urls.py`, `templates/activities/activity_detail.html`, `templates/activities/submit.html`, `templates/courses/subject_detail.html`. Depende de T065.
- [ ] T067 [US4] [FR-006, FR-007] Prueba en rojo. Ejecutar la baja lógica de una entrega y comprobar fecha de baja, conservación del archivo y sus referencias, denegación de la descarga y que permanece ocupada la única entrega válida. Archivos — `tests/integration/test_submission_soft_delete.py`. Depende de T066.
- [ ] T068 [US4] [FR-006, FR-007] Implementación. Crear el servicio interno de baja lógica de la entrega sin eliminar el archivo ni liberar la restricción de unicidad. Aplicar la exclusión mediante la política de descarga. Archivos — `apps/activities/services.py`, `apps/activities/permissions.py`. Depende de T067. Modelo — [data-model.md](data-model.md#submission) para `Submission.deleted_at`, `Submission.activity`, `Submission.student`, `Submission.storage_key`.

## Phase 7 — US5 · Registrar y consultar calificaciones (P2)

**Objetivo** — Guardar y corregir notas, registrar la auditoría y publicar avisos privados en la plataforma.

**Prueba independiente** — Sembrar una entrega. El docente asignado guarda 8.5 y corrige con motivo. El estudiante ve su nota y recibe un aviso por evento. Verificar límites, historial, revisión concurrente y aislamiento de privilegios.

### Pares test-first

- [ ] T069 [US5] [FR-009, FR-011] Prueba en rojo. Comprobar en MySQL la unicidad por entrega, escala en décimas, revisiones y estructura de eventos de nota y corrección. Archivos — `tests/integration/test_grade_model.py`. Depende de T068.
- [ ] T070 [US5] [FR-009, FR-011] Implementación. Crear la app grades con Grade y GradeEvent y revisar las restricciones de la primera migración. Archivos — `apps/grades/__init__.py`, `apps/grades/apps.py`, `apps/grades/models.py`, `apps/grades/migrations/__init__.py`, `apps/grades/migrations/0001_initial.py`, `config/settings/base.py`. Depende de T069. Modelo — [data-model.md](data-model.md#grade) para `Grade.id`, `Grade.submission`, `Grade.value_tenths`, `Grade.revision`, `Grade.created_at`, `Grade.updated_at`. [data-model.md](data-model.md#gradeevent) para `GradeEvent.id`, `GradeEvent.grade`, `GradeEvent.actor`, `GradeEvent.revision`, `GradeEvent.kind`, `GradeEvent.old_value_tenths`, `GradeEvent.new_value_tenths`, `GradeEvent.reason`, `GradeEvent.occurred_at`.
- [ ] T071 [P] [US5] [FR-010] Prueba en rojo. Comprobar unicidad del aviso por evento, relación del destinatario e índice de listado. Archivos — `tests/integration/test_grade_notice_model.py`. Depende de T070.
- [ ] T072 [P] [US5] [FR-010] Implementación. Crear GradeNotice con migración revisada para avisos internos y búsqueda por titular. Archivos — `apps/grades/models.py`, `apps/grades/migrations/0002_gradenotice.py`. Depende de T071. Modelo — [data-model.md](data-model.md#gradenotice) para `GradeNotice.id`, `GradeNotice.event`, `GradeNotice.recipient`, `GradeNotice.created_at`.
- [ ] T073 [P] [US5] [FR-006, FR-009, FR-010, FR-011] Prueba en rojo. Cubrir todas las ramas para registrar, corregir, ver historial, consultar nota y leer aviso. Negar actor inactivo, otro titular, administrador sin asignación y docente ajeno. Archivos — `tests/permissions/test_grade_permissions.py`. Depende de T070.
- [ ] T074 [P] [US5] [FR-006, FR-009, FR-010, FR-011] Implementación. Centralizar permisos de calificación, corrección, auditoría y consulta académica por titular. Archivos — `apps/grades/permissions.py`. Depende de T073.
- [ ] T075 [US5] [FR-009, FR-010, FR-011] Prueba en rojo. Probar precisión y límites, motivo obligatorio, conflictos de revisión, rollback y un aviso por cada evento confirmado. Archivos — `tests/integration/test_grade_transactions.py`. Depende de T072, T074.
- [ ] T076 [US5] [FR-009, FR-010, FR-011] Implementación. Guardar nota, evento y aviso en la misma transacción, validar escala antes de convertir y bloquear la edición concurrente. Archivos — `apps/grades/services.py`. Depende de T075. Modelo — [data-model.md](data-model.md#grade) para `Grade.submission`, `Grade.value_tenths`, `Grade.revision`. [data-model.md](data-model.md#gradeevent) para `GradeEvent.kind`, `GradeEvent.revision`, `GradeEvent.old_value_tenths`, `GradeEvent.new_value_tenths`, `GradeEvent.reason`. [data-model.md](data-model.md#gradenotice) para `GradeNotice.event`, `GradeNotice.recipient`.
- [ ] T077 [P] [US5] [FR-009, FR-011, FR-012] Prueba en rojo. Probar formularios y contrato docente con CSRF, motivo, revisión obsoleta e historial aislado por asignación. Usar RequestFactory hasta integrar el URLConf. Archivos — `tests/web/test_grading_contract.py`. Depende de T076.
- [ ] T078 [P] [US5] [FR-009, FR-011, FR-012] Implementación. Conectar la pantalla docente de calificación e historial al servicio. Archivos — `apps/grades/forms.py`, `apps/grades/teaching_views.py`, `templates/grades/grade_form.html`, `templates/grades/grade_history.html`. Depende de T077.
- [ ] T079 [P] [US5] [FR-005, FR-010, FR-012] Prueba en rojo. Probar consulta inmediata, estado pendiente y avisos de alta/corrección aislados entre dos estudiantes. Usar RequestFactory hasta integrar el URLConf. Archivos — `tests/web/test_student_grades_contract.py`. Depende de T076.
- [ ] T080 [P] [US5] [FR-005, FR-010, FR-012] Implementación. Crear vistas y pantallas privadas para notas y avisos con consultas filtradas por titular. Archivos — `apps/grades/queries.py`, `apps/grades/student_views.py`, `templates/grades/student_grades.html`, `templates/grades/student_notices.html`. Depende de T079.
- [ ] T081 [US5] [FR-009, FR-010, FR-011] Prueba en rojo. Recorrer ambos contratos publicados desde el navegador con dos actores y verificar resolución de rutas, auditoría y avisos. Archivos — `tests/browser/test_grade_journey.py`. Depende de T078, T080. Las pruebas de vistas por separado usan llamadas directas con RequestFactory o patrones de URL de prueba en esos archivos hasta integrar las rutas.
- [ ] T082 [US5] [FR-009, FR-010, FR-011] Implementación. Integrar las rutas del contrato de notas e historial y conectar navegación. Archivos — `apps/grades/urls.py`, `config/urls.py`, `templates/base.html`. Depende de T081.

## Phase 8 — Pulido y aspectos transversales

**Objetivo** — Verificar integridad de auditoría, accesibilidad, costo de consultas, operación compartida y recuperación.

**Prueba independiente** — Pasar pruebas y linters, demostrar cobertura del 100 % de permisos y ejecutar quickstart en dev y validación en el hosting de despliegue.

### Pares test-first

- [ ] T083 [P] [FR-009, FR-011] Prueba en rojo. Probar que las operaciones ordinarias son de solo lectura sobre eventos ya registrados y que auditoría y notas quedan fuera de logs. Archivos — `tests/integration/test_audit_integrity.py`. Depende de T082.
- [ ] T084 [P] [FR-009, FR-011] Implementación. Cerrar vías de modificación de GradeEvent y exposición de datos académicos por panel interno y logs. Archivos — `apps/grades/admin.py`, `apps/grades/models.py`, `apps/grades/services.py`. Depende de T083. Modelo — [data-model.md](data-model.md#gradeevent) para `GradeEvent.actor`, `GradeEvent.old_value_tenths`, `GradeEvent.new_value_tenths`, `GradeEvent.reason`.
- [ ] T085 [P] [FR-005, FR-012] Prueba en rojo. Probar teclado, foco visible, contraste, reflujo, nombres y mensajes en español sobre recorridos prioritarios. Archivos — `tests/browser/test_accessibility.py`. Depende de T082.
- [ ] T086 [P] [FR-005, FR-012] Implementación. Aplicar correcciones a las plantillas y regenerar el CSS con el ejecutable fijado. Archivos — `templates/base.html`, `templates/courses/subject_detail.html`, `templates/activities/submit.html`, `templates/grades/student_grades.html`, `assets/css/input.css`, `static/css/app.css`. Depende de T085.
- [ ] T087 [P] [FR-004, FR-005, FR-010] Prueba en rojo. Medir en MySQL catálogo, notas y avisos con datos crecientes y probar que el número de consultas no aumenta por fila. Archivos — `tests/integration/test_query_budget.py`. Depende de T082. Si el presupuesto ya pasa, registrar la evidencia en la prueba y omitir la optimización.
- [ ] T088 [P] [FR-004, FR-005, FR-010] Implementación. Eliminar consultas por fila en consultas de catálogo, notas y avisos manteniendo filtros e índices del modelo. Archivos — `apps/courses/queries.py`, `apps/grades/queries.py`. Depende de T087.
- [ ] T089 [P] [FR-006, FR-008] Prueba en rojo. Simular archivos huérfanos, cargas en progreso y archivos de registros con borrado lógico. Comprobar que se conservan los referenciados. Archivos — `tests/integration/test_media_reconciliation.py`. Depende de T082.
- [ ] T090 [P] [FR-006, FR-008] Implementación. Agregar comando de reconciliación por Storage con período de gracia y verificación de referencias antes de eliminar. Archivos — `apps/materials/management/__init__.py`, `apps/materials/management/commands/__init__.py`, `apps/materials/management/commands/reconcile_private_media.py`. Depende de T089.

### Documentación y comprobaciones de salida

- [ ] T091 [FR-005, FR-006, FR-008, FR-011] Redactar y comprobar la guía de hosting compartido: WSGI, TLS, raíz privada, CSS compilado, carga multipart, seek, 206/416, cron y requisitos de aceptación de host. Archivos — `docs/deploy/shared-hosting.md`. Depende de T084, T086, T088, T090.
- [ ] T092 [FR-006, FR-008, FR-011] Documentar copias protegidas de MySQL y archivos privados, restauración conjunta en entorno de prueba y verificaciones de auditoría y referencias. Archivos — `docs/deploy/backup-restore.md`. Depende de T084, T090.
- [ ] T093 [FR-001, FR-003, FR-004, FR-005, FR-006, FR-007, FR-009, FR-010, FR-011] Ejecutar matriz positiva/negativa y exigir 100 % de ramas de todos los permisos centralizados; confirmar cumplimiento en vistas y adjuntar evidencia en la matriz de verificación. Archivos — `specs/001-plataforma-cursos/validation/permissions.md`. Depende de T084, T086, T088, T090.
- [ ] T094 [FR-005, FR-006, FR-008, FR-011, FR-012] Ejecutar quickstart y registrar resultados de despliegue, rangos autenticados, cargas al límite y restauración, más pytest, Ruff y Black; registrar capacidad del host objetivo antes de publicar. Archivos — `specs/001-plataforma-cursos/validation/release.md`. Depende de T091, T093, T092.

## Dependencies & Execution Order

- Preparación → fundamentos → US1 (P1) → US2 (P1) → US3 (P1) → US4 (P2) → US5 (P2) → pulido.
- US1 usa una inscripción de prueba. US2 habilita su gestión por docentes. US3 usa los accesos vigentes para el catálogo y la descarga autenticada. US4 añade entregas. US5 usa una entrega de prueba y guarda nota, auditoría y aviso en una transacción.
- Las pruebas independientes preparan datos mediante fixtures y ejecutan el escenario desde el punto de entrada de la historia.
- Para comprobar permisos, ejecutar `python -m coverage run --branch --source=apps -m pytest tests/permissions tests/web` y `python -m coverage report --include="*/permissions.py" --fail-under=100`. Confirmar que el informe incluye los módulos de permisos de todas las apps y verificar cada regla con casos de acceso permitido y denegado.

### Parallel Examples

| Fase | Pares que pueden avanzar juntos tras sus dependencias |
| --- | --- |
| Fase 1 | T005/T006, T007/T008, T009/T010 — MySQL, calidad y Tailwind. |
| Fase 2 | T013/T014, T015/T016 — roles y almacenamiento privado. |
| US1 | T027/T028, T029/T030 — publicación y validación de cargas. |
| US2 | T041/T042, T043/T044 — cuentas y concesión de acceso. |
| US2 | T045/T046, T047/T048 — pantallas de cuentas y acceso. |
| US3 | T049/T050, T051/T052, T053/T054 — catálogo, rangos y reproductor. |
| US4 | T059/T060, T061/T062 — descarga y formulario de entrega. |
| US5 | T071/T072, T073/T074 — modelo de aviso y permisos. |
| US5 | T077/T078, T079/T080 — vistas docente y del estudiante. |
| Fase 8 | T083/T084, T085/T086, T087/T088, T089/T090 — auditoría, accesibilidad, consultas y reconciliación. |

## Implementation Strategy

**MVP** — Completar preparación, fundamentos y US1. Demostrar creación y asignación de materia, publicación independiente y consulta de materiales con una inscripción de prueba. Incorporar US2 para gestionar inscripciones del piloto desde la interfaz.

**Entrega incremental** — Cerrar cada fase con su prueba independiente y los controles de calidad. Regenerar CSS antes de empaquetar. Validar en el servidor real la subida de 200 MB más multipart, el seek con rangos, la revocación y el respaldo con restauración. Registrar la cobertura de permisos y la evidencia de salida en la última fase.
