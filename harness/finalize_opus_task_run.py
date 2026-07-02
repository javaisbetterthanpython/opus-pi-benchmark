#!/usr/bin/env python3
"""Record wall-clock metrics after a Cursor Task subagent completes."""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from opus_bench_common import bench_models, run_dir, write_json


def main() -> int:
    p = argparse.ArgumentParser(description="Finalize Task subagent run metrics")
    p.add_argument("slug")
    p.add_argument("run_index", type=int)
    p.add_argument("--started", type=float, required=True, help="Unix timestamp")
    p.add_argument("--finished", type=float, default=None, help="Unix timestamp (default: now)")
    p.add_argument("--reply", default="", help="Agent final reply (<=10 words)")
    p.add_argument("--status", default="finished")
    p.add_argument("--batch-id", default=None)
    p.add_argument("--input-tokens", type=int, default=None)
    p.add_argument("--output-tokens", type=int, default=None)
    p.add_argument("--total-cost-usd", type=float, default=None)
    args = p.parse_args()

    display = next(m["display"] for m in bench_models() if m["slug"] == args.slug)
    agent_model = next(m["agent_model"] for m in bench_models() if m["slug"] == args.slug)
    finished = args.finished if args.finished is not None else time.time()
    rd = run_dir(args.slug, args.run_index)
    ws = rd / "workspace"

    metrics = {
        "slug": args.slug,
        "display": display,
        "agent_model": agent_model,
        "run_index": args.run_index,
        "run_id": f"{args.slug}-run{args.run_index:02d}",
        "batch_id": args.batch_id,
        "started_at": args.started,
        "finished_at": finished,
        "wall_clock_seconds": round(finished - args.started, 2),
        "status": args.status,
        "agent_reply": args.reply[:200],
        "workspace": str(ws.resolve()),
        "runner": "cursor_task_subagent",
    }
    if args.input_tokens is not None:
        metrics["input_tokens"] = args.input_tokens
    if args.output_tokens is not None:
        metrics["output_tokens"] = args.output_tokens
    if args.total_cost_usd is not None:
        metrics["total_cost_usd"] = args.total_cost_usd

    write_json(rd / "metrics.json", metrics)
    print(f"recorded {metrics['run_id']} {metrics['wall_clock_seconds']}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
