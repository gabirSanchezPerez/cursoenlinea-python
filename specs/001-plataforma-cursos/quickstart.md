# Guía de puesta en marcha y validación

Esta guía se ejecuta una vez implementado el diseño. Usar una base local vacía y archivos de prueba. Ejecutar los comandos desde la raíz del repositorio en PowerShell.

## 1. Preparar Windows y MySQL

Usar CPython 3.12 x64 y MySQL 8.0.11 o posterior con InnoDB y utf8mb4 para validar en desarrollo. Preparar una base de desarrollo y un usuario capaz de crear o usar la base de pruebas con los permisos que necesita pytest-django. El proceso de producción utiliza una cuenta con permisos limitados. Proporcionar las credenciales de desarrollo por variables de entorno en la sesión o mediante el gestor de secretos del entorno.

```powershell
py -3.12 -m venv .venv
$python = '.\.venv\Scripts\python.exe'
& $python -m pip install -r requirements/dev.txt
$env:DJANGO_SETTINGS_MODULE = 'config.settings.dev'
$env:DB_HOST = '127.0.0.1'
$env:DB_PORT = '3306'
$env:DB_NAME = 'cursos_dev'
$env:DB_USER = 'cursos_dev'
$env:PRIVATE_MEDIA_ROOT = Join-Path (Get-Location) '.local\private-media'
& $python manage.py check
& $python manage.py migrate
& $python manage.py createsuperuser
```

Proporcionar `DB_PASSWORD` y `DJANGO_SECRET_KEY` antes de ejecutar Django. `createsuperuser` crea el administrador inicial del dominio. Preparar docentes con el mecanismo administrativo del entorno. Las cuentas, materias y archivos para las pruebas automatizadas los preparan las fixtures.

## 2. Compilar el CSS y arrancar

Obtener `tailwindcss-windows-x64.exe` de Tailwind 4.3.5 y guardarlo como `.tools\tailwindcss.exe`. Verificar el SHA-256 `2803583268c53f4713e89943e211081fddb186c0a4a7d07b5c342c6ae853ec95` antes de ejecutarlo. [Binario y suma oficiales](https://github.com/tailwindlabs/tailwindcss/releases/expanded_assets/v4.3.5)

```powershell
Get-FileHash .\.tools\tailwindcss.exe -Algorithm SHA256
& .\.tools\tailwindcss.exe -i .\assets\css\input.css -o .\static\css\app.css --minify
& $python manage.py runserver
```

Para edición usar `--watch` en otra terminal. El paquete de producción contiene `static/css/app.css` ya generado. En el host, usar `config.settings.prod`, `manage.py check --deploy`, migraciones revisadas y `manage.py collectstatic --noinput`. Servir `STATIC_ROOT` como estático. La raíz privada y los temporales se configuran por separado. El host recibe configuración de TLS, orígenes permitidos, nombre de host y demás secretos por variables de entorno.

## 3. Verificación automática

```powershell
& $python -m pytest
& $python -m ruff check .
& $python -m black --check .
& $python manage.py makemigrations --check --dry-run
```

Consolidar resultados por requisito del [plan](plan.md). Ejecutar pruebas de restricciones y carreras en MySQL real. Las pruebas de navegador reproducibles usan Playwright desde Python en desarrollo. Una vez instalados los navegadores de prueba con `& $python -m playwright install chromium`, ejecutar la suite de navegador que se incorpora al proyecto con las pruebas pytest. Mantener los ensayos externos de YouTube fuera de la suite determinista.

## 4. Escenarios con navegador

| Escenario | Comprobación |
| --- | --- |
| Alta y publicación | Crear dos estudiantes y una materia, asignar un docente y conceder acceso solo a uno. Publicar la materia, materiales y actividad de forma independiente. La materia y el elemento deben estar publicados para el acceso de estudiante. |
| Contenido y permisos | Con cuenta autorizada, abrir documento y video embebido, reproducir un MP4 de referencia y hacer un salto. Simular un fallo del video propio y comprobar «No se pudo reproducir este video» y que los otros materiales siguen accesibles. Comprobar que otro estudiante, un anónimo y una cuenta desactivada quedan bloqueados incluso por URL directa. Revocar acceso y repetir una solicitud de rango. |
| Carga y plazo | Subir archivos admitidos de tamaño exacto por categoría. Rechazar un byte adicional, extensión incompatible y formato incorrecto. Subir una entrega válida a tiempo y rechazar tanto el segundo intento válido como una primera entrega después del plazo. |
| Calificación | Ver el estado pendiente, guardar una nota con un decimal y corregirla con motivo. Comprobar valor inmediato, un aviso dentro de la plataforma al titular por evento. Verificar el historial, los límites de escala, el aislamiento entre estudiantes y que nadie fuera de la asignación pueda calificar. |
| YouTube | Inyectar una respuesta de reproductor 100, 101 o 150 y comprobar «Video no disponible» con tarjeta y demás materiales accesibles. Verificar que errores de red o cliente se comunican como fallos de reproducción. Hacer una comprobación manual de la CSP y del reproductor real con el dominio del host. |
| Accesibilidad | Recorrer formularios y materiales con teclado. Verificar foco visible, etiquetas y errores en español, lectura de mensajes de estado, contraste y reflujo en móvil y escritorio. |

## 5. Puerta de despliegue en el host real

1. En una cuenta con autorización, probar una carga real de 200 000 000 bytes por la misma ruta pública de producción. Comprobar que el mínimo efectivo del cuerpo admite el multipart presupuestado, que la app rechaza archivos por encima del límite y que el temporal se limpia. Registrar cuota, tiempos y espacio libre.
2. En las herramientas de red del navegador, confirmar GET completo, HEAD, rango inicial, abierto y de sufijo, `206` con cabeceras correctas y `416` para un rango comenzando después del final. Comprobar revocación, ausencia de caché pública y privacidad del directorio. Repetir con reproducciones simultáneas mientras otro usuario navega y registra una entrega.
3. Verificar WSGI, copia de seguridad y restauración de MySQL y archivos privados y ejecución del mantenimiento programado por cron. Consultar [contrato](contracts/web.md) e [investigación](research.md) para resultados esperados.
