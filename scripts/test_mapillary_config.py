# SPDX-License-Identifier: CC0-1.0
import getpass
from pathlib import Path
import os
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless
from unittest.mock import patch
import warnings

from configurar_mapillary import configure
from mapillary_auth import mapillary_token


@skipUnless(os.name == "posix", "The private terminal helper is for POSIX")
class ConfigureTest(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        patcher = patch.dict(os.environ, {"HOME":tmp.name, "MAPILLARY_ACCESS_TOKEN":""})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.messages = []
        self.file = self.home / ".config/open-pty/mapillary.token"
        self.example = "|".join(("MLY", "123", "fixture_ONLY"))

    def run_prompt(self, response):
        return configure(self.home, lambda _:response, self.messages.append)

    def test_private_client(self):
        self.assertEqual(self.run_prompt(self.example), 0)
        self.assertEqual(self.file.stat().st_mode & 0o777, 0o600)
        self.assertEqual(mapillary_token(), self.example)
        self.assertNotIn(self.example, str(self.messages))

    def test_never_replace(self):
        self.run_prompt(self.example)
        configure(self.home, lambda _:self.fail("Unexpected prompt"), self.messages.append)
        self.assertEqual(mapillary_token(), self.example)

    def test_invalid_stays_private(self):
        self.assertEqual(self.run_prompt("invalid hidden entry"), 1)
        self.assertNotIn("invalid hidden entry", str(self.messages))
        self.assertFalse(self.file.exists())

    def test_preserve_environment(self):
        os.environ["MAPILLARY_ACCESS_TOKEN"] = self.example
        configure(self.home, lambda _:self.fail("Unexpected prompt"), self.messages.append)
        self.assertFalse(self.file.exists())

    def test_no_link(self):
        self.file.parent.mkdir(parents=True)
        self.file.symlink_to(self.home / "other")
        self.assertEqual(self.run_prompt(self.example), 1)
        self.assertFalse((self.home / "other").exists())

    def test_require_echo_protection(self):
        def unsafe_prompt(_):
            warnings.warn("unprotected input", getpass.GetPassWarning)
            return self.example
        with self.assertRaises(getpass.GetPassWarning):
            configure(self.home, unsafe_prompt)
        self.assertFalse(self.file.exists())

    def test_refuse_shared_folder(self):
        self.file.parent.mkdir(parents=True)
        self.file.parent.chmod(0o777)
        self.assertEqual(self.run_prompt(self.example), 1)
        self.assertFalse(self.file.exists())
