# Feature Specification: Plataforma web de cursos en línea

**Feature Branch**: Sin rama asociada

**Created**: 2026-11-30

**Status**: Lista para planificación

**Input**: Publicar materias y materiales de estudio, gestionar estudiantes y su acceso, recibir entregas de actividades y registrar y consultar calificaciones por la web.

## Clarifications

### Session 2026-11-30

- Q: ¿Quién debe gestionar las cuentas de estudiantes y decidir quién tiene acceso a cada materia? → A: Un administrador gestiona las cuentas. Cada docente concede o retira el acceso a las materias que tiene asignadas.
- Q: ¿Cómo debe quedar habilitado un docente para publicar una materia, sus materiales y sus actividades? → A: El administrador asigna la materia y el docente asignado puede publicar la materia, sus materiales y sus actividades.
- Q: ¿Qué reglas de plazo y reentrega debe aplicar la plataforma a las actividades? → A: Plazo obligatorio. Se acepta una entrega válida por estudiante y se bloquean las entregas después del plazo.
- Q: ¿En qué escala debe registrar el docente la calificación de una actividad? → A: De 0 a 10, con hasta un decimal.
- Q: ¿Cuándo debe poder ver el estudiante su calificación y cómo debe enterarse de que está disponible? → A: La calificación aparece al guardarla, la plataforma genera un aviso para el estudiante y, hasta que esté disponible, la actividad muestra «Calificación pendiente».
- Q: ¿Quién debe poder registrar y corregir las calificaciones de una materia? → A: El docente asignado registra y corrige las calificaciones. Cada corrección requiere un motivo que se guarda en el historial.
- Q: ¿Qué formatos y tamaños máximos debe aceptar la plataforma para videos propios, materiales de lectura y entregas? → A: Videos propios MP4 hasta 200 MB, documentos PDF, DOCX y PPTX hasta 20 MB, y entregas PDF, DOCX, JPG y PNG hasta 20 MB.
- Q: ¿Quién debe crear las materias, los materiales y las actividades, y cuándo debe poder verlos el estudiante? → A: El administrador crea la materia. El docente asignado crea los materiales y las actividades. Cada elemento se publica por separado y solo es visible si la materia está publicada.
- Q: ¿Por qué canal debe avisar la plataforma al estudiante y qué eventos deben generar avisos en esta primera versión? → A: La primera calificación y cada corrección generan avisos en la plataforma y por correo electrónico. Esta decisión de canal se actualiza abajo.
- Q: Además de dar de alta estudiantes, ¿qué operaciones debe poder realizar el administrador sobre sus cuentas? → A: Editar datos, desactivar cuentas y reactivarlas.
- Q: ¿Qué debe ver el estudiante cuando un video de YouTube enlazado ya no está disponible? → A: El material sigue visible, muestra «Video no disponible» y el estudiante puede seguir consultando los demás materiales.
- Ajuste de alcance de la v1 — La primera calificación y cada corrección generan un aviso dentro de la plataforma. Se difieren los avisos por correo.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Publicar materias, materiales y actividades (Priority: P1)

Como administrador, quiero crear una materia y asignarla a un docente. Como docente asignado, quiero crear sus materiales y actividades y decidir cuándo publicar la materia y cada elemento.

**Why this priority**: La publicación pone el contenido de estudio a disposición de los estudiantes.

**Independent Test**: Crear y asignar una materia desde una cuenta de administrador. Como docente asignado, crear tres tipos de materiales y una actividad. Publicar la materia y cada elemento por separado, comprobando su visibilidad con la cuenta de un estudiante con acceso.

**Acceptance Scenarios**:

1. **Given** que un administrador creó y asignó una materia a un docente, **When** el docente crea sus materiales y actividades y publica por separado la materia y los elementos que quiere mostrar, **Then** los estudiantes con acceso solo pueden consultar los elementos publicados de la materia publicada (FR-001, FR-005).
2. **Given** un docente asignado a una materia, **When** publica un archivo de video propio, un enlace de YouTube y un documento, **Then** los tres materiales quedan asociados a la materia y se distinguen por su tipo (FR-002).
3. **Given** un docente sin asignación a una materia, **When** intenta crear materiales o actividades en ella o intenta publicar la materia o uno de sus elementos, **Then** la plataforma rechaza la operación (FR-001).
4. **Given** un estudiante con acceso a la materia, **When** solicita un elemento en borrador de una materia publicada o un elemento publicado de una materia en borrador, **Then** la plataforma le deniega el acceso, incluso si solicita directamente el archivo (FR-005, FR-006).

### User Story 2 - Gestionar estudiantes y acceso (Priority: P1)

Como administrador, quiero dar de alta, editar, desactivar y reactivar cuentas de estudiantes. Como docente, quiero conceder y retirar acceso a las materias que tengo asignadas.

**Why this priority**: El acceso determina qué materias y materiales puede consultar cada estudiante.

**Independent Test**: Dar de alta a un estudiante con una cuenta de administrador y usar dos materias publicadas, una asignada al docente y otra fuera de su asignación. Comprobar el acceso del estudiante después de que el docente lo conceda y después de que lo retire. Editar, desactivar y reactivar la cuenta como administrador, y comprobar que conserva su historial académico.

**Acceptance Scenarios**:

1. **Given** una cuenta de administrador, **When** da de alta a un estudiante y actualiza sus datos, **Then** la cuenta queda registrada y refleja los datos actualizados (FR-003).
2. **Given** un docente con una materia publicada asignada y un estudiante registrado, **When** el docente le concede acceso, **Then** el estudiante puede consultar la materia. Cuando el docente le retira el acceso, el estudiante deja de poder consultarla (FR-004, FR-006).
3. **Given** un docente sin asignación a una materia, **When** intenta conceder o retirar acceso a esa materia, **Then** el acceso del estudiante queda como estaba (FR-004).
4. **Given** un estudiante con cuenta activa e historial académico, **When** el administrador desactiva su cuenta, **Then** el estudiante pierde acceso a la plataforma y conserva su cuenta e historial. Cuando el administrador la reactiva, el estudiante vuelve a poder iniciar sesión (FR-003).
5. **Given** una persona sin permisos de administrador, **When** intenta dar de alta, editar, desactivar o reactivar la cuenta de un estudiante, **Then** la plataforma rechaza la operación (FR-003).

### User Story 3 - Consultar contenidos de una materia (Priority: P1)

Como estudiante, quiero acceder a mis materias y consultar sus materiales para estudiar.

**Why this priority**: La consulta de los materiales es el flujo principal de estudio.

**Independent Test**: Consultar una materia publicada con los tres tipos de material disponibles y comprobar el acceso con dos cuentas de estudiante que tengan permisos distintos.

**Acceptance Scenarios**:

1. **Given** un estudiante con acceso a una materia publicada, **When** abre sus materiales, **Then** puede reproducir un video propio, abrir el enlace al video de YouTube y consultar el documento (FR-005).
2. **Given** un estudiante sin acceso a la materia, **When** intenta abrirla o solicita directamente un archivo subido a esa materia, **Then** no recibe el contenido (FR-006).
3. **Given** un material publicado cuyo video de YouTube no está disponible, **When** un estudiante con acceso consulta los materiales de la materia publicada, **Then** el material sigue visible con el mensaje «Video no disponible» y el estudiante puede seguir consultando los demás materiales publicados de la materia (FR-005).
4. **Given** un video propio publicado que el navegador del estudiante autorizado no puede reproducir, **When** falla la reproducción, **Then** el material permanece visible con el mensaje «No se pudo reproducir este video» y el estudiante puede seguir consultando los demás materiales publicados (FR-005).

### User Story 4 - Entregar una actividad (Priority: P2)

Como estudiante, quiero subir mi trabajo para que el personal docente pueda calificarlo.

**Why this priority**: La entrega permite pasar del estudio a la evaluación de una actividad.

**Independent Test**: En una actividad publicada con plazo, subir un archivo válido como estudiante autorizado antes de que venza el plazo. Comprobar que queda asociado a la actividad y al estudiante y que la plataforma rechaza una segunda entrega.

**Acceptance Scenarios**:

1. **Given** un estudiante autorizado que aún no tiene una entrega válida en una actividad publicada, **When** sube un archivo válido dentro del plazo, **Then** queda registrada una entrega vinculada al estudiante y a la actividad (FR-007).
2. **Given** una carga que incumple una regla de tipo, extensión o tamaño, **When** un usuario intenta subirla como material o como entrega, **Then** el archivo no se acepta. Una carga rechazada como entrega no ocupa la única entrega válida (FR-007, FR-008).
3. **Given** una actividad cuyo plazo venció, **When** un estudiante intenta entregar por primera vez, **Then** la plataforma rechaza la entrega (FR-007).
4. **Given** un estudiante con una entrega válida y un plazo que aún no vence, **When** intenta subir otra entrega para la misma actividad, **Then** la plataforma rechaza la segunda y conserva la primera (FR-007).
5. **Given** una carga autorizada, **When** el archivo tiene un formato permitido para su categoría, su extensión corresponde al tipo y su tamaño es exactamente el máximo, **Then** la validación del archivo lo acepta. Si excede el máximo, el formato queda fuera de los admitidos para su categoría o la extensión difiere del tipo, la validación lo rechaza (FR-008).

### User Story 5 - Registrar y consultar calificaciones (Priority: P2)

Como docente asignado a una materia, quiero registrar y corregir las calificaciones de sus actividades. Como estudiante, quiero consultar la calificación de mi propia actividad.

**Why this priority**: La calificación completa el ciclo de evaluación y comunica el resultado al estudiante.

**Independent Test**: Partir de una entrega registrada sin calificación. Comprobar el estado pendiente, guardar una calificación válida con la cuenta de un docente asignado y verificar la consulta inmediata y el aviso dentro de la plataforma para el estudiante titular. Corregir la calificación y comprobar el aviso de corrección en la plataforma.

**Acceptance Scenarios**:

1. **Given** una entrega registrada y un docente asignado a su materia, **When** registra un valor entre 0 y 10 con hasta un decimal, **Then** la calificación queda vinculada a la actividad y al estudiante de esa entrega (FR-009).
2. **Given** una actividad entregada sin calificación, **When** el estudiante titular la consulta, **Then** ve «Calificación pendiente». En cuanto el docente guarda una primera calificación válida, el estudiante titular puede consultarla y la plataforma avisa a ese estudiante dentro de la plataforma (FR-010).
3. **Given** una calificación y su aviso en la plataforma, **When** otro estudiante intenta acceder a cualquiera de ellos, **Then** la plataforma le deniega el acceso (FR-010).
4. **Given** una calificación guardada y un docente asignado a la materia, **When** corrige el valor e indica el motivo, **Then** queda guardado el nuevo valor, el cambio y su motivo se pueden consultar en el historial de auditoría, y la plataforma avisa al estudiante titular dentro de la plataforma (FR-009, FR-010, FR-011).
5. **Given** una entrega que el docente puede calificar, **When** intenta registrar un valor menor que 0, mayor que 10 o con más de un decimal, **Then** la plataforma rechaza ese valor (FR-009).
6. **Given** una calificación guardada, **When** un docente sin asignación intenta corregirla o un docente asignado intenta corregirla sin indicar un motivo, **Then** la calificación conserva su valor. Un docente sin asignación tampoco puede registrar una calificación inicial (FR-009, FR-011).

### Edge Cases

- Una persona sin autorización intenta abrir directamente un video propio, un documento o un archivo entregado. La plataforma deniega el acceso al archivo (FR-006).
- Un archivo incumple al menos una regla de tipo, extensión o tamaño. La plataforma rechaza la carga (FR-008).
- Cuando un video de YouTube enlazado no está disponible, su material publicado se mantiene visible para los estudiantes con acceso con el mensaje «Video no disponible». Los demás materiales publicados de la materia siguen accesibles (FR-005).
- Si falla la reproducción de un video propio en el navegador, el material permanece visible con el mensaje «No se pudo reproducir este video». Los demás materiales publicados siguen accesibles (FR-005).
- Si el estudiante ya tiene una entrega válida para la actividad o el plazo venció, la plataforma rechaza la nueva entrega (FR-007).
- Si el estudiante titular consulta una actividad entregada antes de que se guarde una calificación válida, ve «Calificación pendiente» (FR-010).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001** — El administrador debe poder crear materias y asignarlas a docentes. Solo el docente asignado debe poder crear materiales y actividades de la materia y publicar la materia y sus elementos. Cada publicación debe realizarse por separado.
- **FR-002** — La plataforma debe admitir tres tipos de material asociado a una materia, videos propios subidos a la plataforma, videos de YouTube enlazados y documentos.
- **FR-003** — Solo el administrador debe poder dar de alta cuentas de estudiantes, editar sus datos, desactivarlas y reactivarlas. Una cuenta desactivada queda sin acceso a la plataforma y conserva sus datos e historial académico. La reactivación permite al estudiante volver a iniciar sesión.
- **FR-004** — La plataforma debe permitir que el docente conceda o retire el acceso de un estudiante únicamente en las materias que tiene asignadas. El permiso de administrar cuentas no concede por sí solo permiso para cambiar el acceso a una materia.
- **FR-005** — Los estudiantes con acceso deben poder consultar las materias publicadas que les correspondan, junto con sus materiales y actividades publicados. La materia y el elemento deben estar publicados para que el estudiante pueda consultar el elemento. Los materiales publicados pueden consultarse según su tipo: reproducir un video propio, abrir un enlace de YouTube o consultar un documento. Si un video de YouTube enlazado no está disponible, el material sigue visible para los estudiantes con acceso, muestra «Video no disponible» y permite seguir consultando los demás materiales publicados de la materia. Si el navegador no puede reproducir un video propio, el material permanece visible, muestra «No se pudo reproducir este video» y deja accesibles los demás materiales publicados.
- **FR-006** — La plataforma debe verificar rol y pertenencia al permitir acceso a una materia, a sus materiales o a una entrega. Debe denegar el acceso directo a los archivos subidos cuando el solicitante carezca de autorización. La baja de una materia o entrega debe ser lógica, conservar sus relaciones e impedir las consultas y descargas ordinarias del recurso dado de baja y de sus archivos.
- **FR-007** — Toda actividad debe tener un plazo de entrega. La plataforma debe aceptar como máximo una entrega válida por estudiante autorizado y por actividad publicada en una materia publicada, asociarla con ambos y rechazar cualquier entrega posterior al plazo o segunda entrega. Un archivo rechazado durante la validación no cuenta como entrega válida.
- **FR-008** — La plataforma debe validar el tipo, la extensión y el tamaño de cada archivo antes de aceptarlo. Los videos propios admiten MP4 hasta 200 MB. Los documentos de estudio admiten PDF, DOCX y PPTX hasta 20 MB. Las entregas admiten PDF, DOCX, JPG y PNG hasta 20 MB. El límite se aplica a cada archivo e incluye el tamaño máximo indicado.
- **FR-009** — Solo un docente asignado a la materia debe poder registrar y corregir las calificaciones de sus actividades. Cada corrección requiere un motivo. La calificación numérica debe ser de 0 a 10, ambos incluidos, con hasta un decimal. La plataforma debe rechazar valores fuera de la escala o con más de un decimal y vincular la calificación aceptada a la actividad y al estudiante de la entrega.
- **FR-010** — Una calificación debe estar disponible para el estudiante titular en cuanto el docente la guarda. La plataforma debe avisar únicamente al estudiante titular cuando guarda la primera calificación y después de cada corrección aceptada, dentro de la plataforma. Esos son los únicos eventos que generan avisos en esta versión. Mientras la actividad entregada carezca de calificación, debe mostrar «Calificación pendiente». La plataforma debe impedir que un estudiante acceda a las calificaciones y avisos de otro.
- **FR-011** — La plataforma debe guardar cada corrección de una calificación y su motivo en el historial de auditoría y limitar el acceso a los datos de calificación a las personas autorizadas.
- **FR-012** — Los flujos principales deben poder completarse por la web desde pantallas de móvil y de escritorio. Los controles deben poder operarse con teclado, mostrar el foco y tener etiquetas comprensibles en español.

### Key Entities *(include if feature involves data)*

- **Materia** — Agrupa materiales y actividades. Se crea en borrador y se publica por separado de su contenido.
- **Material** — Recurso de una materia con publicación independiente. Puede ser un video propio, un enlace a un video de YouTube o un documento.
- **Estudiante** — Persona con una cuenta que puede estar activa o desactivada. Con una cuenta activa puede consultar las materias a las que tiene acceso, entregar actividades y consultar sus calificaciones.
- **Asignación docente** — Relación establecida por un administrador que habilita al docente a publicar la materia, sus materiales y sus actividades, y a conceder o retirar el acceso de estudiantes a esa materia.
- **Acceso a materia** — Permiso que un docente asignado concede o retira para que un estudiante pueda consultar una materia y sus materiales.
- **Actividad** — Trabajo con publicación independiente y plazo obligatorio para el que se admite una entrega válida por estudiante.
- **Entrega** — Trabajo subido por un estudiante para una actividad.
- **Calificación** — Resultado numérico de la evaluación de la actividad de un estudiante, de 0 a 10 con hasta un decimal, registrado a partir de su entrega.
- **Aviso de calificación** — Comunicación dirigida al estudiante titular dentro de la plataforma, generada por la primera calificación o por una corrección.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001** — En una materia publicada por su docente asignado, un estudiante con acceso logra consultar la materia, una actividad publicada y los 3 tipos de material en la web. Un video de YouTube no disponible muestra «Video no disponible». En un caso de fallo de reproducción de un video propio, el material muestra «No se pudo reproducir este video». En ambos casos el material sigue visible y el estudiante conserva acceso al resto de los materiales publicados. Solicitar un elemento en borrador o un elemento de una materia en borrador concede cero accesos (FR-001, FR-002, FR-005, FR-006).
- **SC-002** — En un escenario con una cuenta dada de alta por el administrador, el estudiante puede consultar la materia tras recibir acceso de un docente asignado. Tras perder el acceso recibe cero materiales protegidos, incluso si solicita un archivo directamente. Un docente sin asignación realiza cero cambios de acceso en esa materia. La desactivación bloquea el acceso a la plataforma, la reactivación permite iniciar sesión de nuevo y ambas conservan el historial académico (FR-003, FR-004, FR-006).
- **SC-003** — En un recorrido de evaluación, queda registrada una única entrega válida por estudiante y actividad. La comprobación debe rechazar una segunda entrega dentro del plazo y una primera entrega después del plazo. Antes de registrar una calificación, el titular ve «Calificación pendiente». En cuanto el docente guarda la calificación, el titular puede consultar ese mismo resultado. La primera calificación y una corrección aceptada generan cada una un aviso dentro de la plataforma para el titular. Otro estudiante tiene cero accesos al resultado y al aviso (FR-007, FR-009, FR-010).
- **SC-004** — En cada categoría de carga, los archivos de los formatos admitidos que coinciden con el límite se aceptan. Se rechazan todos los casos de formato fuera de la categoría, extensión que no corresponde al tipo y tamaño superior al máximo. En casos independientes, la escala acepta 0, 8.5 y 10, y rechaza -0.1, 10.1 y 8.55. Cada corrección aceptada tiene un registro con su motivo consultable por una persona autorizada. Los intentos de docentes sin asignación y las correcciones sin motivo producen cero cambios de calificación (FR-008, FR-009, FR-011).
- **SC-005** — Los 5 recorridos de aceptación pueden completarse en la web en pantalla de móvil y de escritorio, con controles utilizables por teclado, foco visible y etiquetas comprensibles (FR-012).

## Assumptions

- El alcance del producto es la web responsive. Una app móvil queda fuera de esta especificación.
- Los videos enlazados dependen de su disponibilidad en YouTube.
