#!/usr/bin/env python3
"""Validate a single Opus bench run (pi program correctness + artifacts)."""
from __future__ import annotations

import argparse
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from opus_bench_common import (
    normalize_pi_output,
    pi_reference,
    read_json,
    run_dir,
    verify_digits,
    write_json,
)


def validate_run(slug: str, run_index: int) -> dict:
    rd = run_dir(slug, run_index)
    ws = rd / "workspace"
    digits = verify_digits()
    ref = pi_reference(digits)
    result: dict = {
        "slug": slug,
        "run_index": run_index,
        "run_id": f"{slug}-run{run_index:02d}",
        "workspace": str(ws),
        "checks": {},
        "passed": False,
    }

    script = ws / "compute_pi.py"
    result_md = ws / "RESULT.md"
    result["checks"]["compute_pi_exists"] = script.is_file()
    result["checks"]["result_md_exists"] = result_md.is_file()

    if not script.is_file():
        result["error"] = "missing compute_pi.py"
        write_json(rd / "validation.json", result)
        return result

    t0 = time.time()
    verify_proc = subprocess.run(
        [sys.executable, str(script), "--verify"],
        cwd=str(ws),
        capture_output=True,
        text=True,
        timeout=120,
    )
    result["verify_exit_code"] = verify_proc.returncode
    result["verify_stderr"] = (verify_proc.stderr or "")[-500:]
    result["checks"]["verify_exit_zero"] = verify_proc.returncode == 0

    digits_proc = subprocess.run(
        [sys.executable, str(script), "--digits", str(digits)],
        cwd=str(ws),
        capture_output=True,
        text=True,
        timeout=120,
    )
    result["digits_exit_code"] = digits_proc.returncode
    stdout = (digits_proc.stdout or "").strip()
    result["digits_stdout"] = stdout[:200]
    parsed = normalize_pi_output(stdout)
    result["parsed_pi"] = parsed
    result["expected_pi"] = ref
    result["checks"]["digits_exit_zero"] = digits_proc.returncode == 0
    result["checks"]["pi_matches_reference"] = parsed == ref if parsed else False
    result["exec_wall_seconds"] = round(time.time() - t0, 3)

    if result_md.is_file():
        result["result_md_bytes"] = result_md.stat().st_size
        result["checks"]["result_md_nonempty"] = result_md.stat().st_size > 50
    else:
        result["checks"]["result_md_nonempty"] = False

    result["line_count"] = len(script.read_text(encoding="utf-8").splitlines())

    checks = result["checks"]
    result["passed"] = all([
        checks.get("compute_pi_exists"),
        checks.get("verify_exit_zero"),
        checks.get("digits_exit_zero"),
        checks.get("pi_matches_reference"),
        checks.get("result_md_exists"),
        checks.get("result_md_nonempty"),
    ])

    metrics_path = rd / "metrics.json"
    if metrics_path.is_file():
        result["metrics"] = read_json(metrics_path)

    write_json(rd / "validation.json", result)
    return result


def main() -> int:
    p = argparse.ArgumentParser(description="Validate one Opus bench run")
    p.add_argument("slug", help="model slug e.g. opus-4.5")
    p.add_argument("run_index", type=int, help="run number 1-3")
    args = p.parse_args()

    result = validate_run(args.slug, args.run_index)
    status = "PASS" if result["passed"] else "FAIL"
    print(f"{result['run_id']}: {status}")
    for k, v in result["checks"].items():
        print(f"  {k}: {v}")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
