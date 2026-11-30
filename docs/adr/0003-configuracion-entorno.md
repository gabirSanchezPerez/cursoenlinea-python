# ADR 0003 · Configuración de desarrollo con .env

**Decisión** — Usar python-dotenv en el perfil de desarrollo para cargar el archivo local solicitado para MySQL. Las variables de la sesión tienen precedencia y los valores del archivo se cargan sin interpolación. Producción lee las variables del proceso.

**Motivo** — Permite representar contraseñas con caracteres especiales en PowerShell sin duplicar la configuración en cada sesión. Git excluye el archivo local y el repositorio contiene una plantilla con los secretos vacíos.
