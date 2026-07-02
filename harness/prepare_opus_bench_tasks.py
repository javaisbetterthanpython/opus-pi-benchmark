#!/usr/bin/env python3
"""Print Task subagent launch specs for Opus bench (Cursor IDE)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from opus_bench_common import ensure_run_layout, format_prompt, new_batch_id, plan_all_runs, run_dir, write_json


def main() -> int:
    batch_id = new_batch_id()
    specs = []
    for spec in plan_all_runs():
        ws = ensure_run_layout(spec["slug"], spec["run_index"])
        rd = run_dir(spec["slug"], spec["run_index"])
        prompt = format_prompt(ws)
        specs.append({
            "batch_id": batch_id,
            "run_id": spec["run_id"],
            "slug": spec["slug"],
            "display": spec["display"],
            "model": spec["agent_model"],
            "run_index": spec["run_index"],
            "workspace": str(ws.resolve()),
            "metrics_path": str((rd / "metrics.json").resolve()),
            "description": f"Pi task {spec['run_id']}",
            "prompt": prompt,
            "reply_rule": "Reply with 10 words or fewer when done.",
        })

    out_dir = Path(__file__).resolve().parents[1] / "results" / "opus-bench"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"task_specs_{batch_id}.json"
    write_json(out_path, {"batch_id": batch_id, "specs": specs})
    print(f"batch_id={batch_id}")
    print(f"specs={out_path}")
    print(f"count={len(specs)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
