"""Synthetic checks for the International Classic originals inventory and report."""
from contextlib import redirect_stderr, redirect_stdout
import hashlib
import io
import json
import os
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

EDITION = Path(__file__).resolve().parents[1] / "edition"
sys.path.insert(0, str(EDITION))
import build_overlay
import originals


class OriginalsTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="originals base ")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.game = self.root / "Game edición"
        self.store = self.root / "Originals é"
        self.source = self.root / "Backups" / "Backup edición"
        self.report = self.root / "Report é.json"
        self.rows = [(f"PS4/{group}.bin", group, hashlib.sha256(group.encode()).hexdigest())
                     for group in ("rosters", "logos", "uniforms", "menus")]
        self.total = sum(len(group) for _, group, _ in self.rows)
        for path, group, _ in self.rows:
            dest = self.game / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(group.encode())

    def scan(self, source=None):
        output = io.StringIO()
        with redirect_stdout(output):
            report = originals.scan(self.game, self.store, self.rows, self.total, source=source)
        progress = output.getvalue().splitlines()
        self.assertEqual(len(progress), len(self.rows))
        return report, progress[-1]

    def test_inventory(self):
        rows = originals.inventory()
        capability = json.loads((EDITION / "originals-v1.json").read_bytes())
        self.assertEqual(capability, dict(schema=1, files=len(rows), bytes=originals.TOTAL_BYTES))
        self.assertEqual(len(rows), 160)
        base = os.environ.get("SHOW24_BASE")
        if base:
            self.assertEqual(sum((Path(base) / path).stat().st_size for path, _, _ in rows),
                             capability["bytes"])
        counts = {group: sum(row[1] == group for row in rows)
                  for group in ("rosters", "logos", "uniforms", "menus")}
        self.assertEqual(counts, dict(rosters=11, logos=29, uniforms=114, menus=6))
        self.assertEqual({(path, digest) for path, group, digest in rows if group == "menus"},
                         {(path, digest) for path, _, digest in originals.menu_inventory()})

    @unittest.skipUnless(os.environ.get("IC_EDITION_TEST"), "set IC_EDITION_TEST to the edition test executable")
    def test_engine_menu_inventory(self):
        output = subprocess.check_output([os.environ["IC_EDITION_TEST"], "--menu-inventory"], text=True)
        engine = [(path, int(size), digest) for path, size, digest in
                  (line.split() for line in output.splitlines())]
        self.assertEqual(engine, originals.menu_inventory())

    def test_complete(self):
        report, last_progress = self.scan()
        self.assertEqual(report, dict(schema=1, complete=True, checked=4, bytes=self.total, files=[]))
        self.assertEqual(last_progress, f"originals 4/4 {self.total}/{self.total}")

    def test_reports_each_kind_in_every_group(self):
        for rel, group, expected in self.rows:
            path = self.game / rel
            bad = group.upper().encode()
            for state in ("changed", "missing", "unreadable"):
                with self.subTest(group=group, state=state):
                    path.unlink()
                    if state == "changed":
                        path.write_bytes(bad)
                    elif state == "unreadable":
                        path.mkdir()
                    report, _ = self.scan()
                    self.assertFalse(report["complete"])
                    self.assertEqual(report["files"], [dict(
                        path=rel, group=group, state=state, expected=expected,
                        found=hashlib.sha256(bad).hexdigest() if state == "changed" else None,
                        size=len(bad) if state == "changed" else None, where=str(path), source_state=None)])
                    if path.is_dir():
                        path.rmdir()
                    path.write_bytes(group.encode())

    def test_multiple_and_store_precedence(self):
        for rel, _, _ in self.rows[:3]:
            (self.game / rel).unlink()
        rel, group, _ = self.rows[0]
        stored = self.store / rel
        stored.parent.mkdir(parents=True)
        stored.write_bytes(group.encode())
        report, _ = self.scan()
        self.assertEqual([entry["path"] for entry in report["files"]],
                         [row[0] for row in self.rows[1:3]])

    def test_report_utf8_and_protected_game(self):
        originals.write_json(self.report, {"name": "edición"})
        self.assertEqual(json.loads(self.report.read_text(encoding="utf-8")), {"name": "edición"})
        with self.assertRaisesRegex(ValueError, "outside"):
            originals.validate_report(self.game / "report.json", (self.game,))


    def collect(self, source=None):
        with (patch.object(originals, "inventory", return_value=self.rows),
              patch.object(originals, "TOTAL_BYTES", self.total), redirect_stdout(io.StringIO())):
            return originals.check(self.game, self.store, self.report, collect=True, source=source)

    def test_collection_and_repair(self):
        rel, group, _ = self.rows[-1]
        path = self.game / rel
        path.unlink()
        self.assertEqual(self.collect(), 3)
        marker = self.store / "originals.json"
        self.assertFalse(marker.exists())
        self.assertEqual(len(json.loads(self.report.read_bytes())["files"]), 1)
        first = self.store / self.rows[0][0]
        first_mtime = first.stat().st_mtime_ns
        path.write_bytes(group.encode())
        self.assertEqual(self.collect(), 0)
        self.assertEqual(first.stat().st_mtime_ns, first_mtime)
        self.assertEqual(json.loads(marker.read_bytes()), {
            "schema": 1, "complete": True, "bytes": self.total,
            "files": sorted([dict(path=rel, sha256=digest, size=len(group))
                             for rel, group, digest in self.rows], key=lambda file: file["path"]),
        })
        for rel, _, _ in self.rows:
            self.assertFalse((self.game / rel).samefile(self.store / rel))
            self.assertEqual((self.game / rel).read_bytes(), (self.store / rel).read_bytes())

    def test_interrupted_collect_resumes(self):
        copy = originals.copy_original
        first, second = self.rows[:2]

        def stop(source, target, expected):
            if source == self.game / second[0]:
                raise KeyboardInterrupt
            return copy(source, target, expected)

        with patch.object(originals, "copy_original", side_effect=stop):
            with self.assertRaises(KeyboardInterrupt):
                self.collect()
        self.assertFalse((self.store / "originals.json").exists())
        self.assertTrue((self.store / first[0]).is_file())
        with patch.object(originals, "copy_original", wraps=copy) as copy_remaining:
            self.assertEqual(self.collect(), 0)
            self.assertEqual(copy_remaining.call_count, len(self.rows) - 1)

    def test_write_error_discards_temporary(self):
        rel = self.rows[0][0]
        target = self.store / rel
        with patch.object(originals.os, "fsync", side_effect=OSError(28, "no space left")):
            with self.assertRaisesRegex(OSError, "no space left"):
                self.collect()
        self.assertFalse(target.exists())
        self.assertFalse((self.store / "originals.json").exists())
        self.assertEqual(list(self.store.rglob("*.tmp")), [])
        self.assertEqual(self.collect(), 0)

    def test_overlapping_game_and_store(self):
        for store in (self.game, self.game / "nested", self.root):
            with self.subTest(store=store), self.assertRaisesRegex(ValueError, "overlaps"):
                originals.validate_store(store, (self.game,))

    def test_rejects_symlink_and_hard_link_in_store(self):
        self.store.mkdir()
        path = self.store / "file"
        path.hardlink_to(self.game / self.rows[0][0])
        with self.assertRaisesRegex(ValueError, "unsafe link"):
            self.collect()
        path.unlink()
        try:
            path.symlink_to(self.game, target_is_directory=True)
        except OSError as exc:
            self.skipTest(f"Cannot create a directory symlink: {exc}")
        with self.assertRaisesRegex(ValueError, "unsafe link"):
            self.collect()
        path.unlink()

    @unittest.skipUnless(os.name == "nt", "Windows junction test")
    def test_rejects_junction_in_store(self):
        self.store.mkdir()
        junction = self.store / "junction"
        subprocess.run(["cmd", "/c", "mklink", "/J", str(junction), str(self.game)],
                       check=True, capture_output=True)
        self.addCleanup(junction.rmdir)
        with self.assertRaisesRegex(ValueError, "unsafe link"):
            self.collect()


    def input_snapshot(self, root):
        result = {}
        for path in sorted(root.rglob("*")):
            if path.is_file():
                data = hashlib.sha256(path.read_bytes()).hexdigest()
                st = path.stat()
                result[path.relative_to(root)] = (data, st.st_mtime_ns, st.st_ctime_ns)
        return result

    def test_source_only_fills_gaps_and_leaves_both_inputs_unchanged(self):
        shutil.copytree(self.game, self.source)
        rel, group, _ = self.rows[0]
        (self.game / rel).write_bytes(group.upper().encode())
        before = [self.input_snapshot(root) for root in (self.game, self.source)]
        with patch.object(originals, "inspect", wraps=originals.inspect) as reads:
            result, _ = self.scan(self.source)
            self.assertTrue(result["complete"])
            self.assertEqual([call.args[0] for call in reads.call_args_list
                              if self.source in call.args[0].parents], [self.source / rel])
        self.assertFalse(self.store.exists())
        with patch.object(originals, "copy_original", wraps=originals.copy_original) as copies:
            self.assertEqual(self.collect(self.source), 0)
            self.assertEqual([call.args[0] for call in copies.call_args_list
                              if self.source in call.args[0].parents], [self.source / rel])
        self.assertEqual(before, [self.input_snapshot(root) for root in (self.game, self.source)])
        self.assertEqual((self.store / rel).read_bytes(), group.encode())

    def test_source_diagnostics_preserve_base_details(self):
        shutil.copytree(self.game, self.source)
        for (rel, group, expected), source_state in zip(self.rows, ("missing", "changed", "unreadable")):
            base, source = self.game / rel, self.source / rel
            base.write_bytes(group.upper().encode())
            if source_state == "missing":
                source.unlink()
            elif source_state == "changed":
                source.write_bytes(group[::-1].encode())
            else:
                source.unlink()
                source.mkdir()
            result, _ = self.scan(self.source)
            row = result["files"][-1]
            self.assertEqual(row, dict(path=rel, group=group, state="changed", expected=expected,
                                       found=hashlib.sha256(group.upper().encode()).hexdigest(),
                                       size=len(group), where=str(base), source_state=source_state))
            self.assertEqual(result["bytes"], self.total)
        self.assertEqual(self.collect(self.source), 3)
        self.assertFalse((self.store / "originals.json").exists())
        self.assertEqual(len(json.loads(self.report.read_bytes())["files"]), 3)

    def test_overlapping_source_and_report(self):
        self.source.mkdir(parents=True)
        for store in (self.source, self.source / "nested", self.source.parent):
            with self.subTest(store=store), self.assertRaisesRegex(ValueError, "overlaps"):
                originals.validate_scan(self.game, store, self.source, self.report, self.rows)
        with self.assertRaisesRegex(ValueError, "outside"):
            originals.validate_scan(self.game, self.store, self.source, self.source / "report.json", self.rows)

    def test_bad_arguments_one_stderr_line(self):
        cmd = [sys.executable, "-I", EDITION / "build_overlay.py", "--game", self.game,
               "--out", self.root / "pack", "--source", self.source]
        process = subprocess.run(cmd, check=False, capture_output=True, text=True)
        self.assertEqual(process.returncode, 1)
        self.assertEqual(process.stdout, "")
        self.assertEqual(process.stderr.splitlines(), ["build requires --out and does not take --report or --source"])


    def test_failure_reason_is_the_first_stderr_line(self):
        for error, message in (
            (build_overlay.Refused("required file missing"), "required file missing"),
            (build_overlay.Refused(), "edition pack build failed: Refused"),
            (ValueError(), "edition pack build failed: ValueError"),
            (OSError(28, "no space left"), "[Errno 28] no space left"),
            (PermissionError(13, "folder is unreadable"), "[Errno 13] folder is unreadable"),
        ):
            stderr = io.StringIO()
            argv = ["build_overlay.py", "--collect", "--game", str(self.game), "--originals",
                    str(self.store), "--report", str(self.report)]
            with (self.subTest(error=repr(error)), patch.object(sys, "argv", argv),
                  patch.object(originals, "check", side_effect=error), redirect_stderr(stderr)):
                self.assertEqual(build_overlay.main(), 1)
                lines = stderr.getvalue().splitlines()
                self.assertEqual(len(lines), 1)
                self.assertIn(message, lines[0])


if __name__ == "__main__":
    unittest.main()
