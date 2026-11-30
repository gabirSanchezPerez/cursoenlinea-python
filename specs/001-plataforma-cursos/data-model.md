# Modelo de datos

Los nombres son de implementación. Cada tabla usa PK `BigAutoField`, InnoDB, utf8mb4 y columnas de tiempo conscientes de zona, almacenadas en UTC. Los textos humanos son Unicode. Las claves de storage e ID de YouTube tienen comparación exacta. Salvo indicación, los campos son obligatorios. Los límites de texto se aplican en formularios y modelos.

## Relaciones

- `User` docente y `Subject` se enlazan mediante `TeachingAssignment`. `User` estudiante y `Subject` se enlazan mediante `Enrollment`.
- `Subject` contiene `Material` y `Activity`. `Activity` y `User` estudiante identifican una única `Submission`.
- `Submission` tiene cero o una `Grade`. `Grade` tiene uno o varios `GradeEvent`, cada uno con un `GradeNotice`.
- Las FK académicas y de auditoría usan `PROTECT`. Los archivos forman parte del registro de material o entrega mediante una clave de storage y metadatos. Las rutas HTTP usan los identificadores de esos recursos.

## accounts

### User

Modelo inicial `AbstractUser` con `role` obligatorio y valores `ADMIN`, `TEACHER`, `STUDENT`. Incluye `username` único del modelo de Django, `first_name`, `last_name`, `email`, `password` con hash, `last_login`, `date_joined`, `is_active`, `is_staff` e `is_superuser`. El campo de correo de Django es opcional. Las marcas de Django habilitan funciones del panel interno. Los servicios resuelven permisos académicos por rol y pertenencia para cualquier cuenta. El panel de Django debe impedir cambios directos de datos académicos fuera de esos servicios. Contraseña almacenada con Argon2.

- Restricciones — `CHECK` para rol permitido. Unicidad global de `username`, incluso para cuentas desactivadas. El nombre de usuario se compara según la colación elegida en MySQL y la validación de formulario respeta esa colación.
- Índice — `(role, is_active, id)` para listados administrativos.
- Ciclo — Alta activa, edición de datos básicos de cuenta, desactivación lógica con `is_active=false`, reactivación con `is_active=true`. No hay borrado físico ni eliminación en cascada. La sesión de una cuenta desactivada carece de acceso. Identidad, inscripciones, entregas, calificaciones e historial se conservan.

## courses y enrollments

### Subject

`title` (200), `description` (texto opcional), `created_by` (FK a User administrador), `created_at`, `updated_at`, `published_at` (nulo en borrador), `deleted_at` (nulo mientras vigente).

- Índice — `(deleted_at, published_at, id)` para el catálogo vigente. El título se trata como texto de presentación.
- Ciclo — Borrador → publicado. El archivo lógico conserva las relaciones y excluye la materia de consultas y operaciones ordinarias. El estado de publicación de los hijos permanece independiente.

### TeachingAssignment

`subject`, `teacher` y `assigned_by` (FK a User administrador), `assigned_at`, `revoked_at` opcional para revocación administrativa interna.

- Restricciones — `UNIQUE(subject_id, teacher_id)`. El servicio valida los roles y que la materia esté vigente. Una reactivación, cuando proceda, reutiliza la fila. La relación permite identificar de forma independiente el alcance de cada docente asignado.
- Índice — `(teacher_id, revoked_at, subject_id)` para las materias del docente.

### Enrollment

`subject`, `student`, `granted_by` (FK al docente asignado), `granted_at`, `revoked_at` y `revoked_by` opcionales.

- Restricciones — `UNIQUE(subject_id, student_id)`. `CHECK` para que usuario de revocación y fecha se consignen juntos. El servicio verifica rol, asignación vigente y pertenencia.
- Índice — `(student_id, revoked_at, subject_id)` para «Mis materias». El índice único cubre la consulta por pareja.
- Ciclo — Sin fila → acceso concedido → acceso revocado → acceso concedido sobre la misma fila. La revocación invalida las solicitudes siguientes, incluidas las solicitudes por rango.

## materials

### Material

`subject` (FK), `created_by` (docente asignado), `title` (200), `kind` de `VIDEO`, `YOUTUBE`, `DOCUMENT`, `youtube_id` (11, opcional), `created_at`, `updated_at`, `published_at` (nulo en borrador). Para archivos propios, `storage_key` (255, única dentro de la tabla), `original_name` (255), `content_type` (127), `size_bytes` entero positivo y `sha256` (64).

- Restricciones — Según `kind`, el `CHECK` exige el ID sin metadatos de archivo o el grupo completo de archivo sin ID. El `CHECK` de archivo acota el tamaño a 200 000 000 bytes para video y 20 000 000 para documento. Formulario y servicio verifican ID y combinación real de tipo, extensión y tamaño. El contenido de YouTube se embebe por ID y los errores de reproducción se resuelven por sesión.
- Índice — `(subject_id, published_at, id)` para catálogo. La clave de almacenamiento usa un nombre generado e inmutable con prefijo de dominio.
- Ciclo — Borrador → publicado por separado de la materia. Para estudiantes, ambas publicaciones y el acceso vigente son obligatorios.

## activities

### Activity

`subject`, `created_by` (docente asignado), `title` (200), `instructions` (texto), `due_at`, `created_at`, `updated_at`, `published_at` (nulo en borrador).

- Índices — `(subject_id, published_at, id)` para listado. `(subject_id, due_at, id)` para ordenar plazos por materia.
- Ciclo — Borrador → publicada. La fecha límite es obligatoria desde su creación. El servicio usa el reloj del servidor y permite aceptar hasta el instante exacto del plazo. Revalida plazo y permisos después de recibir y validar el archivo, antes de registrar la entrega. La interfaz muestra la zona horaria configurada para el despliegue.

### Submission

`activity`, `student`, `submitted_at` y `deleted_at` (nulo en registro vigente). Los metadatos del archivo son `storage_key`, `original_name`, `content_type`, `size_bytes` y `sha256`, con los mismos tipos que en `Material`. `storage_key` es única dentro de la tabla y usa el prefijo de entregas.

- Restricciones — `UNIQUE(activity_id, student_id)` sin condición, en vigor tras borrado lógico. `CHECK` de tamaño entre 1 y 20 000 000 bytes. Validar PDF, DOCX, JPG o PNG mediante extensión y contenido. Una carga inválida carece de fila de entrega.
- Índices — `(activity_id, deleted_at, submitted_at, id)` para el listado docente y `(student_id, deleted_at, submitted_at, id)` para el historial.
- Ciclo — Creada tras validación y descarga privada autorizada mientras está vigente. El borrado lógico mantiene la unicidad, los vínculos y el historial. Ninguna entrega borrada se sirve desde una ruta ordinaria.

## grades

### Grade

`submission` (FK única), `value_tenths` entero, `revision` entero positivo, `created_at`, `updated_at`.

- Restricciones — `CHECK` de 0 a 100 inclusive para décimas. El servicio valida texto decimal con hasta un decimal antes de convertir. Una nota no registrada se representa mediante ausencia de fila. Actividad y estudiante se obtienen por la entrega.
- Índice — El único de `submission_id` cubre la consulta habitual.
- Ciclo — Primera nota crea la revisión 1. Correcciones incrementan revisión dentro de la transacción bloqueada y requieren motivo no vacío. Si la revisión mostrada por un formulario quedó obsoleta, se solicita recargar antes de corregir.

### GradeEvent

`grade`, `actor` (docente asignado al momento del cambio), `revision`, `kind` de `CREATED` o `CORRECTED`, `old_value_tenths` (nulo para alta), `new_value_tenths`, `reason` (nulo para alta, obligatorio para corrección), `occurred_at`.

- Restricciones — `UNIQUE(grade_id, revision)`. `CHECK` de rango para ambos valores, estructura según tipo y motivo no vacío en corrección. El servicio descarta motivos compuestos de espacios. Solo inserciones vía servicio, sin edición ni baja ordinarias.
- Índice — `(grade_id, revision)` ya cubre el historial ordenado. La bitácora de aplicación excluye valores y motivos.

### GradeNotice

`event` (FK única), `recipient` (FK al estudiante titular) y `created_at`.

- Restricciones — `UNIQUE(event_id)`. El servicio deriva el destinatario de la entrega.
- Índice — `(recipient_id, created_at, id)` para avisos del titular.
- Ciclo — Visible para el titular al confirmar la calificación.

## Integridad y concurrencia

- Las reglas que atraviesan relaciones, como los roles, la publicación de padres y la pertenencia, se aplican en `permissions.py` y se revalidan en servicios. Se usan restricciones incondicionales en MySQL para identidades y entregas. [Índices condicionales de Django](https://docs.djangoproject.com/en/5.2/ref/models/indexes/#condition)
- Los servicios bloquean las filas que protegen cada invariante con predicados por PK o clave única y en orden estable. La concesión o revocación concurrente y la entrega usan la misma fila de inscripción como punto de coordinación. La unicidad de la entrega es la garantía final. Una transacción que pierde la carrera limpia su archivo nuevo por Storage. Los bloqueos de InnoDB se verifican con conexiones concurrentes en MySQL. [Bloqueos de InnoDB](https://dev.mysql.com/doc/refman/8.4/en/innodb-locks-set.html)
- La corrección bloquea la entrega y la nota en ese orden y verifica asignación y revisión. Nota, evento y aviso se confirman juntos. [Transacciones de Django](https://docs.djangoproject.com/en/5.2/topics/db/transactions/)
- El filesystem queda fuera de la transacción SQL. Usar claves inmutables, compensar archivos nuevos si la escritura de BD falla y reconciliar por Storage los archivos huérfanos de una caída con margen superior a la duración máxima de una operación y comprobación de referencias. Conservar archivos de bajas lógicas según el registro vigente de sus referencias.
- `accounts/0001_initial` crea User. Las demás migraciones enlazan `AUTH_USER_MODEL` mediante dependencia intercambiable. Revisar SQL, restricciones, índices y orden de dependencias con MySQL 8.4 antes de aplicar.
