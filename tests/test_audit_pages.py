import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image


SCRIPT = Path(__file__).resolve().parents[1] / "skills/industrial-product-brochure/scripts/audit_pages.py"


class PageAuditTests(unittest.TestCase):
    def check_folder(self, files, expected, ok, message):
        with tempfile.TemporaryDirectory() as tmp:
            for filename in files:
                Image.new("1", (2100, 2970), 1).save(Path(tmp) / filename)
            result = subprocess.run(
                [sys.executable, str(SCRIPT), tmp, "--expected-pages", str(expected)],
                text=True, capture_output=True,
            )
            self.assertEqual(result.returncode == 0, ok, result.stdout + result.stderr)
            self.assertIn(message, result.stdout + result.stderr)

    def test_empty(self):
        self.check_folder([], 1, False, "No page images")

    def test_missing(self):
        self.check_folder(["P1.png"], 2, False, "Missing pages")

    def test_duplicate(self):
        self.check_folder(["P1.png", "P01.png"], 1, False, "Duplicate")

    def test_extra(self):
        self.check_folder(["P1.png", "P2.png"], 1, False, "Unexpected")

    def test_complete(self):
        self.check_folder(["P1.png", "P2.png"], 2, True, "Audit passed")
