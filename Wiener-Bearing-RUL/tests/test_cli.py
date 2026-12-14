import csv
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path

from bearing_rul.__main__ import main
from bearing_rul.data import demo, series, snapshots


class DataTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def test_snapshot_order_and_gaps(self):
        for n in (11, 2, 1):
            (self.folder/f"{n}.csv").write_text(
                "Horizontal,Vertical\n" + f"{n},-3\n"*32768, encoding="utf8")
        self.assertEqual(list(snapshots(self.folder)), [(0, 1), (1, 2), (10, 11)])
        self.assertEqual(list(snapshots(self.folder, "vertical", 2)),
                         [(0, 3), (2, 3), (20, 3)])

    def test_short_snapshot(self):
        (self.folder/"1.csv").write_text("x,y\n1,2\n", encoding="utf8")
        with self.assertRaises(ValueError):
            list(snapshots(self.folder))

    def test_reject_text(self):
        p = self.folder/"bad.csv"
        for raw in ("other,hi\n1,2", "time,hi\n1,=1+2", "time,hi\n1,2,3"):
            p.write_text(raw, encoding="utf8")
            with self.assertRaises(ValueError):
                series(p)

    def test_future_is_excluded(self):
        p = self.folder/"history.csv"
        with p.open("w", encoding="utf8", newline="") as f:
            csv.writer(f).writerows([("time","hi"), *demo(), (101, 2.0)])
        out = io.StringIO()
        with redirect_stdout(out):
            main(["predict", str(p), "--threshold", "1.2", "--until", "100"])
        result = json.loads(out.getvalue())
        self.assertEqual(result["as_of"], 100)
        self.assertAlmostEqual(result["rul_mean"], 23.5800292179)
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            main(["predict", str(p), "--threshold", "1.2"])

    def test_bundled_example(self):
        p = Path(__file__).resolve().parents[1]/"examples"/"synthetic.csv"
        self.assertEqual(series(p), demo())
