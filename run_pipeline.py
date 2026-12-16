"""Run the retail batch pipeline from the repository root."""
import argparse
import subprocess
import sys
from pathlib import Path

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-load", action="store_true", help="Stop after local Parquet output")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    steps = ["extract", "validate", "transform"]
    if not args.skip_load:
        steps.append("load")
    for step in steps:
        subprocess.run([sys.executable, str(root / "src" / f"{step}.py")], cwd=root, check=True)

if __name__ == "__main__":
    main()
