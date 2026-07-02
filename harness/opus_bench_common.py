"""Shared utilities for Opus micro-benchmark."""
from __future__ import annotations

import json
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = REPO_ROOT / "config" / "opus_bench.yaml"
PROMPT_PATH = REPO_ROOT / "prompts" / "OPUS_BENCH_TASK.md"
BENCH_ROOT = REPO_ROOT / "runs" / "opus-bench"
RESULTS_DIR = REPO_ROOT / "results" / "opus-bench"

# First 100 decimal digits of π (after "3.") for validation
PI_DECIMALS_100 = (
    "1415926535897932384626433832795028841971693993751058209749445923078164"
    "062862089986280348253421170679"
)


def load_bench_config() -> dict[str, Any]:
    with CONFIG_PATH.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def bench_models() -> list[dict[str, Any]]:
    return list(load_bench_config()["models"])


def runs_per_model() -> int:
    return int(load_bench_config().get("runs_per_model", 3))


def verify_digits() -> int:
    return int(load_bench_config().get("verify_digits", 50))


def run_id(slug: str, run_index: int) -> str:
    return f"{slug}-run{run_index:02d}"


def run_dir(slug: str, run_index: int) -> Path:
    return BENCH_ROOT / run_id(slug, run_index)


def workspace_dir(slug: str, run_index: int) -> Path:
    return run_dir(slug, run_index) / "workspace"


def format_prompt(workspace: Path) -> str:
    template = PROMPT_PATH.read_text(encoding="utf-8")
    return template.replace("{{WORKSPACE}}", str(workspace.resolve()))


def ensure_run_layout(slug: str, run_index: int) -> Path:
    ws = workspace_dir(slug, run_index)
    rd = run_dir(slug, run_index)
    ws.mkdir(parents=True, exist_ok=True)
    (rd / "logs").mkdir(parents=True, exist_ok=True)
    # Reinforce isolation for Cursor agents reading workspace rules
    rules = ws / ".cursor" / "rules"
    rules.mkdir(parents=True, exist_ok=True)
    (rules / "isolation.mdc").write_text(
        "---\n"
        "description: Workspace isolation\n"
        "alwaysApply: true\n"
        "---\n\n"
        f"You MUST only read and write under `{ws.resolve()}`. "
        "Never access parent directories or sibling folders.\n",
        encoding="utf-8",
    )
    return ws


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def pi_reference(digits: int) -> str:
    """Return '3.<digits decimal places>' string."""
    if digits > len(PI_DECIMALS_100):
        raise ValueError(f"reference only has {len(PI_DECIMALS_100)} digits")
    return "3." + PI_DECIMALS_100[:digits]


def normalize_pi_output(text: str) -> str | None:
    """Extract 3.<digits> from program stdout."""
    for line in text.splitlines():
        line = line.strip()
        m = re.match(r"^3\.(\d+)$", line)
        if m:
            return line
    # fallback: longest decimal run
    m = re.search(r"3\.(\d{10,})", text)
    if m:
        return m.group(0)
    return None


def plan_all_runs() -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for m in bench_models():
        slug = m["slug"]
        for i in range(1, runs_per_model() + 1):
            out.append({
                "slug": slug,
                "display": m["display"],
                "agent_model": m["agent_model"],
                "run_index": i,
                "run_id": run_id(slug, i),
            })
    return out


def session_stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def new_batch_id() -> str:
    return f"batch-{session_stamp()}-{uuid.uuid4().hex[:8]}"
