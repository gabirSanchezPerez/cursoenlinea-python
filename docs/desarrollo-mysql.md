# MySQL para desarrollo

Usa MySQL 8.4 con InnoDB. La base `plataforma_cursos` debe existir con juego de caracteres `utf8mb4` y el usuario `cursos_app` debe tener acceso. La configuración de Django selecciona `utf8mb4`, activa `STRICT_TRANS_TABLES` sin quitar los modos existentes y usa aislamiento READ COMMITTED.

El perfil de desarrollo carga `.env` desde la raíz. Si necesitas crear el archivo, copia `.env.example` y rellena localmente `DJANGO_SECRET_KEY` y `DB_PASSWORD`. Usa `DB_HOST` y `DB_PORT` para indicar la instancia 8.4. Los valores exportados en la sesión tienen precedencia. En producción, suministra las variables como parte del entorno del proceso.

Para verificar desde PowerShell:

```powershell
& .\.venv\Scripts\python.exe manage.py check
& .\.venv\Scripts\python.exe -m unittest discover -s tests/setup -p test_mysql_connection.py -v
```

La prueba de conexión ejecuta `SELECT 1` y consulta la configuración de la sesión y de la base. Un resultado omitido indica que falta la contraseña local. La preparación de la fase 1 no ejecuta migraciones.
