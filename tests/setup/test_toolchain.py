import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class ToolchainTests(unittest.TestCase):
    def run_tool(self, *arguments):
        env = os.environ.copy()
        env.pop("DJANGO_SETTINGS_MODULE", None)
        env.pop("PYTEST_ADDOPTS", None)
        return subprocess.run(
            [sys.executable, "-m", *arguments],
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
            timeout=45,
            check=False,
        )

    def test_pytest_discovers_tests_and_loads_django_settings(self):
        result = self.run_tool("pytest", "--collect-only", "-q", "tests/setup")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertIn("test_bootstrap.py", result.stdout)

        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            probe = Path(directory) / "test_django_profile.py"
            probe.write_text(
                "def test_settings(settings):\n"
                "    assert settings.SETTINGS_MODULE == 'config.settings.dev'\n",
                encoding="utf-8",
            )
            result = self.run_tool("pytest", "-c", "pyproject.toml", "-q", str(probe))
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)

    def test_ruff_and_black_check_good_and_bad_examples(self):
        with tempfile.TemporaryDirectory() as directory:
            good = Path(directory) / "good.py"
            bad = Path(directory) / "bad.py"
            good.write_text("number = 1\n", encoding="utf-8")
            bad.write_text("import os\n\nnumber=1\n", encoding="utf-8")

            for tool, command, error in (
                ("ruff", "check", "F401"),
                ("black", "--check", "would reformat"),
            ):
                with self.subTest(tool=tool):
                    flags = ("--no-cache",) if tool == "black" else ()
                    valid = self.run_tool(
                        tool, command, *flags, "--config", "pyproject.toml", str(good)
                    )
                    self.assertEqual(valid.returncode, 0, valid.stderr + valid.stdout)
                    invalid = self.run_tool(
                        tool, command, *flags, "--config", "pyproject.toml", str(bad)
                    )
                    self.assertEqual(
                        invalid.returncode, 1, invalid.stderr + invalid.stdout
                    )
                    self.assertIn(error, invalid.stderr + invalid.stdout)
