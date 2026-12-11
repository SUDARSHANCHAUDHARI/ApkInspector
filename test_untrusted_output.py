#!/usr/bin/env python3
"""
Tests for untrusted APK data reaching the terminal, plus the size/diff edge cases.
aapt is mocked: no real APK and no Android SDK needed. Stdlib only.

Run:
  python3 -m unittest -v test_untrusted_output
"""
import io
import sys
import tempfile
import unittest
import subprocess
from pathlib import Path
from unittest import mock

import apk_inspector as ai

ESC = "\x1b"
BADGING = ("package: name='com.evil" + ESC + "[2K' versionCode='1' versionName='1.0\r'\n"
           "uses-permission: name='android.permission.CAMERA'\n"
           "uses-permission: name='android.permission.READ_SMS" + ESC + "[1A" + ESC + "[2K'\n")


def fake_run(stdout="", stderr="", code=0):
    return subprocess.CompletedProcess([], code, stdout=stdout, stderr=stderr)


class UntrustedOutputTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def apk(self, name="app.apk", size=2048):
        p = self.dir / name
        p.write_bytes(b"\0" * size)
        return p

    def test_clean_replaces_control_characters(self):
        self.assertEqual(ai.clean("a" + ESC + "[2Kb\r\nc\x00"), "a?[2Kb??c?")
        self.assertEqual(ai.clean("android.permission.CAMERA"), "android.permission.CAMERA")

    def test_info_strips_escapes_from_manifest_strings(self):
        with mock.patch.object(ai, "find_aapt", return_value="/x/aapt2"), \
             mock.patch.object(ai.subprocess, "run", return_value=fake_run(BADGING)):
            d = ai.info(self.apk())
        text = d["package"] + d["version"] + "".join(d["perms"])
        self.assertNotIn(ESC, text)
        self.assertNotIn("\r", text)
        self.assertIn("android.permission.READ_SMS?[1A?[2K", d["perms"])

    def test_error_reason_from_stderr_is_cleaned(self):
        with mock.patch.object(ai, "find_aapt", return_value="/x/aapt2"), \
             mock.patch.object(ai.subprocess, "run",
                               return_value=fake_run(stderr="bad " + ESC + "]0;title\x07", code=1)):
            _, err = ai.aapt_badging(self.apk())
        self.assertNotIn(ESC, err)
        self.assertNotIn("\x07", err)

    def test_dash_file_name_is_passed_as_absolute_path(self):
        p = self.apk("-v.apk")
        with mock.patch.object(ai, "find_aapt", return_value="/x/aapt2"), \
             mock.patch.object(ai.subprocess, "run", return_value=fake_run(BADGING)) as run:
            ai.aapt_badging(p)
        arg = run.call_args[0][0][-1]
        self.assertTrue(Path(arg).is_absolute())
        self.assertFalse(arg.startswith("-"))

    def test_aapt_timeout_is_reported_not_raised(self):
        with mock.patch.object(ai, "find_aapt", return_value="/x/aapt2"), \
             mock.patch.object(ai.subprocess, "run",
                               side_effect=subprocess.TimeoutExpired("aapt2", 120)):
            out, err = ai.aapt_badging(self.apk())
        self.assertEqual(out, "")
        self.assertIn("failed", err)

    def test_human_negative_sizes(self):
        self.assertEqual(ai.human(1500), "1 KB")
        self.assertEqual(ai.human(-1500), "-1 KB")
        self.assertEqual(ai.human(-2 * 1024 * 1024), "-2.00 MB")

    def test_missing_second_file_exits_1(self):
        p = self.apk()
        argv = ["apk_inspector.py", str(p), str(self.dir / "missing.apk")]
        with mock.patch.object(sys, "argv", argv), \
             mock.patch.object(ai, "find_aapt", return_value=""), \
             mock.patch("sys.stdout", new=io.StringIO()) as out, \
             mock.patch("sys.stderr", new=io.StringIO()):
            with self.assertRaises(SystemExit) as cm:
                ai.main()
        self.assertEqual(cm.exception.code, 1)
        self.assertIn("not found", out.getvalue())


if __name__ == "__main__":
    unittest.main()
