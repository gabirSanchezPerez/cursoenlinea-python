# Contrato web

La superficie consiste en páginas HTML y formularios Django. Los nombres de ruta son el contrato del navegador. Las operaciones de escritura usan POST con CSRF, validación de servidor y redirección tras éxito. Los formularios inválidos vuelven a mostrar errores en español sin registrar cambios. La autenticación usa sesión. Para páginas privadas, el anónimo se deriva a inicio de sesión. Las solicitudes de archivos sin autorización obtienen `404` sin cuerpo protegido ni metadatos del archivo. Las operaciones sobre un objeto fuera del alcance del actor devuelven `404` o `403` según si su existencia puede revelarse.

| Ruta propuesta | Método | Actor y resultado |
| --- | --- | --- |
| `/cuenta/entrar/`, `/cuenta/salir/` | GET/POST, POST | Inicio y cierre de sesión. Una cuenta desactivada carece de acceso. |
| `/gestion/estudiantes/`, `/gestion/estudiantes/{id}/` | GET, POST de alta/edición/desactivar/reactivar | Administrador sobre cuentas de estudiantes. |
| `/gestion/materias/`, `/gestion/materias/{id}/asignaciones/` | GET, POST | Administrador crea una materia en borrador y asigna docentes. |
| `/docencia/materias/{id}/` y acciones de publicar, materiales, actividades e inscripciones | GET, POST | Docente asignado. Crear material y actividad, publicar cada recurso y conceder o retirar acceso. |
| `/materias/`, `/materias/{id}/` | GET | Estudiante activo con acceso. Listar materias publicadas y mostrar solo elementos publicados. |
| `/actividades/{id}/`, `/actividades/{id}/entrega/` | GET, POST multipart | Estudiante activo con acceso. Enviar un archivo válido hasta el plazo, una vez por actividad. |
| `/docencia/entregas/{id}/calificacion/` | GET, POST | Docente asignado. Registrar valor o corregir con motivo y revisión. Mostrar historial autorizado. |
| `/mis-calificaciones/`, `/mis-avisos/` | GET | Estudiante activo titular. Mostrar notas guardadas, estado pendiente y avisos privados. |
| `/materiales/{id}/archivo/`, `/entregas/{id}/archivo/` | GET, HEAD | Archivo propio según rol, pertenencia, publicación, vigencia y titularidad aplicables. |

Las URLs solo identifican recursos. La política comprueba cuenta activa, asignación, inscripción y titularidad con datos de servidor. Para descargar material, un docente asignado puede preparar borradores y un estudiante necesita materia y elemento publicados e inscripción vigente. Para archivos de entrega, limitar a titular autorizado y docente asignado, y aplicar vigencia del registro y de la materia. Las consultas de calificaciones y avisos del estudiante se filtran por titularidad. El rol de administrador de cuentas carece por sí solo de permiso sobre datos académicos sensibles.

## Descarga privada y rangos

| Solicitud que supera autorización | Respuesta |
| --- | --- |
| GET de documento o entrega | `200`, longitud y tipo validados. Adjuntar con nombre seguro. |
| GET de video sin Range | `200`, `Content-Type: video/mp4`, `Accept-Ranges: bytes`, longitud completa. |
| GET de video con un rango válido y satisfacible | `206`, `Content-Range: bytes inicio-fin/total`, longitud exacta y los bytes solicitados. Se admiten inicio/fin, rango abierto y sufijo. |
| GET de video con un rango válido e insatisfacible | `416`, `Content-Range: bytes */total`, sin bytes del archivo. |
| GET de video con varias partes o Range malformado | Ignorar ese encabezado y servir `200` de acuerdo con el perfil de rangos simples. |
| GET con If-Range y etiqueta no coincidente | `200` completo. Usar ETag fuerte derivada de contenido para evaluar If-Range. Otros validadores no admitidos se tratan como no coincidentes. |
| HEAD | `200` con metadatos de GET completo, sin cuerpo. Range se ignora en HEAD. |

Siempre usar `Cache-Control: private, no-store` en las respuestas privadas, `X-Content-Type-Options: nosniff` y tipo de contenido validado. El proxy conserva los encabezados y evita comprimir o transformar estos cuerpos. Cada petición, incluido un salto a otro rango, evalúa permisos de nuevo. [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html#section-14)

Ante un error de reproducción de video propio, la tarjeta permanece visible y anuncia «No se pudo reproducir este video». Los demás materiales publicados permanecen accesibles.

## Reproductor YouTube

El formulario permite ID o URL HTTPS admitida. El servidor guarda el ID validado y el navegador carga un reproductor oficial embebido a partir del ID. Proveer título accesible al iframe y un mensaje legible por tecnologías de asistencia. Los errores documentados de video eliminado, privado o con inserción deshabilitada muestran «Video no disponible» en el mismo material y dejan disponibles los demás materiales. Los errores temporales mantienen la tarjeta e indican que puede reintentarse la reproducción. [ADR](../../../docs/adr/0002-reproductor-youtube.md)

## Avisos de calificaciones

La primera calificación y cada corrección aceptada crean un aviso dentro de la plataforma. La página de avisos se filtra por estudiante titular y enlaza a la página autenticada de sus calificaciones. La prueba de contrato comprueba ambos disparadores, la unicidad por evento y el aislamiento entre estudiantes.
