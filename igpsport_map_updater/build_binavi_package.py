#!/usr/bin/env python3
"""Generate a replacement main map for an extracted BiNavi package.

Usage:
    uv run python build_binavi_package.py tmp/test-binavi/IT00
    uv run python build_binavi_package.py tmp/test-binavi/IT00 --dry-run
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path

from .package_binavi import binavi_maps_dir, main_binavi_map


def run_command(command, dry_run=False):
    printable = " ".join(str(part) for part in command)
    print(f"> {printable}")
    if dry_run:
        return

    env = os.environ.copy()
    env["PYTHON"] = sys.executable
    subprocess.run(command, check=True, env=env)


def workflow_commands(args):
    maps_dir = binavi_maps_dir(args.base_dir)
    return [["bash", "run.sh", str(maps_dir), "--resume"]]


def main():
    parser = argparse.ArgumentParser(
        description="Generate a replacement main map for an extracted BiNavi package."
    )
    parser.add_argument(
        "base_dir",
        help="Official extracted BiNavi package folder containing Maps/ and Router/",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the map-generation command without running it",
    )
    args = parser.parse_args()
    args.base_dir = Path(args.base_dir)

    if not args.base_dir.is_dir():
        print(f"Error: base directory does not exist: {args.base_dir}", file=sys.stderr)
        sys.exit(1)

    try:
        main_map = main_binavi_map(args.base_dir)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    print("BiNavi map build")
    print(f"Base package: {args.base_dir}")
    print(f"Main map:     Maps/{main_map['filename']}")
    print("Preserved:    Router/ and non-standard Maps/*.map files")
    print("")

    for command in workflow_commands(args):
        run_command(command, args.dry_run)

    if args.dry_run:
        print("\nDry run complete. No maps were generated.")


if __name__ == "__main__":
    main()
