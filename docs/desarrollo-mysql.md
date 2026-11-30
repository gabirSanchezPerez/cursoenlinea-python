# MySQL para desarrollo

En desarrollo se valida MySQL 8.0.11 o posterior con InnoDB, según el mínimo del backend de Django 5.2. El objetivo de producción es MySQL 8.4 LTS. La base `plataforma_cursos` debe existir con juego de caracteres `utf8mb4` y el usuario `cursos_app` debe tener acceso. Cada conexión de Django selecciona `utf8mb4`, activa `STRICT_TRANS_TABLES` sin quitar los modos existentes, fija InnoDB y usa aislamiento READ COMMITTED. [Backend MySQL de Django](https://docs.djangoproject.com/en/5.2/ref/databases/#mysql-notes)

El perfil de desarrollo carga `.env` desde la raíz. Si necesitas crear el archivo, copia `.env.example` y rellena localmente `DJANGO_SECRET_KEY` y `DB_PASSWORD`. Usa `DB_HOST` y `DB_PORT` para indicar la instancia. Los valores exportados en la sesión tienen precedencia. En producción, suministra las variables como parte del entorno del proceso.

Para verificar desde PowerShell:

```powershell
& .\.venv\Scripts\python.exe manage.py check
& .\.venv\Scripts\python.exe -m unittest discover -s tests/setup -p test_mysql_connection.py -v
```

La prueba de conexión ejecuta `SELECT 1` y consulta la configuración de la sesión y de la base. Un resultado omitido indica que falta la contraseña local. La preparación de la fase 1 no ejecuta migraciones.
