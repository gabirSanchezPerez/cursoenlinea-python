# Spec 001 — Plataforma de cursos en línea

## 1. Resumen
Plataforma web donde instructores publican materias con materiales (videos propios, videos de YouTube y documentos), los estudiantes se inscriben, consumen contenido, suben actividades y consultan calificaciones.

## 2. Objetivos
- Publicar y organizar contenido por materia.
- Gestionar entrega y calificación de actividades.
- Dar a cada estudiante visibilidad de su progreso y notas.

## 3. Fuera de alcance (v1)
Pagos, certificados, foros, videollamadas, app móvil nativa, SCORM.

## 4. Roles
| Rol | Descripción |
|---|---|
| Administrador | Gestiona usuarios, materias e instructores |
| Instructor | Crea materias, materiales y actividades; califica |
| Estudiante | Se inscribe, ve materiales, entrega actividades, ve notas |

## 5. Requisitos funcionales

### Cuentas
- **RF-01** Registro, inicio/cierre de sesión y recuperación de contraseña.
- **RF-02** Asignación de rol por el administrador.

### Materias
- **RF-03** El instructor crea/edita/archiva materias (título, descripción, imagen, estado borrador/publicada).
- **RF-04** El estudiante explora el catálogo de materias publicadas.
- **RF-05** El estudiante se inscribe y se da de baja de una materia.

### Materiales
- **RF-06** El instructor agrega materiales ordenables a una materia, de tres tipos: video subido, video de YouTube (URL) y documento (PDF, DOCX, PPTX, etc.).
- **RF-07** Para YouTube se valida la URL y se extrae el ID; se reproduce embebido.
- **RF-08** Solo estudiantes inscritos (e instructor/admin) acceden a los materiales.
- **RF-09** El estudiante marca materiales como vistos; se muestra % de avance.

### Actividades
- **RF-10** El instructor crea actividades (título, instrucciones, fecha límite, puntaje máximo, tipos de archivo permitidos).
- **RF-11** El estudiante sube su entrega (uno o varios archivos) antes de la fecha límite; puede reemplazarla hasta el cierre.
- **RF-12** Entregas tardías: se marcan como "tardía" (política configurable por actividad: permitir o bloquear).

### Calificaciones
- **RF-13** El instructor califica una entrega (puntaje ≤ máximo) y deja retroalimentación.
- **RF-14** El estudiante ve sus notas y comentarios; no ve las de otros.
- **RF-15** El instructor ve un reporte de calificaciones por materia y puede exportarlo a CSV.
- **RF-16** Todo cambio de calificación queda auditado (quién, cuándo, valor anterior).

## 6. Requisitos no funcionales
- **RNF-01** Responsive; funcional en navegadores modernos y móvil.
- **RNF-02** Tamaño máximo de archivo: 500 MB video, 20 MB documentos/entregas (configurable).
- **RNF-03** Páginas principales < 2 s con 500 usuarios concurrentes.
- **RNF-04** Contraseñas con hash Argon2; HTTPS obligatorio.
- **RNF-05** Respaldo diario de BD y archivos.
- **RNF-06** Diseño de servicios reutilizables para exponer API (futuro móvil).

## 7. Historias de usuario y criterios de aceptación

### HU-01 Entregar una actividad (RF-11, RF-12)
Como estudiante quiero subir mi tarea para que mi instructor la califique.
- **Dado** que estoy inscrito y la actividad está abierta, **cuando** subo un archivo permitido, **entonces** veo confirmación y la fecha de entrega.
- **Dado** que el archivo excede el tamaño o tiene extensión no permitida, **entonces** se rechaza con mensaje claro.
- **Dado** que pasó la fecha límite y la política es "bloquear", **entonces** no puedo subir.

### HU-02 Ver video de YouTube (RF-06, RF-07)
Como instructor quiero pegar un enlace de YouTube para compartir un video sin subirlo.
- **Dado** una URL válida, **entonces** se guarda y se reproduce embebida.
- **Dado** una URL no válida, **entonces** se muestra un error y no se guarda.

### HU-03 Calificar (RF-13, RF-16)
Como instructor quiero calificar una entrega y comentar.
- **Dado** una entrega, **cuando** guardo puntaje y comentario, **entonces** el estudiante los ve y se registra la auditoría.
- **Dado** un puntaje mayor al máximo, **entonces** se rechaza.

## 8. Preguntas abiertas
- [ ] ¿Las materias tienen cupo o fechas de inicio/fin?
- [ ] ¿Se permite inscripción libre o con aprobación del instructor?
- [ ] ¿Escala de calificación: 0–10, 0–100 o letras?
- [ ] ¿Los videos propios requieren streaming adaptativo o basta descarga progresiva?
- [ ] ¿Se enviarán notificaciones por correo (nueva actividad, calificación)?
