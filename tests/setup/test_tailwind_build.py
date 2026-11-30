import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "scripts" / "build-css.ps1"
CLI = ROOT / ".tools" / "tailwindcss.exe"


@unittest.skipUnless(shutil.which("powershell.exe"), "PowerShell is required")
class TailwindBuildTests(unittest.TestCase):
    def run_build(self, binary, source, output):
        self.assertTrue(BUILD.is_file(), "The Windows Tailwind build script is missing")
        return subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-ExecutionPolicy",
                "RemoteSigned",
                "-File",
                str(BUILD),
                "-BinaryPath",
                str(binary),
                "-InputPath",
                str(source),
                "-OutputPath",
                str(output),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=45,
            check=False,
        )

    def test_hash_mismatch_prevents_invocation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            binary = root / "tailwindcss.exe"
            source = root / "input.css"
            output = root / "output.css"
            binary.write_bytes(b"invalid executable")
            source.write_text("", encoding="utf-8")
            result = self.run_build(binary, source, output)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("SHA-256", result.stderr)
            self.assertFalse(output.exists())

    def test_build_scans_literal_classes_and_writes_minified_css(self):
        self.assertTrue(BUILD.is_file(), "The Windows Tailwind build script is missing")
        if not CLI.is_file():
            self.skipTest(
                "Install the pinned Tailwind binary in .tools to verify output"
            )

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "input.css"
            output = root / "static" / "output.css"
            source.write_text(
                '@import "tailwindcss" source(none);\n@source "./templates";\n',
                encoding="utf-8",
            )
            templates = root / "templates"
            templates.mkdir()
            (templates / "page.html").write_text(
                '<section class="grid grid-cols-3">Course</section>',
                encoding="utf-8",
            )
            result = self.run_build(CLI, source, output)
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            css = output.read_text(encoding="utf-8")
            self.assertIn(".grid{display:grid}", css)
            self.assertIn(".grid-cols-3{", css)
