#!/usr/bin/env python3
"""Map subagent agent IDs to bench runs for metrics finalization."""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from finalize_opus_task_run import main as finalize_main  # noqa: F401
from opus_bench_common import read_json, write_json

MANIFEST = Path(__file__).resolve().parents[1] / "results" / "opus-bench" / "launch_manifest.json"


def register_agent(run_id: str, agent_id: str) -> None:
    data = read_json(MANIFEST) if MANIFEST.is_file() else {"runs": {}}
    data.setdefault("runs", {}).setdefault(run_id, {})["agent_id"] = agent_id
    write_json(MANIFEST, data)


def finalize_from_manifest(run_id: str, reply: str = "", finished: float | None = None) -> None:
    data = read_json(MANIFEST)
    run = data["runs"][run_id]
    started = run["started_at"]
    finished_at = finished or time.time()
    slug = run["slug"]
    run_index = run["run_index"]
    batch_id = data.get("batch_id")
    import subprocess
    cmd = [
        sys.executable,
        str(Path(__file__).resolve().parent / "finalize_opus_task_run.py"),
        slug,
        str(run_index),
        "--started", str(started),
        "--finished", str(finished_at),
        "--reply", reply,
        "--batch-id", batch_id or "",
    ]
    subprocess.run(cmd, check=False)


def main() -> int:
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    reg = sub.add_parser("register")
    reg.add_argument("run_id")
    reg.add_argument("agent_id")
    fin = sub.add_parser("finalize")
    fin.add_argument("run_id")
    fin.add_argument("--reply", default="")
    args = p.parse_args()
    if args.cmd == "register":
        register_agent(args.run_id, args.agent_id)
        print(f"registered {args.run_id} -> {args.agent_id}")
    else:
        finalize_from_manifest(args.run_id, reply=args.reply)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
