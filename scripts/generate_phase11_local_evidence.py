#!/usr/bin/env python
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.run_eval import run_eval  # noqa: E402


def _run_command(command: list[str], env: dict[str, str]) -> tuple[bool, str]:
    result = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True)
    ok = result.returncode == 0
    out = (result.stdout or "") + (result.stderr or "")
    return ok, out.strip()


def build_local_record(executed_by: str) -> dict:
    env = os.environ.copy()
    env["EMBEDDING_MODE"] = "fallback"
    env["EMBEDDING_PROVIDER"] = "fallback"
    env["RERANKING_MODE"] = "fallback"
    env["RERANKER_PROVIDER"] = "fallback"
    env["OPENROUTER_API_KEY"] = ""
    env["OPENAI_API_KEY"] = ""

    arch_ok, arch_output = _run_command(
        [sys.executable, "-m", "pytest", "-q", "tests/test_architecture_boundaries.py"],
        env,
    )

    eval_result = run_eval(ROOT / "examples" / "eval_cases.json")
    eval_completed = isinstance(eval_result, dict) and "top1_accuracy" in eval_result
    can_release = arch_ok and eval_completed

    return {
        "record_id": f"drill-{date.today().strftime('%Y%m%d')}-local-001",
        "environment": "local-dev",
        "drill_date": date.today().isoformat(),
        "executed_by": executed_by,
        "owner_role": "Runtime engineer",
        "drill_type": "provider_failure",
        "scenario": "Run fallback-only validation path in local-dev",
        "commands_executed": [
            "pytest -q tests/test_architecture_boundaries.py",
            "python scripts/run_eval.py --cases examples/eval_cases.json",
        ],
        "observations": {
            "vector_status_observed": "local_eval_generated",
            "rerank_status_observed": "local_eval_generated",
            "state_integrity_ok": arch_ok,
            "eval_completed": eval_completed,
            "notes": arch_output[:500],
        },
        "slo_observations": {
            "turn_error_rate": 0.0 if can_release else 1.0,
            "p95_latency_ms": 0,
            "notes": "Local evidence only; replace with staging/prod telemetry.",
        },
        "release_gate_result": {
            "can_release": can_release,
            "reason": "Local architecture guard and eval completed.",
        },
        "rollback_check": {
            "rollback_triggered": False,
            "rollback_duration_minutes": 0,
            "rollback_notes": "No rollback in local evidence generation run.",
        },
        "passed_minimum_bar": can_release,
        "followup_actions": [
            "Run the same drill in staging/prod and replace local metrics with real telemetry.",
            "Attach dashboard/log links to production drill record.",
        ],
        "evidence_links": [f"local://{ROOT / 'examples' / 'eval_cases.json'}"],
        "approvals": {
            "runtime_owner": executed_by,
            "governance_owner": "TBD",
            "quality_owner": "TBD",
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Phase 11 local drill evidence record.")
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Optional output directory. Writes phase11_local_drill_record.json in this directory.",
    )
    parser.add_argument(
        "--output",
        default=str(ROOT / "docs" / "operations" / "evidence" / "phase11_local_drill_record.json"),
        help="Path to output evidence JSON.",
    )
    parser.add_argument(
        "--executed-by",
        default="local-dev-operator",
        help="Name/identifier of executor.",
    )
    args = parser.parse_args()

    record = build_local_record(args.executed_by)
    if args.output_dir:
        output = Path(args.output_dir) / "phase11_local_drill_record.json"
    else:
        output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "output": str(output)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
