import io
from contextlib import redirect_stdout, redirect_stderr
import json
import os
from pathlib import Path
import runpy
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch
import urllib.error

ROOT = Path(__file__).resolve().parents[1]


class VanillaUpdates(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "bin").mkdir()
        (self.root / "template").mkdir()
        self.script = self.root / "bin/00-check-vanilla"
        shutil.copyfile(ROOT / "bin/00-check-vanilla", self.script)
        self.versions = self.root / "template/vanilla-versions"
        self.original = "".join(
            f"{version} https://www.terraria.org/api/download/pc-dedicated-server/terraria-server-{version.replace('.', '')}.zip\n"
            for version in ("1.4.6.2", "1.4.5.8", "1.4.4.9", "1.4.3.6", "1.4.2.3", "1.4.1.2")
        )
        self.versions.write_text(self.original)

    def run_check(self, names, content_type="application/zip", dry_run=False, raw=False, error=None, errors=None):
        def request(req, timeout):
            if errors:
                raise errors.pop(0)
            if error:
                raise error
            if req.get_method() == "HEAD":
                response = io.BytesIO()
                response.headers = {"Content-Type": content_type}
                return response
            return io.BytesIO(names if raw else json.dumps(names).encode())

        cwd = os.getcwd()
        try:
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()), \
                 patch("urllib.request.urlopen", side_effect=request) as mocked_request, \
                 patch("time.sleep") as mocked_sleep, \
                 patch.object(sys, "argv", [str(self.script)] + (["--dry-run"] if dry_run else [])), \
                 patch.dict(os.environ, {"CHECK_VANILLA_MESSAGE_FILE": ""}):
                try:
                    runpy.run_path(str(self.script), run_name="__main__")
                except SystemExit as exc:
                    return exc.code
                finally:
                    self.request_count = mocked_request.call_count
                    self.retry_delays = [call.args[0] for call in mocked_sleep.call_args_list]
            return 0
        finally:
            os.chdir(cwd)

    def test_unchanged(self):
        self.assertEqual(self.run_check(["terraria-server-1462.zip"] * 2), 0)
        self.assertEqual(self.versions.read_text(), self.original)

    def test_patch_replaces_only_its_line(self):
        self.assertEqual(self.run_check(["terraria-server-1463.zip"]), 0)
        self.assertEqual(self.versions.read_text(), self.original.replace("1.4.6.2", "1.4.6.3").replace("1462.zip", "1463.zip"))

    def test_new_line_preserves_all_older_lines(self):
        self.assertEqual(self.run_check(["terraria-server-1470.zip"]), 0)
        self.assertEqual(self.versions.read_text().splitlines()[1:], self.original.splitlines())

    def test_dry_run(self):
        self.assertEqual(self.run_check(["terraria-server-1463.zip"], dry_run=True), 0)
        self.assertEqual(self.versions.read_text(), self.original)

    def test_untrusted_responses_leave_manifest_untouched(self):
        for names in ([], ["terraria-server-1463.zip", "terraria-server-1464.zip"],
                      ["terraria-server-14100.zip"], ["terraria-server-1458.zip"],
                      ["terraria-server-1461.zip"], ["../../unexpected.zip"]):
            with self.subTest(names=names):
                self.assertEqual(self.run_check(names), 1)
                self.assertEqual(self.versions.read_text(), self.original)
        self.assertEqual(self.run_check(b"<html>", raw=True), 1)
        self.assertEqual(self.run_check(["terraria-server-1463.zip"], "text/html"), 1)
        self.assertEqual(self.run_check([], error=urllib.error.URLError("offline")), 75)
        self.assertEqual(self.versions.read_text(), self.original)

    def test_retry_after_521_and_recover(self):
        error = urllib.error.HTTPError("https://terraria.org", 521, "Origin down", {}, None)
        self.assertEqual(self.run_check(["terraria-server-1463.zip"], errors=[error]), 0)
        self.assertEqual(self.request_count, 3)  # two GETs, one HEAD
        self.assertEqual(self.retry_delays, [5])
        self.assertIn("1.4.6.3", self.versions.read_text())

    def test_521_exhausted_does_not_change_manifest(self):
        errors = [urllib.error.HTTPError("https://terraria.org", 521, "Origin down", {}, None)
                  for _ in range(3)]
        self.assertEqual(self.run_check([], errors=errors), 75)
        self.assertEqual(self.request_count, 3)
        self.assertEqual(self.retry_delays, [5, 10])
        self.assertEqual(self.versions.read_text(), self.original)

    def test_404_is_not_retryable(self):
        error = urllib.error.HTTPError("https://terraria.org", 404, "Not found", {}, None)
        self.assertEqual(self.run_check([], error=error), 1)
        self.assertEqual(self.request_count, 1)
        self.assertEqual(self.retry_delays, [])
        self.assertEqual(self.versions.read_text(), self.original)

    def test_numeric_sort_and_rollback_against_double_digit_version(self):
        self.versions.write_text("1.4.10.0 https://example.invalid/terraria-server-14100.zip\n" + self.original)
        existing = self.versions.read_text()
        self.assertEqual(self.run_check(["terraria-server-1499.zip"]), 1)
        self.assertEqual(self.versions.read_text(), existing)


if __name__ == "__main__":
    unittest.main()
