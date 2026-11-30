import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class BootstrapTests(unittest.TestCase):
    def run_python(self, *arguments):
        env = os.environ.copy()
        env.pop("DJANGO_SETTINGS_MODULE", None)
        return subprocess.run(
            [sys.executable, *arguments],
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )

    def test_management_entry_point_passes_system_checks(self):
        self.assertTrue((ROOT / "manage.py").is_file(), "manage.py does not exist yet")
        result = self.run_python("manage.py", "check")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("System check identified no issues", result.stdout)

    def test_wsgi_entry_point_loads_a_django_application(self):
        self.assertTrue(
            (ROOT / "config" / "wsgi.py").is_file(), "config/wsgi.py does not exist yet"
        )
        result = self.run_python(
            "-c", "from config.wsgi import application; assert callable(application)"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
