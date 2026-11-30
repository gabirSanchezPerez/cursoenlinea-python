import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENVIRONMENT = {
    "DJANGO_SECRET_KEY": "test-secret-" * 6,
    "DJANGO_ALLOWED_HOSTS": "cursos.example.test, portal.example.test",
    "DJANGO_CSRF_TRUSTED_ORIGINS": "https://cursos.example.test",
    "DB_NAME": "plataforma_cursos",
    "DB_USER": "cursos_app",
    "DB_PASSWORD": "test-only",
    "PRIVATE_MEDIA_ROOT": str(ROOT / ".local" / "private-media"),
}


class SettingsTests(unittest.TestCase):
    def run_settings(self, profile, code, **overrides):
        env = {**os.environ, **ENVIRONMENT, **overrides}
        env["DJANGO_SETTINGS_MODULE"] = f"config.settings.{profile}"
        return subprocess.run(
            [sys.executable, "-c", "from django.conf import settings; " + code],
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )

    def test_development_reads_environment_and_does_not_redirect_local_http(self):
        result = self.run_settings(
            "dev",
            "assert settings.DEBUG; assert not settings.SECURE_SSL_REDIRECT; "
            "assert settings.TIME_ZONE == 'UTC'; "
            "assert settings.ALLOWED_HOSTS == ['cursos.example.test', 'portal.example.test']",
            DJANGO_TIME_ZONE="UTC",
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_production_enables_secure_configuration(self):
        result = self.run_settings(
            "prod",
            "assert not settings.DEBUG; assert settings.SECURE_SSL_REDIRECT; "
            "assert settings.SESSION_COOKIE_SECURE; assert settings.CSRF_COOKIE_SECURE; "
            "assert settings.CSRF_TRUSTED_ORIGINS == ['https://cursos.example.test']; "
            "assert settings.SECURE_PROXY_SSL_HEADER is None",
            DJANGO_TRUST_PROXY="0",
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_production_requires_secret_and_hosts(self):
        for key in ("DJANGO_SECRET_KEY", "DJANGO_ALLOWED_HOSTS"):
            with self.subTest(key=key):
                result = self.run_settings(
                    "prod", "assert not settings.DEBUG", **{key: ""}
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("ImproperlyConfigured", result.stderr)
                self.assertIn(key, result.stderr)
