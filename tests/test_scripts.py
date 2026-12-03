import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path
from zipfile import ZipFile

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


class ScriptTests(unittest.TestCase):
    def run_script(self, script, *args, env=None):
        return subprocess.run(
            [sys.executable, str(SCRIPTS / script), *map(str, args)],
            capture_output=True, text=True, env=env,
        )

    def test_svg_fallback_checks_root_element(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "figure.svg"
            env = dict(os.environ, PATH=directory)
            for content, expected in [
                ('<svg xmlns="http://www.w3.org/2000/svg"/>', 0),
                ("<report/>", 1),
                ("<svg", 1),
            ]:
                with self.subTest(content=content):
                    path.write_text(content, encoding="utf-8")
                    result = self.run_script("validate-svg.py", path, env=env)
                    self.assertEqual(result.returncode, expected, result.stdout + result.stderr)

    def test_invalid_diagram_does_not_write_output(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "drawing.svg"
            for kind, data, error in [
                ("typo", "{}", "Unknown diagram type"),
                ("architecture", '{"edges":[{"from":"101","to":"999"}]}', "unknown node"),
                ("data-flow", '{"nodes":[{"id":"101","label":"A"},{"id":"101","label":"B"}]}',
                 "duplicate node IDs"),
            ]:
                with self.subTest(kind=kind):
                    result = self.run_script("generate-patent-diagram.py", kind, path, data)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(error, result.stderr)
                    self.assertFalse(path.exists())

    @unittest.skipUnless(find_spec("docx"), "requires python-docx")
    def test_missing_drawing_fails_without_saving(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "draft.md"
            source.write_text("# Title\n\n![Figure](diagrams/missing.svg)\n", encoding="utf-8")
            result = self.run_script("export-docx.py", source)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Drawing file not found", result.stderr)
            self.assertFalse(source.with_suffix(".docx").exists())

    @unittest.skipUnless(find_spec("docx") and shutil.which("rsvg-convert"),
                         "requires python-docx and rsvg-convert")
    def test_generated_svg_is_embedded_in_docx(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "draft.md"
            drawings = source.parent / "diagrams"
            drawings.mkdir()
            svg = drawings / "figure.svg"
            result = self.run_script(
                "generate-patent-diagram.py", "architecture", svg,
                '{"nodes":[{"id":"101","label":"A & B"}]}',
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            for reference in ("diagrams/figure.svg", "figure.svg"):
                with self.subTest(reference=reference):
                    source.write_text(f"# Title\n\n![Figure]({reference})\n", encoding="utf-8")
                    result = self.run_script("export-docx.py", source)
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    with ZipFile(source.with_suffix(".docx")) as exported:
                        self.assertTrue(any(name.startswith("word/media/") for name in exported.namelist()))
                        self.assertIn(b"Figure", exported.read("word/document.xml"))
