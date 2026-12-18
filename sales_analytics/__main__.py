"""Command line interface: ``python -m sales_analytics``."""

from __future__ import annotations

import argparse
import logging
import sys

from . import PROJECT_ROOT
from .pipeline import run_pipeline


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the sales analytics pipeline.")
    parser.add_argument("--data", default=PROJECT_ROOT / "data" / "superstore.csv", help="Input CSV file")
    parser.add_argument("--output", default=PROJECT_ROOT / "outputs", help="Output directory")
    parser.add_argument("-q", "--quiet", action="store_true", help="Only print errors")
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.WARNING if args.quiet else logging.INFO, format="%(levelname)s  %(message)s")
    try:
        result = run_pipeline(args.data, args.output)
    except (FileNotFoundError, ValueError) as exc:
        logging.error("%s", exc)
        return 1

    if not args.quiet:
        print("\nKey insights:")
        for line in result.insights:
            print(f"  • {line}")
        print(f"\nReport: {result.report}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
