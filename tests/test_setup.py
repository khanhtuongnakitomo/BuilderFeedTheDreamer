"""Exercise bootstrap behavior without the real team credentials or network."""

from contextlib import redirect_stdout
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from scripts import setup


class TestSetup(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.kit = self.root / "kit"
        self.kit.mkdir()
        self.env = self.kit / ".env.team"
        self.key = self.root / "api-keys.json"

    def test_credentials_optional_private_and_preserved(self):
        output = io.StringIO()
        with redirect_stdout(output):
            setup.configure_team(self.root)
            self.assertFalse(self.env.exists())
            self.key.write_text(json.dumps({"llmVirtualKey": "example-test-value"}))
            setup.configure_team(self.root)
            first = self.env.read_bytes()
            self.assertIn(b"VNPTAI_API_KEY=example-test-value\n", first)
            self.assertIn(setup.GATEWAY.encode(), first)
            self.assertIn(setup.MODELS.encode(), first)
            if os.name == "posix":
                self.assertEqual(self.env.stat().st_mode & 0o077, 0)
            self.key.write_text("invalid")
            setup.configure_team(self.root)
            self.assertEqual(self.env.read_bytes(), first)
        self.assertNotIn("example-test-value", output.getvalue())

    def test_invalid_credentials(self):
        for value in ["{", "[]", "{}", '{"llmVirtualKey":42}',
                      json.dumps({"llmVirtualKey": "example-test-value\nBAD=x"})]:
            with self.subTest(value=value):
                self.key.write_text(value)
                with self.assertRaises(ValueError) as result:
                    setup.configure_team(self.root)
                self.assertNotIn("example-test-value", str(result.exception))
                self.assertFalse(self.env.exists())

    def test_extract_restart_and_conflict(self):
        path = self.root / setup.ARCHIVE
        with zipfile.ZipFile(path, "w") as z:
            z.writestr("kit/RELEASE", "public-100")
            script = zipfile.ZipInfo("kit/tasks/demo/solve.sh")
            script.external_attr = 0o100755 << 16
            z.writestr(script, "#!/bin/sh\n")
        with self.assertRaisesRegex(ValueError, "SHA256"):
            setup.extract_kit(self.root)
        self.assertFalse((self.kit / "RELEASE").exists())
        with patch.object(setup, "SHA256", hashlib.sha256(path.read_bytes()).hexdigest()):
            (self.kit / "team").mkdir()
            self.env.write_text("preserve")
            setup.extract_kit(self.root)
            setup.extract_kit(self.root)
            self.assertEqual(self.env.read_text(), "preserve")
            target = self.kit / "tasks/demo/solve.sh"
            if os.name == "posix":
                self.assertTrue(os.access(target, os.X_OK))
            target.write_text("local edits")
            with self.assertRaisesRegex(ValueError, "conflicts"):
                setup.extract_kit(self.root)
            self.assertEqual(target.read_text(), "local edits")

    def test_unsafe_path_fails_before_extraction(self):
        path = self.root / setup.ARCHIVE
        with zipfile.ZipFile(path, "w") as z:
            z.writestr("kit/RELEASE", "public-100")
            z.writestr("kit/../other", "blocked")
        with patch.object(setup, "SHA256", hashlib.sha256(path.read_bytes()).hexdigest()):
            with self.assertRaisesRegex(ValueError, "Unsafe ZIP"):
                setup.extract_kit(self.root)
        self.assertFalse((self.kit / "RELEASE").exists())
        self.assertFalse((self.root / "other").exists())
