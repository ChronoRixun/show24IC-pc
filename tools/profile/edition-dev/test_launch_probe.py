import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from launch_probe import environment


class LaunchTests(unittest.TestCase):
    def test_scratch_launch_matches_show24(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp).resolve()
            manifest = folder / "manifest.txt"
            manifest.touch()
            with patch.dict(os.environ, BB_READBACK_TARGETS="", BB_EDITION="stale",
                            BB_MODS_MANIFEST="stale", BB_ONLINE="1"):
                for overlay in (manifest, None):
                    env = environment(folder, overlay)
                    self.assertEqual(env["BB_READBACK_TARGETS"], "256x512")
                    self.assertEqual(env["BB_READBACK_SMALL_BUFFERS"], "1")
                    self.assertEqual(env["BB_READBACK_SMALL_GATE"], "1")
                    self.assertEqual(env["BB_READBACK_SMALL_MAX"], "4096")
                    self.assertEqual(env["BB_GPU_USER_DIR"], str(folder / "user"))
                    self.assertEqual(env["BB_PAD_FILE"], str(folder / "pad.txt"))
                    self.assertEqual(env["SDL_WINDOW_ACTIVATE_WHEN_SHOWN"], "0")
                    self.assertNotIn("BB_ONLINE", env)
                    if overlay:
                        self.assertEqual(env["BB_EDITION"], "intl-classic")
                        self.assertEqual(env["BB_MODS_MANIFEST"], str(manifest))
                    else:
                        self.assertNotIn("BB_EDITION", env)
                        self.assertNotIn("BB_MODS_MANIFEST", env)
                self.assertEqual(os.environ["BB_READBACK_TARGETS"], "")
