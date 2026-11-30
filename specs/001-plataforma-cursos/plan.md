# Implementation Plan: Plataforma web de cursos en línea

**Branch** — `001-plataforma-cursos` es el identificador que resolvió Spec Kit. El workspace carece de rama Git activa.  
**Date** — 2026-11-30 · **Spec** — [Especificación funcional](spec.md)

## Summary

Monolito Django con plantillas y apps por dominio para publicar materias y contenido, gestionar estudiantes y acceso, recibir entregas y calificar. MySQL conserva estado académico y auditoría. Los archivos privados se sirven tras autorización, con rangos de bytes para video propio. Los videos de YouTube se reproducen embebidos y exponen el estado de indisponibilidad. El plan conserva las reglas de la spec y define componentes reutilizables para una futura API.

## Technical Context

| Aspecto | Decisión |
| --- | --- |
| Lenguaje y versión | CPython 3.12 y Django 5.2 LTS con parche vigente fijado al implementar. [Ciclo de Django](https://www.djangoproject.com/download/#supported-versions) |
| Dependencias de ejecución | Django con extra Argon2, mysqlclient y Pillow para JPG/PNG con validación de imágenes. Biblioteca estándar para inspección acotada de PDF, OOXML y MP4. API oficial IFrame Player para YouTube, aprobada en [ADR 0002](../../docs/adr/0002-reproductor-youtube.md). |
| Interfaz | Plantillas Django, Tailwind CSS 4.3.5 y CLI independiente de desarrollo para Windows x64. CSS minificado incluido en la entrega. El servidor usa `collectstatic` y sirve el resultado sin Node. |
| Almacenamiento | MySQL 8.0.11 o posterior para validaci?n local y MySQL 8.4 LTS como objetivo de producci?n, con InnoDB y utf8mb4. Disco local privado mediante Django Storage. Credenciales y rutas por variables de entorno. [MySQL 8.4](https://dev.mysql.com/doc/refman/8.4/en/mysql-releases.html) |
| Pruebas y calidad | pytest, pytest-django, coverage.py para medir ramas de permisos, Playwright Python para pruebas de navegador, Ruff y Black. Dependencias de desarrollo separadas y fijadas. |
| Plataforma | Desarrollo en Windows y PowerShell. Producción WSGI en servidor compartido o propio con TLS, disco persistente privado, cron y MySQL. |
| Tipo y alcance | Web responsive en español, plantillas preparadas para i18n. La v1 usa respuestas HTML y formularios. Los servicios aceptan actor, datos y recursos de dominio para permitir un adaptador DRF posterior. |
| Rendimiento y tamaño | Subidas con memoria acotada y temporales privados. Videos de hasta 200 MB y documentos y entregas de hasta 20 MB. Medir seek, latencia básica, trabajadores ocupados y capacidad concurrente en el host candidato. La spec fija los criterios funcionales y no fija un SLA de tráfico. |
| Operación | Tareas síncronas o mediante cron. Sin Redis, Celery, colas externas ni nueva infraestructura de aplicación. |

Referencias de decisiones y alternativas en [investigación](research.md) y [ADR de arquitectura](../../docs/adr/0001-arquitectura-web-v1.md).

## Constitution Check

| Principio | Evaluación inicial y posterior al diseño |
| --- | --- |
| I. Stack | Cumple con Django LTS, MySQL 8, plantillas y Tailwind. La API IFrame Player está registrada en ADR. |
| II. Despliegue y archivos | Cumple mediante almacenamiento Django y autorización por solicitud. WSGI y cron sostienen la v1. La aceptación del host exige probar límites y video. |
| III. Arquitectura | Cumple con apps por dominio, vistas finas, servicios reutilizables y permisos centralizados por dominio. |
| IV. Pruebas primero | Cumple. Cada requisito tiene escenarios vinculados a pruebas. Cobertura del 100 % de reglas de permisos, incluida la rama que concede y la que deniega. |
| V. Seguridad y datos | Cumple. Argon2, pertenencia y rol, validación real de cargas, CSRF, TLS y cabeceras seguras, auditoría y borrado lógico. |
| VI. Base de datos | Cumple. Modelo de usuario en primera migración y revisión sobre MySQL de cada cambio de esquema. |
| VII. Calidad y UX | Cumple. Código en inglés, UX en español traducible, mobile-first, comprobaciones básicas de WCAG AA, Ruff y Black. |
| VIII. Proceso | Cumple. Doce requisitos trazados, decisiones registradas y dependencias declaradas. |

**Resultado** — Diseño conforme. La verificación de hosting es una condición de despliegue con criterios definidos en este plan.

## Project Structure

### Documentation (this feature)

```text
specs/001-plataforma-cursos/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── contracts/
    └── web.md
docs/adr/
├── 0001-arquitectura-web-v1.md
└── 0002-reproductor-youtube.md
```

### Source Code (repository root)

```text
manage.py
config/
├── urls.py
├── wsgi.py
└── settings/{base,dev,prod}.py
apps/
├── accounts/
├── courses/
├── materials/
├── enrollments/
├── activities/
└── grades/
templates/
assets/css/input.css
static/css/app.css
static/js/private-video.js
static/js/youtube-player.js
requirements/{base,dev}.txt
tests/{unit,permissions,integration,web,browser}/
```

Cada app tendrá los modelos, migraciones, vistas, formularios, `services.py` y `permissions.py` que le correspondan. Las relaciones de materia pertenecen a `courses` y `enrollments`. El adaptador de storage y la entrega privada de archivos se reutilizan entre `materials` y `activities`. Los avisos de evaluación pertenecen a `grades`. La autenticación Django vive en `accounts`. Evitar replicar decisiones de permisos en plantillas, consultas y vistas. El filtrado de listados y la comprobación del objeto usan las mismas reglas.

## Diseño de implementación

- **Cuentas y publicación** — Usuario personalizado desde `accounts/0001_initial`. Roles de administrador, docente y estudiante. El administrador crea la materia en borrador y la asigna a un docente. El docente asignado crea los materiales y las actividades de la materia y publica por separado la materia y cada elemento. La visibilidad del estudiante requiere inscripción vigente y publicación conjunta de materia y elemento.
- **Seguridad y configuración** — `base.py` concentra defaults comunes, `dev.py` usa entorno local, `prod.py` exige variables para secretos, base, host, orígenes CSRF y rutas privadas. Usar sesiones seguras y CSRF en POST, HTTPS en producción, HSTS tras verificar TLS, CSP ajustada para el iframe y cabeceras de seguridad. Usar datos del proxy para TLS solo tras verificar que el proxy de confianza controla el encabezado. [Lista de despliegue de Django](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/)
- **Cargas y descarga** — Claves generadas por el servidor y storage privado. Validador de tamaño y tipo por categoría antes de aceptar y registrar. En MP4 verificar estructura de contenedor, en OOXML entradas y estructura esperadas con límites de inspección, en PDF firma y estructura básica, y en imágenes identificar y verificar con Pillow sin decodificar datos ilimitados. Comparar formato con extensión y emitir tipo validado. La descarga de video soporta reproducción y seek según el [contrato web](contracts/web.md).
- **YouTube** — Validar la sintaxis del ID extraído de orígenes permitidos y almacenar solamente ese ID. El iframe y su adaptador oficial se limitan a materiales publicados autorizados. Mostrar el estado de indisponibilidad en la tarjeta al recibir los errores definidos en el [ADR](../../docs/adr/0002-reproductor-youtube.md).
- **Video propio** — Usar el elemento de video del navegador y mostrar «No se pudo reproducir este video» ante un error de reproducción. Conservar la tarjeta y el acceso a los demás materiales. Validar reproducción y seek con un MP4 de referencia, y simular el error por separado. La admisión de MP4 sigue las reglas de FR-008.
- **Baja lógica** — Los servicios internos de `courses` y `activities` registran `deleted_at` en materias y entregas. Las políticas excluyen el recurso y sus archivos del acceso ordinario. Se mantienen las relaciones, los archivos y la unicidad de la entrega. La operación queda en la capa de servicios.
- **Plazo, nota y avisos** — Validación de plazo en el servidor y unicidad de entrega en MySQL. Nota en décimas, autor asignado y motivo obligatorio al corregir. Calificación, evento de auditoría y aviso interno en una sola transacción. El estudiante siempre consulta sus propios resultados y avisos. Las descargas privadas y los datos académicos conservan políticas distintas según su recurso.
- **Reutilización** — Formularios y vistas traducen entrada y salida HTTP. Los servicios validan reglas y transacciones por datos de dominio. El contrato vigente es web y un futuro adaptador DRF reutilizará servicios y políticas de permisos.

## Estrategia de pruebas

1. Antes de cada cambio de comportamiento, escribir y ejecutar la prueba que falla por el requisito, hacer pasar el caso con el código mínimo y refactorizar. La PR enlaza requisito, escenario y evidencia de ejecución.
2. **Modelos y servicios** — Probar restricciones e invariantes en MySQL, transiciones, concurrencia de entregas y correcciones, compensación de storage y rollback. Probar decimal válido y límites, archivos inválidos y tamaño exacto. Probar que la nota, el evento de auditoría y el aviso se confirman juntos y se revierten juntos ante un fallo.
3. **Permisos** — Matriz parametrizada por operación, rol, actividad de cuenta, asignación, inscripción vigente, titularidad, publicación del padre y del elemento y borrado lógico. Cubrir cada regla con aceptación y rechazo y verificar ramas al 100 % en `permissions.py`. Probar también el resultado observable por vista, incluyendo listados, ID directo, petición con Range, cambio de permisos entre peticiones y escritura de un objeto ajeno. Los casos denegados verifican ausencia de bytes, metadatos o mutaciones según corresponda.
4. **Formularios y vistas** — Probar CSRF y que las rutas multipart de materiales y entregas instalen el manejador privado antes de procesar el cuerpo. Por categoría, comprobar aceptación al límite exacto y rechazo por un byte adicional, limpieza de temporales y ausencia de registro en el rechazo. Probar mensajes, redirecciones, respuesta privada, cabeceras, rangos simples, GET/HEAD y reanudación. Probar ID de YouTube válido e inválido y errores de reproducción con eventos controlados.
5. **Navegador y host** — Verificar recorridos principales, responsive y teclado. Ejecutar comprobaciones reales de YouTube y seek en el host objetivo. Antes de cerrar cada tarea deben pasar `pytest`, `ruff check .` y `black --check .`. Para migraciones, añadir revisión DDL y ensayo en MySQL.

## Trazabilidad de requisitos

| Requisito | Componente previsto | Evidencia |
| --- | --- | --- |
| FR-001 | `courses`, `materials`, `activities` | Historia 1, SC-001. Roles, asignación y publicación independiente. |
| FR-002 | `materials`, Storage privado y reproductor | Historia 1, SC-001. Tres tipos y validación de ID. |
| FR-003 | `accounts` y autenticación | Historia 2, SC-002. CRUD operativo con baja lógica y resguardo de historial. |
| FR-004 | `enrollments`, relación de asignación y políticas | Historia 2, SC-002. Concesión y revocación por docente asignado. |
| FR-005 | Consultas de `courses`, `materials` y `activities`, adaptador YouTube | Historia 3, SC-001. Publicación dual, disponibilidad y degradación por tarjeta. |
| FR-006 | `permissions.py` por dominio, vistas de archivo y servicios de baja lógica | Historias 1–4, SC-001 y SC-002. Acceso directo, rangos, inactividad, revocación y conservación de referencias tras las bajas. |
| FR-007 | `activities`, servicio de entrega y restricción MySQL | Historia 4, SC-003. Plazo, unicidad, concurrencia y recuperación ante carga fallida. |
| FR-008 | Validadores de `materials` y `activities`, upload handler | Historia 4, SC-004. Tipo, extensión, tamaño y limpieza del temporal. |
| FR-009 | `grades`, servicio de nota y revisión | Historia 5, SC-003 y SC-004. Escala y corrección autorizada. |
| FR-010 | `grades`, vistas privadas y avisos internos | Historia 5, SC-003. Visibilidad inmediata y un aviso interno por evento. |
| FR-011 | `grades.GradeEvent` y políticas | Historia 5, SC-004. Auditoría de correcciones con motivo y acceso restringido. |
| FR-012 | Plantillas, CSS compilado e i18n | SC-005. Pruebas de navegador, teclado, foco y español. |

## Riesgos y verificación

| Riesgo | Control y verificación |
| --- | --- |
| El límite efectivo de subida queda por debajo del requisito | Verificar al menos 210 000 000 bytes de cuerpo multipart por la ruta real y confirmar 200 000 000 bytes de archivo. Inspeccionar proxy, WAF, WSGI, cuotas y límites de tiempo. Si el proveedor no lo permite, elegir un host apto. [Datos y fuentes](research.md#límites-de-carga-en-hosting-compartido) |
| Los streams de video consumen workers WSGI o el proxy altera los rangos | Probar seek y navegación concurrente a través del proxy real. Usar descarga nativa privada si existe soporte y pasa el contrato. Si el host no sostiene la concurrencia requerida, reevaluar el host. |
| El host carece de Python, MySQL 8.4 o cron adecuados | Confirmar soporte, acceso de administración y TLS antes de contratar o desplegar. Asegurar backups de BD y archivos privados con ensayo de restauración. |
| El código del navegador depende de YouTube | Probar fallos del iframe y CSP. Mostrar el estado por material y usar pruebas deterministas con eventos simulados. |
| MP4 es un contenedor y el navegador puede carecer de un códec del archivo | Probar reproducción y seek con un MP4 de referencia en navegador móvil y de escritorio. Simular el fallo para verificar el mensaje y que los demás materiales siguen accesibles. |
| Datos SQL y archivos quedan desalineados tras una caída | Claves inmutables, compensación, reconciliación de huérfanos y prueba de restauración conjunta. |

## Complexity Tracking

El reproductor de YouTube usa la integración aprobada en ADR. El video propio usa eventos nativos del navegador para anunciar fallos de reproducción. La lectura de rangos y las políticas de acceso forman parte del monolito.
