#!/usr/bin/env python
from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.validate_phase11_evidence import validate_record  # noqa: E402


def _split_csv(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


def build_record(args: argparse.Namespace) -> dict:
    record_id = args.record_id or f"drill-{date.today().strftime('%Y%m%d')}-{args.environment}-001"
    return {
        "record_id": record_id,
        "environment": args.environment,
        "drill_date": args.drill_date or date.today().isoformat(),
        "executed_by": args.executed_by,
        "owner_role": args.owner_role,
        "drill_type": args.drill_type,
        "scenario": args.scenario,
        "commands_executed": _split_csv(args.commands_executed),
        "observations": {
            "vector_status_observed": args.vector_status_observed,
            "rerank_status_observed": args.rerank_status_observed,
            "state_integrity_ok": args.state_integrity_ok,
            "eval_completed": args.eval_completed,
            "notes": args.observation_notes,
        },
        "slo_observations": {
            "turn_error_rate": args.turn_error_rate,
            "p95_latency_ms": args.p95_latency_ms,
            "notes": args.slo_notes,
        },
        "release_gate_result": {
            "can_release": args.can_release,
            "reason": args.release_reason,
        },
        "rollback_check": {
            "rollback_triggered": args.rollback_triggered,
            "rollback_duration_minutes": args.rollback_duration_minutes,
            "rollback_notes": args.rollback_notes,
        },
        "passed_minimum_bar": args.passed_minimum_bar,
        "followup_actions": _split_csv(args.followup_actions),
        "evidence_links": _split_csv(args.evidence_links),
        "approvals": {
            "runtime_owner": args.runtime_owner,
            "governance_owner": args.governance_owner,
            "quality_owner": args.quality_owner,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate validated staging/prod Phase 11 evidence record.")
    parser.add_argument("--environment", required=True, choices=["staging", "prod"])
    parser.add_argument("--output", required=True)
    parser.add_argument("--record-id", default=None)
    parser.add_argument("--drill-date", default=None)
    parser.add_argument("--executed-by", required=True)
    parser.add_argument("--owner-role", default="Oncall/infra owner")
    parser.add_argument("--drill-type", required=True, choices=["provider_failure", "rollback", "release_gate"])
    parser.add_argument("--scenario", required=True)
    parser.add_argument("--commands-executed", required=True, help="Comma-separated commands")
    parser.add_argument("--vector-status-observed", required=True)
    parser.add_argument("--rerank-status-observed", required=True)
    parser.add_argument("--state-integrity-ok", action="store_true")
    parser.add_argument("--eval-completed", action="store_true")
    parser.add_argument("--observation-notes", default="")
    parser.add_argument("--turn-error-rate", type=float, required=True)
    parser.add_argument("--p95-latency-ms", type=float, required=True)
    parser.add_argument("--slo-notes", default="")
    parser.add_argument("--can-release", action="store_true")
    parser.add_argument("--release-reason", required=True)
    parser.add_argument("--rollback-triggered", action="store_true")
    parser.add_argument("--rollback-duration-minutes", type=float, default=0.0)
    parser.add_argument("--rollback-notes", default="")
    parser.add_argument("--passed-minimum-bar", action="store_true")
    parser.add_argument("--followup-actions", default="")
    parser.add_argument("--evidence-links", required=True, help="Comma-separated evidence links (dashboard/log/runbook refs)")
    parser.add_argument("--runtime-owner", required=True)
    parser.add_argument("--governance-owner", required=True)
    parser.add_argument("--quality-owner", required=True)
    args = parser.parse_args()

    record = build_record(args)
    validate_record(record)

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "output": str(output), "environment": args.environment}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
