import os
import subprocess
import sys
import unittest
from pathlib import Path

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[2]


class MySQLConnectionTests(unittest.TestCase):
    def run_django(self, source, overrides=None):
        env = {**os.environ, **(overrides or {})}
        env["DJANGO_SETTINGS_MODULE"] = "config.settings.dev"
        return subprocess.run(
            [sys.executable, "-c", source],
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )

    def test_django_configures_mysql_from_environment(self):
        result = self.run_django(
            """from django.conf import settings
db = settings.DATABASES.get("default", {})
assert db.get("ENGINE") == "django.db.backends.mysql", "MySQL backend is not configured"
assert db["NAME"] == "plataforma_cursos"
assert db["USER"] == "cursos_app"
assert db["HOST"] == "127.0.0.1"
assert db["PORT"] == "3306"
assert db["PASSWORD"] == "test-only"
assert db["OPTIONS"]["charset"] == "utf8mb4"
assert "STRICT_TRANS_TABLES" in db["OPTIONS"]["init_command"]
assert db["OPTIONS"]["isolation_level"] == "read committed"
""",
            {
                "DB_NAME": "plataforma_cursos",
                "DB_USER": "cursos_app",
                "DB_PASSWORD": "test-only",
                "DB_HOST": "127.0.0.1",
                "DB_PORT": "3306",
            },
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_local_mysql_responds_without_creating_tables(self):
        local = dotenv_values(ROOT / ".env", interpolate=False)
        if not os.environ.get("DB_PASSWORD", local.get("DB_PASSWORD")):
            self.skipTest("Local DB_PASSWORD has not been provided")

        result = self.run_django("""import re

import django
from django.db import connection

django.setup()

with connection.cursor() as cursor:
    cursor.execute("SELECT 1")
    assert cursor.fetchone() == (1,)
    cursor.execute(
        "SELECT DATABASE(), VERSION(), @@character_set_connection, "
        "@@sql_mode, @@transaction_isolation, @@default_storage_engine"
    )
    database, version, charset, sql_mode, isolation, engine = cursor.fetchone()
    assert database == "plataforma_cursos", database
    version_number = re.match(r"[0-9]+[.][0-9]+[.][0-9]+", version)
    assert version_number and "mariadb" not in version.casefold(), version
    assert tuple(map(int, version_number[0].split("."))) >= (8, 0, 11), version
    assert charset == "utf8mb4", charset
    assert "STRICT_TRANS_TABLES" in sql_mode.split(","), sql_mode
    assert isolation == "READ-COMMITTED", isolation
    assert engine == "InnoDB", engine
    cursor.execute(
        "SELECT DEFAULT_CHARACTER_SET_NAME FROM INFORMATION_SCHEMA.SCHEMATA "
        "WHERE SCHEMA_NAME = DATABASE()"
    )
    assert cursor.fetchone() == ("utf8mb4",)
""")
        self.assertEqual(result.returncode, 0, result.stderr)
