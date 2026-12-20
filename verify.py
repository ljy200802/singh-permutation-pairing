"""Run the published checks in a disposable working directory."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import csv
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent / "reproduction"


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extended", action="store_true",
                        help="compare all 129 degrees and rerun extra checks, including SymPy")
    args = parser.parse_args()
    if not __debug__:
        sys.exit("Please run without -O or PYTHONOPTIMIZE. The checks require assertions.")
    n = 130 if args.extended else 40
    with TemporaryDirectory(prefix="singh-check-") as temp:
        work = Path(temp)
        for src in ROOT.iterdir():
            if src.suffix in (".py", ".csv"):
                shutil.copyfile(src, work / src.name)

        def run(script, *params):
            print(f"\n>>> {script}", *params, flush=True)
            subprocess.run([sys.executable, "-B", script, *map(str, params)],
                           cwd=work, check=True)

        def compare(name, count=None):
            expected = rows(ROOT / name)
            actual = rows(work / name)
            if actual != expected[:count]:
                raise ValueError(f"Recomputed table differs from {name}")
            print(f"OK: {name} ({len(actual)-1} rows)", flush=True)

        run("audit_singh.py", n, min(60, n))
        compare("singh-deficit.csv", n)
        shutil.copyfile(ROOT / "singh-deficit.csv", work / "singh-deficit.csv")
        for check in ["verify100.py", "verify_scan.py", "verify_upper.py"]:
            run(check)
        if args.extended:
            for script, table in [
                ("check_central.py", "central-tv.csv"),
                ("check_moment.py", "moment-switch.csv"),
                ("check_grid.py", "upper-grid.csv"),
                ("check_switch.py", "high-switch.csv"),
                ("top_cut.py", "upper-tail.csv"),
                ("verify_bands.py", "bands.csv"),
            ]:
                run(script)
                compare(table)
            for check in ["verify_candidates.py", "verify_triple.py", "check_small.py"]:
                run(check)
    print("\nAll requested finite checks passed.")


if __name__ == "__main__":
    main()
