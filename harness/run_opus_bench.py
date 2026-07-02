#!/usr/bin/env python3
"""Run Opus 4.5–4.8 micro-benchmark via Cursor agent CLI (isolated workspaces)."""
from __future__ import annotations

import argparse
import csv
import json
import os
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import check_agent_auth, find_agent_bin, load_harness_env, merge_usage_into_metrics
from opus_bench_common import (
    BENCH_ROOT,
    RESULTS_DIR,
    ensure_run_layout,
    format_prompt,
    new_batch_id,
    plan_all_runs,
    run_dir,
    write_json,
)
from parse_stream_json import parse_jsonl

IDLE_TIMEOUT = int(os.environ.get("AGENT_IDLE_TIMEOUT_SECONDS", "900"))


def run_one(
    slug: str,
    display: str,
    agent_model: str,
    run_index: int,
    timeout: int,
    skip_agent: bool,
) -> dict:
    ws = ensure_run_layout(slug, run_index)
    rd = run_dir(slug, run_index)
    run_name = f"{slug}-run{run_index:02d}"
    prompt = format_prompt(ws)
    logs_dir = rd / "logs"
    jsonl_path = logs_dir / "agent.jsonl"

    started_at = time.time()
    metrics: dict = {
        "slug": slug,
        "display": display,
        "agent_model": agent_model,
        "run_index": run_index,
        "run_id": run_name,
        "batch_id": os.environ.get("OPUS_BENCH_BATCH_ID"),
        "started_at": started_at,
        "workspace": str(ws.resolve()),
        "status": "pending",
    }
    write_json(rd / "metrics.json", metrics)

    if skip_agent:
        metrics.update({
            "finished_at": time.time(),
            "wall_clock_seconds": 0,
            "status": "skipped",
        })
        write_json(rd / "metrics.json", metrics)
        return metrics

    agent_bin = find_agent_bin()
    cmd = [
        agent_bin,
        "--print",
        "--output-format", "stream-json",
        "--yolo",
        "--trust",
        "--model", agent_model,
        "--workspace", str(ws.resolve()),
    ]

    print(f"[opus_bench] {run_name} model={agent_model} workspace={ws}", flush=True)
    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        cwd=str(ws.resolve()),
        env=os.environ.copy(),
    )
    assert proc.stdin is not None
    proc.stdin.write(prompt)
    proc.stdin.close()

    with jsonl_path.open("w", encoding="utf-8") as log_f:
        deadline = time.time() + timeout
        last_activity = time.time()
        while True:
            if proc.poll() is not None:
                break
            if time.time() > deadline:
                proc.kill()
                metrics["status"] = "timeout"
                metrics["error"] = f"exceeded {timeout}s"
                break
            if time.time() - last_activity > IDLE_TIMEOUT:
                proc.kill()
                metrics["status"] = "idle_timeout"
                metrics["error"] = f"no log activity for {IDLE_TIMEOUT}s"
                break
            line = proc.stdout.readline() if proc.stdout else ""
            if line:
                log_f.write(line)
                log_f.flush()
                last_activity = time.time()
                try:
                    evt = json.loads(line)
                    if evt.get("type") == "result":
                        break
                except json.JSONDecodeError:
                    pass
            elif time.time() - last_activity > 60:
                idle = int(time.time() - last_activity)
                print(f"[opus_bench] {run_name}: running ({idle}s idle)", flush=True)

        if proc.stdout:
            for line in proc.stdout:
                log_f.write(line)

    proc.wait()
    stderr = proc.stderr.read() if proc.stderr else ""
    finished_at = time.time()

    if stderr and "authentication required" in stderr.lower():
        metrics["status"] = "auth_failed"
        metrics["error"] = stderr.strip().splitlines()[-1]

    parsed = parse_jsonl(jsonl_path, app_dir=ws)
    metrics.update({
        "finished_at": finished_at,
        "wall_clock_seconds": round(finished_at - started_at, 2),
        "agent_exit_code": proc.returncode,
        "agent_stderr_tail": stderr[-2000:] if stderr else "",
        **{k: v for k, v in parsed.items() if k != "result_text"},
    })
    if parsed.get("result_text"):
        metrics["agent_reply"] = str(parsed["result_text"]).strip()[:200]

    if metrics.get("status") == "auth_failed":
        pass
    elif metrics.get("status") in ("idle_timeout", "timeout"):
        pass
    elif proc.returncode != 0 and metrics.get("status") == "unknown":
        metrics["status"] = "agent_failed"

    write_json(rd / "metrics.json", merge_usage_into_metrics(metrics))
    return metrics


def preflight(skip_agent: bool) -> bool:
    if skip_agent:
        return True
    try:
        find_agent_bin()
    except RuntimeError as e:
        print(f"preflight failed: {e}", file=sys.stderr)
        return False
    ok, msg = check_agent_auth()
    if not ok:
        print(f"preflight failed: {msg}", file=sys.stderr)
        return False
    print(f"[opus_bench] auth: {msg}", flush=True)
    return True


def append_summary(rows: list[dict], batch_id: str) -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    path = RESULTS_DIR / f"runs_{batch_id}.csv"
    fields = [
        "batch_id", "run_id", "slug", "display", "agent_model", "run_index",
        "status", "wall_clock_seconds", "input_tokens", "output_tokens",
        "cache_read_input_tokens", "total_cost_usd", "agent_reply",
    ]
    write_header = not path.is_file()
    with path.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        if write_header:
            w.writeheader()
        for row in rows:
            w.writerow(row)


def main() -> int:
    load_harness_env()

    p = argparse.ArgumentParser(description="Opus pi micro-benchmark orchestrator")
    p.add_argument("--model", help="Run only this slug (e.g. opus-4.5)")
    p.add_argument("--run", type=int, help="Run only this run index (1-3)")
    p.add_argument("--skip-agent", action="store_true", help="Prepare workspaces only")
    p.add_argument("--timeout", type=int, default=int(os.environ.get("OPUS_BENCH_TIMEOUT", "1800")))
    p.add_argument("--batch-id", help="Batch identifier (default: new)")
    p.add_argument("--prepare-only", action="store_true", help="Create isolated workspaces, no agent")
    args = p.parse_args()

    batch_id = args.batch_id or new_batch_id()
    os.environ["OPUS_BENCH_BATCH_ID"] = batch_id
    BENCH_ROOT.mkdir(parents=True, exist_ok=True)

    if args.prepare_only:
        for spec in plan_all_runs():
            ensure_run_layout(spec["slug"], spec["run_index"])
        print(f"[opus_bench] prepared workspaces under {BENCH_ROOT}")
        print(f"[opus_bench] batch_id={batch_id}")
        return 0

    if not preflight(skip_agent=args.skip_agent or args.prepare_only):
        return 1

    specs = plan_all_runs()
    if args.model:
        specs = [s for s in specs if s["slug"] == args.model]
    if args.run:
        specs = [s for s in specs if s["run_index"] == args.run]
    if not specs:
        print("no runs matched filters", file=sys.stderr)
        return 2

    print(f"[opus_bench] batch={batch_id} runs={len(specs)}", flush=True)
    summary_rows: list[dict] = []

    for spec in specs:
        m = run_one(
            spec["slug"],
            spec["display"],
            spec["agent_model"],
            spec["run_index"],
            args.timeout,
            args.skip_agent,
        )
        from common import normalize_usage_fields
        norm = normalize_usage_fields(m)
        summary_rows.append({
            "batch_id": batch_id,
            "run_id": spec["run_id"],
            "slug": spec["slug"],
            "display": spec["display"],
            "agent_model": spec["agent_model"],
            "run_index": spec["run_index"],
            "status": m.get("status"),
            "wall_clock_seconds": m.get("wall_clock_seconds"),
            "input_tokens": norm.get("input_tokens"),
            "output_tokens": norm.get("output_tokens"),
            "cache_read_input_tokens": norm.get("cache_read_input_tokens"),
            "total_cost_usd": norm.get("total_cost_usd"),
            "agent_reply": m.get("agent_reply"),
        })
        if m.get("status") == "auth_failed":
            break

    append_summary(summary_rows, batch_id)
    write_json(RESULTS_DIR / f"batch_{batch_id}.json", {
        "batch_id": batch_id,
        "runs": summary_rows,
    })
    print(f"[opus_bench] wrote {RESULTS_DIR / f'runs_{batch_id}.csv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
