## $speckit-constitution
Proyecto: plataforma de cursos en línea (materias, materiales en video propio/YouTube/documentos, estudiantes, entrega de actividades y calificaciones).

Principios:

1. Stack: Python + Django (LTS vigente), MySQL 8 (InnoDB, utf8mb4), plantillas Django + Tailwind CSS, sin SPA. Solo web responsive; app móvil solo si el producto crece. Pruebas con pytest + pytest-django. HTMX u otras librerías JS solo con decisión registrada en un ADR.

2. Despliegue y archivos: servidor compartido o propio con almacenamiento en disco local. Todo acceso a archivos pasa por la capa de storage de Django para poder migrar a S3 sin reescribir código. Sin infraestructura extra en la v1 (no Redis, no Celery, no colas); tareas síncronas o con cron. Los archivos subidos se sirven solo a usuarios autorizados, nunca por URL pública adivinable.

3. Arquitectura: una app Django por dominio; lógica de negocio en services.py y vistas delgadas; la lógica no depende de plantillas ni de request, para poder reutilizarla en una API (DRF) si se crea la app móvil. Permisos centralizados en permissions.py.

4. Pruebas (NO NEGOCIABLE): test-first obligatorio en toda la lógica (primero una prueba que falla, luego el código mínimo, luego refactor). Aplica a modelos con reglas, servicios, permisos, formularios y vistas con comportamiento. Ninguna tarea se da por terminada sin pruebas que cubran sus criterios de aceptación. Los permisos se prueban al 100 %. No se desactivan ni borran pruebas para hacer pasar un cambio. Antes de cerrar una tarea deben pasar pytest, ruff y black --check.

5. Seguridad y datos: autenticación de Django con Argon2; autorización por rol y pertenencia (un estudiante solo accede a lo suyo); validar tipo, extensión y tamaño de todo archivo subido; secretos solo en variables de entorno; CSRF y cabeceras seguras; las calificaciones son datos sensibles con cambios auditables; borrado lógico para usuarios, materias y entregas.

6. Base de datos: todo cambio de esquema mediante migraciones revisadas; nunca editar migraciones ya aplicadas.

7. Calidad y UX: ruff + black; código en inglés, textos de interfaz en español preparados para i18n; mobile-first y accesibilidad WCAG AA básica.

8. Proceso: constitución → spec → clarificación → plan → tareas → implementación. Nada se implementa sin estar trazado a un requisito de la spec; si código y spec se contradicen, se corrige primero la spec. Decisiones técnicas relevantes en docs/adr/. No agregar dependencias fuera del plan sin registrarlas..


## $speckit-specify
Plataforma web de cursos en línea.

Qué es: un sistema donde se publican materias con sus materiales de estudio, los estudiantes las consumen, entregan actividades y consultan sus calificaciones.

Usuarios:
- Estudiantes: acceden a las materias, ven los materiales, suben sus actividades y consultan sus calificaciones.
- Personal docente que administra el contenido, publica materias y materiales, y califica las actividades.

Capacidades principales:
- Materias: organizar el contenido del curso por materia.
- Materiales de tres tipos: videos propios (subidos a la plataforma), videos de YouTube (enlazados) y documentos.
- Estudiantes: gestión de estudiantes y su acceso a las materias.
- Actividades: los estudiantes suben sus actividades (entregas).
- Calificaciones: se registran calificaciones de las actividades y los estudiantes las consultan.

Alcance: solo web por ahora. Una app móvil podría considerarse en el futuro si el proyecto crece, pero no es parte de esta especificación.

Importante: no asumas reglas que no estén aquí. Todo lo que no esté definido (roles exactos, forma de inscripción, escala de calificación, fechas límite, notificaciones, etc.) márcalo como [NEEDS CLARIFICATION] para resolverlo en el paso de clarificación.

## $speckit-clarify

## $speckit-plan
Aplica la constitución del proyecto. Decisiones técnicas:

- Backend: Django (LTS vigente) con una app por dominio (por ejemplo: accounts, courses, materials, enrollments, activities, grades). Lógica en services.py, vistas delgadas, permisos centralizados en permissions.py.
- Base de datos: MySQL 8 (InnoDB, utf8mb4). Define el modelo de datos completo en data-model.md, con relaciones, restricciones de unicidad, borrado lógico e índices.
- Frontend: plantillas Django + Tailwind CSS. Propón una forma de compilar Tailwind que funcione bien en Windows para desarrollo y que NO requiera Node en el servidor de producción (el CSS compilado se entrega ya generado).
- Usuarios: modelo de usuario personalizado desde la primera migración, con los roles definidos en la spec.
- Archivos: almacenamiento en disco local mediante la capa de storage de Django, fuera de rutas públicas. Los archivos se sirven por vistas que verifican permisos. Investiga y documenta cómo servir video con reproducción por rangos (seek) en un servidor compartido y qué límites de subida suele haber; si hay riesgo, regístralo en la sección de riesgos.
- YouTube: guardar solo el identificador del video validado y mostrarlo embebido; define cómo se detecta el enlace no disponible según la spec.
- Auditoría: registro de cambios de calificaciones según la spec.
- Pruebas: pytest + pytest-django, test-first. Define la estrategia de pruebas por capa y cómo se prueban los permisos.
- Calidad: ruff y black. Sin Redis, Celery ni infraestructura extra.
- Entorno: desarrollo en Windows con PowerShell; configuración por variables de entorno (settings separados para desarrollo y producción).
- Diseño pensado para que una API (DRF) pueda añadirse después sin reescribir la lógica, pero NO la implementes ahora.

Incluye una sección de riesgos y una trazabilidad de cada requisito de la spec hacia los componentes del plan. Si algo requiere una decisión mía, pregúntame en lugar de suponerlo.

## $speckit-tasks
Genera las tareas respetando la constitución:

- Test-first: cada tarea de implementación debe ir precedida por su tarea de pruebas (que primero falla). Ninguna tarea de código sin su prueba asociada.
- Primera fase: preparación del proyecto (crear proyecto Django, settings de desarrollo y producción con variables de entorno, conexión a MySQL, pytest, ruff, black y Tailwind compilado en Windows).
- Segunda fase: fundamentos compartidos (usuario personalizado con roles, permisos centralizados y su batería de pruebas, capa de storage de archivos).
- Después, una fase por historia de usuario de la spec, en orden de prioridad, de forma que cada fase entregue algo funcional y probable por sí solo.
- Última fase: pulido (auditoría, accesibilidad, rendimiento de consultas, guía de despliegue en servidor compartido y respaldo).
- Cada tarea debe ser pequeña (un commit), indicar los archivos exactos que toca y referenciar el requisito de la spec que cubre.
- Marca con [P] las tareas que pueden hacerse en paralelo.
- Los permisos se prueban al 100 %: incluye tareas específicas para ello.
- No incluyas la API (DRF) ni notificaciones por correo, quedan fuera de esta versión.

## $speckit-implement
Implementa únicamente la Fase 1 (T001–T010) de tasks.md, en orden y respetando las dependencias. Reglas:
- Test-first: ejecuta cada prueba en rojo y confírmame que falla por la razón correcta antes de implementar.
- Un commit por tarea, mensaje "T0xx: descripción".
- Los datos de conexión a MySQL (base plataforma_cursos, usuario cursos_app) van en un archivo .env que NO se commitea. Crea un .env.example sin secretos y pídeme la clave en lugar de inventarla.
- Detente al terminar la fase y muéstrame la evidencia de la "prueba independiente" de la Fase 1.
- No avances a la Fase 2 sin mi confirmación.