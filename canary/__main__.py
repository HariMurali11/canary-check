import argparse
import csv
import json
import sys
from dataclasses import asdict

from .analyze import analyze


def read(path):
    with open(path, newline="") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise ValueError(f"no data in {path}")
    return {k: [float(r[k]) for r in rows if r[k]] for k in rows[0]}


def main(argv=None):
    p = argparse.ArgumentParser(prog="canary")
    p.add_argument("baseline")
    p.add_argument("canary")
    p.add_argument("--higher-is-better", nargs="*", default=[])
    p.add_argument("--alpha", type=float, default=0.05)
    p.add_argument("--tolerance", type=float, default=0.02)
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    try:
        baseline, new = read(a.baseline), read(a.canary)
        unknown = set(a.higher_is_better) - set(baseline)
        if unknown:
            raise ValueError(f"unknown metric in --higher-is-better: {', '.join(sorted(unknown))}")
        reports = analyze(baseline, new, set(a.higher_is_better), a.alpha, a.tolerance)
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    ok = bool(reports) and all(r.verdict == "pass" for r in reports)
    if a.json:
        print(json.dumps({"promote": ok, "metrics": [asdict(r) for r in reports]}, indent=2))
    else:
        for r in reports:
            print(f"{r.name:16}{r.verdict:8} change {r.relative:+.1%}  p={r.p_value:.4f}")
        print("PROMOTE" if ok else "HOLD")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
