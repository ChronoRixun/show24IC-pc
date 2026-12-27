"""The free-space check before the pack is written. Needs no game."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from edition_paths import RUNTIME
import build_overlay

WHOLE = json.loads((RUNTIME / "pack-size-v1.json").read_bytes())["bytes"]


class SpaceTest(unittest.TestCase):
    def check(self, out, free):
        with patch("shutil.disk_usage", return_value=type("Usage", (), {"free": free})()):
            build_overlay.check_space(str(out))

    def test_new_pack(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "not there yet" / "pack"
            self.check(out, WHOLE + build_overlay.SPARE)
            with self.assertRaisesRegex(build_overlay.Refused, r"^Not enough free space .* needs 602 MB .*, 601 MB are free\. .*Play again\.$"):
                self.check(out, WHOLE + build_overlay.SPARE - 1)
            self.assertFalse(out.exists())  # it only looks

    def test_what_is_there_already_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            old = Path(tmp) / "files/PS4/UI"
            old.mkdir(parents=True)
            (old / "GAME.TEX").write_bytes(bytes(5_000_000))
            self.check(tmp, WHOLE - 5_000_000 + build_overlay.SPARE)
            with self.assertRaises(build_overlay.Refused):
                self.check(tmp, WHOLE - 5_000_001 + build_overlay.SPARE)

    def test_refuses_before_reading_the_game(self):
        with tempfile.TemporaryDirectory() as tmp, patch("shutil.disk_usage", return_value=type("Usage", (), {"free": 0})()):
            with self.assertRaisesRegex(build_overlay.Refused, "Not enough free space"):
                build_overlay.build("no such game", str(Path(tmp) / "pack"))
            self.assertEqual(list(Path(tmp).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
