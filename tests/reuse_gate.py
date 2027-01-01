"""Offline checks for the repeated-use packaging gate."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase, main

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import reuse_gate as gate


class ReuseGate(TestCase):
    def setUp(self):
        self.rows = [
            dict(cycle=n, phase=p, workers=[(8, 10, 12)] * gate.WORKERS)
            for n in range(1, gate.CYCLES + 1) for p in ("loaded", "edited", "reset")
        ]

    def test_limit_includes_the_last_reset_and_high_water_mark(self):
        self.rows[-1]["workers"][-1] = (8, gate.LIMIT - 1, 12)
        self.assertTrue(gate.summarize(self.rows)["passed"])
        self.rows[-1]["workers"][-1] = (8, gate.LIMIT, 12)
        report = gate.summarize(self.rows)
        self.assertFalse(report["passed"])
        self.assertEqual(report["workers_at_limit"], 1)

    def test_incomplete_or_restarted_workers_fail(self):
        with self.assertRaises(ValueError):
            gate.summarize(self.rows[:-1])
        self.rows[0]["workers"][0] = (8, 20, 30)
        with self.assertRaises(ValueError):
            gate.summarize(self.rows)
        self.rows[0]["workers"].pop()
        with self.assertRaises(ValueError):
            gate.summarize(self.rows)

    def test_stale_labels_are_rejected(self):
        def stale(op, **kwargs):
            if op == "extract":
                return ["Session 001 task 01"]
        with self.assertRaisesRegex(ValueError, "session 2, edit 1"):
            gate.edits(stale, 2)

    def test_changed_fixture_fails_before_launch(self):
        with TemporaryDirectory() as root:
            folder = Path(root)
            (folder / "todos.html").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "asset changed"):
                gate.load_assets(folder)


if __name__ == "__main__":
    main()
