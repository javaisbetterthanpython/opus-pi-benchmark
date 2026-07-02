#!/usr/bin/env python3
"""Validate all Opus bench runs and produce comparison report."""
from __future__ import annotations

import argparse
import csv
import statistics
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from opus_bench_common import BENCH_ROOT, RESULTS_DIR, plan_all_runs, read_json, write_json
from validate_opus_bench import validate_run


def collect_metrics() -> list[dict]:
    rows: list[dict] = []
    for spec in plan_all_runs():
        rd = BENCH_ROOT / spec["run_id"]
        met_path = rd / "metrics.json"
        val_path = rd / "validation.json"
        row = {
            "run_id": spec["run_id"],
            "slug": spec["slug"],
            "display": spec["display"],
            "agent_model": spec["agent_model"],
            "run_index": spec["run_index"],
        }
        if met_path.is_file():
            m = read_json(met_path)
            row.update({
                "status": m.get("status"),
                "wall_clock_seconds": m.get("wall_clock_seconds"),
                "input_tokens": m.get("input_tokens"),
                "output_tokens": m.get("output_tokens"),
                "cache_read_input_tokens": m.get("cache_read_input_tokens"),
                "total_cost_usd": m.get("total_cost_usd"),
                "agent_reply": m.get("agent_reply"),
                "batch_id": m.get("batch_id"),
            })
        if val_path.is_file():
            v = read_json(val_path)
            row["validation_passed"] = v.get("passed")
            row["line_count"] = v.get("line_count")
            row["exec_wall_seconds"] = v.get("exec_wall_seconds")
        rows.append(row)
    return rows


def aggregate_by_model(rows: list[dict]) -> list[dict]:
    groups: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        groups[r["slug"]].append(r)

    out: list[dict] = []
    for slug, items in sorted(groups.items()):
        display = items[0]["display"]
        times = [x["wall_clock_seconds"] for x in items if x.get("wall_clock_seconds") is not None]
        costs = [x["total_cost_usd"] for x in items if x.get("total_cost_usd") is not None]
        in_tok = [x["input_tokens"] for x in items if x.get("input_tokens") is not None]
        out_tok = [x["output_tokens"] for x in items if x.get("output_tokens") is not None]
        passed = sum(1 for x in items if x.get("validation_passed"))

        out.append({
            "slug": slug,
            "display": display,
            "runs": len(items),
            "validation_passed": passed,
            "avg_wall_seconds": round(statistics.mean(times), 2) if times else None,
            "total_wall_seconds": round(sum(times), 2) if times else None,
            "avg_cost_usd": round(statistics.mean(costs), 6) if costs else None,
            "total_cost_usd": round(sum(costs), 6) if costs else None,
            "avg_input_tokens": round(statistics.mean(in_tok)) if in_tok else None,
            "avg_output_tokens": round(statistics.mean(out_tok)) if out_tok else None,
        })
    return out


def write_markdown(rows: list[dict], agg: list[dict], path: Path) -> None:
    lines = [
        "# Opus 4.5–4.8 Pi Benchmark",
        "",
        "## Per-run",
        "",
        "| Run | Model | Time (s) | Cost ($) | In tok | Out tok | Valid | Lines |",
        "|-----|-------|----------|----------|--------|---------|-------|-------|",
    ]
    for r in rows:
        lines.append(
            f"| {r['run_id']} | {r['display']} | "
            f"{r.get('wall_clock_seconds', '—')} | "
            f"{r.get('total_cost_usd', '—')} | "
            f"{r.get('input_tokens', '—')} | "
            f"{r.get('output_tokens', '—')} | "
            f"{'✓' if r.get('validation_passed') else '✗'} | "
            f"{r.get('line_count', '—')} |"
        )
    lines.extend([
        "",
        "## Per-model averages",
        "",
        "| Model | Runs | Pass | Avg time (s) | Total time (s) | Avg cost ($) | Total cost ($) | Avg in | Avg out |",
        "|-------|------|------|--------------|----------------|--------------|----------------|--------|---------|",
    ])
    for a in agg:
        lines.append(
            f"| {a['display']} | {a['runs']} | {a['validation_passed']}/{a['runs']} | "
            f"{a.get('avg_wall_seconds', '—')} | {a.get('total_wall_seconds', '—')} | "
            f"{a.get('avg_cost_usd', '—')} | {a.get('total_cost_usd', '—')} | "
            f"{a.get('avg_input_tokens', '—')} | {a.get('avg_output_tokens', '—')} |"
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    p = argparse.ArgumentParser(description="Aggregate Opus bench results")
    p.add_argument("--validate", action="store_true", help="Run validation first")
    p.add_argument("--batch-id", help="Filter to batch_id in metrics")
    args = p.parse_args()

    if args.validate:
        for spec in plan_all_runs():
            validate_run(spec["slug"], spec["run_index"])

    rows = collect_metrics()
    if args.batch_id:
        rows = [r for r in rows if r.get("batch_id") == args.batch_id]

    agg = aggregate_by_model(rows)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    csv_path = RESULTS_DIR / "comparison.csv"
    if rows:
        fields = list(rows[0].keys())
        with csv_path.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)

    md_path = RESULTS_DIR / "comparison.md"
    write_markdown(rows, agg, md_path)
    write_json(RESULTS_DIR / "comparison.json", {"runs": rows, "by_model": agg})

    print(f"Wrote {csv_path}, {md_path}")
    for a in agg:
        print(
            f"{a['display']}: pass {a['validation_passed']}/{a['runs']}, "
            f"avg {a.get('avg_wall_seconds')}s, avg ${a.get('avg_cost_usd')}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
