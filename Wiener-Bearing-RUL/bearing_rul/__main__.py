"""Run with python -m bearing_rul from the repository root."""
import argparse
import csv
import json
import math
import sys

from .data import demo, series, snapshots
from .model import predict


def main(argv=None):
    p = argparse.ArgumentParser(description="Bearing RUL research baseline")
    sub = p.add_subparsers(dest="mode", required=True)
    sub.add_parser("demo", help="synthetic example, threshold 1.2")
    f = sub.add_parser("predict", help="predict from time,hi CSV")
    f.add_argument("csv")
    f.add_argument("--threshold", type=float, required=True)
    f.add_argument("--until", type=float, help="last timestamp included")
    f.add_argument("--min-steps", type=int, default=8)
    x = sub.add_parser("extract", help="write XJTU-SY RMS CSV to stdout")
    x.add_argument("directory")
    x.add_argument("--channel", choices=["horizontal", "vertical"], default="horizontal")
    x.add_argument("--interval", type=float, default=1.0)
    args = p.parse_args(argv)
    try:
        if args.mode == "extract":
            rows = list(snapshots(args.directory, args.channel, args.interval))
            writer = csv.writer(sys.stdout, lineterminator="\n")
            writer.writerow(["time", "hi"])
            writer.writerows(rows)
            return
        if args.mode == "demo":
            result = predict(demo(), 1.2)
            result["source"] = "synthetic; seed=42; arbitrary time units"
        else:
            points = series(args.csv)
            if args.until is not None:
                if not math.isfinite(args.until) or any(not math.isfinite(t) for t, _ in points):
                    raise ValueError("finite timestamps required")
                points = [(t, v) for t, v in points if t <= args.until]
            result = predict(points, args.threshold, args.min_steps)
        print(json.dumps(result, indent=2, allow_nan=False))
    except (ValueError, ArithmeticError, OSError, csv.Error) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
