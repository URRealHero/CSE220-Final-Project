#!/usr/bin/env python3
"""Run Golden Cove with the HYBRID (or baseline) prefetcher on a memtrace SimPoint."""

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", type=Path, required=True, help="Path to memtrace (.zip)")
    parser.add_argument("--output", type=Path, required=True, help="Output directory")
    parser.add_argument("--config", choices=("hybrid", "baseline"), default="hybrid")
    parser.add_argument("--binary", type=Path, default=ROOT / "src/build/opt/scarab")
    parser.add_argument("--inst-limit", type=int, default=60_000_000)
    parser.add_argument("--warmup", type=int, default=50_000_000)
    args = parser.parse_args()

    trace = args.trace.expanduser().resolve()
    binary = args.binary.expanduser().resolve()
    output = args.output.expanduser().resolve()

    if not binary.is_file():
        sys.exit(f"Binary not found: {binary}\nBuild first with: ./project/build.sh")

    cmd = [
        str(binary),
        "--frontend", "memtrace",
        "--cbp_trace_r0", str(trace),
        "--inst_limit", str(args.inst_limit),
        "--full_warmup", str(args.warmup),
        "--warmup", "0",
        "--use_fetched_count", "1",
    ]
    if args.config == "hybrid":
        overrides = json.loads((ROOT / "project/hybrid.json").read_text())
        for key, val in overrides.items():
            cmd.extend([f"--{key}", str(val)])

    output.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / "src/PARAMS.golden_cove", output / "PARAMS.in")

    return subprocess.run(cmd, cwd=output).returncode


if __name__ == "__main__":
    sys.exit(main())
