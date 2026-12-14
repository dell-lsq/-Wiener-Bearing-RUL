"""Input is local, numeric data only. One bearing per input."""
import csv
import math
import random
import re
from pathlib import Path


def demo(seed=42, change=60):
    """Synthetic observations through t=100, with a missing interval."""
    rng = random.Random(seed)
    x = 0.1
    points = [(0, x)]
    for t in range(1, 101):
        drift = 0.002 if t <= change else 0.015
        x += drift + rng.gauss(0, 0.003)
        if t not in (24, 25, 26, 75):
            points.append((t, round(x, 9)))
    return points


def _file(path):
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        raise ValueError("expected a regular non-symlink file")
    if path.stat().st_size > 16 * 1024**2:
        raise ValueError("input exceeds 16 MiB per file")
    return path


def series(path):
    with _file(path).open(encoding="utf-8-sig", newline="") as f:
        rows = csv.reader(f, strict=True)
        if next(rows, []) != ["time", "hi"]:
            raise ValueError("expected CSV header time,hi")
        points = []
        for k, row in enumerate(rows, 2):
            if k > 100001 or len(row) != 2:
                raise ValueError("expected <=100000 rows and exactly two columns")
            points.append((float(row[0]), float(row[1])))
        return points


def _rms(path, column):
    with _file(path).open(encoding="utf-8-sig", newline="") as f:
        rows = csv.reader(f, strict=True)
        header = next(rows, [])
        if len(header) != 2 or not all(any(c.isalpha() for c in s) for s in header):
            raise ValueError("expected two named vibration channels")
        ss = 0.0
        count = 0
        for row in rows:
            if len(row) != 2:
                raise ValueError("expected two values per snapshot row")
            v = float(row[column])
            ss += v*v
            count += 1
        if count != 32768 or not math.isfinite(ss):
            raise ValueError("expected 32768 rows and a finite selected channel")
        return math.sqrt(ss/count)


def snapshots(folder, channel="horizontal", interval=1.0):
    """XJTU-SY format. Keep file-number gaps. Snapshot 1 starts at zero."""
    folder = Path(folder)
    if not math.isfinite(interval) or interval <= 0 or channel not in ("horizontal", "vertical"):
        raise ValueError("check channel and sampling interval")
    if not folder.is_dir() or folder.is_symlink():
        raise ValueError("expected a directory, not a symlink")
    entries = []
    for k, path in enumerate(folder.iterdir()):
        if k >= 10000:
            raise ValueError("more than 10000 directory entries")
        if re.fullmatch(r"[1-9][0-9]{0,7}\.csv", path.name):
            entries.append((int(path.stem), path))
    if not entries:
        raise ValueError("no numbered CSV snapshots found")
    for number, path in sorted(entries):
        t = (number-1)*interval
        if not math.isfinite(t):
            raise ValueError("time overflow")
        yield t, _rms(path, int(channel == "vertical"))
