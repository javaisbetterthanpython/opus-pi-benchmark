#!/usr/bin/env python3
"""Finalize all Task subagent runs and produce comparison report."""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from aggregate_opus_bench import collect_metrics, aggregate_by_model, write_markdown
from opus_bench_common import BENCH_ROOT, RESULTS_DIR, read_json, write_json
from opus_bench_manifest import MANIFEST, finalize_from_manifest
from validate_opus_bench import validate_run


def main() -> int:
    p = argparse.ArgumentParser(description="Finalize Task subagent batch and report")
    p.add_argument("--batch-id", default=None)
    args = p.parse_args()

    if not MANIFEST.is_file():
        print("missing launch_manifest.json — run prepare first", file=sys.stderr)
        return 1

    data = read_json(MANIFEST)
    batch_id = args.batch_id or data.get("batch_id")
    finished = time.time()

    for run_id, run in data.get("runs", {}).items():
        ws = BENCH_ROOT / run_id / "workspace" / "compute_pi.py"
        met = BENCH_ROOT / run_id / "metrics.json"
        if ws.is_file() and not met.is_file():
            finalize_from_manifest(run_id, reply="auto-finalized", finished=finished)

    for run_id, run in data.get("runs", {}).items():
        if args.batch_id and data.get("batch_id") != args.batch_id:
            break
        validate_run(run["slug"], run["run_index"])

    rows = collect_metrics()
    if batch_id:
        rows = [r for r in rows if r.get("batch_id") == batch_id]
    agg = aggregate_by_model(rows)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    write_json(RESULTS_DIR / "comparison.json", {"batch_id": batch_id, "runs": rows, "by_model": agg})
    write_markdown(rows, agg, RESULTS_DIR / "comparison.md")

    print(f"batch={batch_id} runs={len(rows)}")
    for a in agg:
        print(
            f"  {a['display']}: pass {a['validation_passed']}/{a['runs']}, "
            f"avg {a.get('avg_wall_seconds')}s, total ${a.get('total_cost_usd')}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
