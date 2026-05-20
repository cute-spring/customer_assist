#!/usr/bin/env python
from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path
import sys
from typing import Any


REQUIRED_TOP_LEVEL = [
    "record_id",
    "environment",
    "drill_date",
    "executed_by",
    "owner_role",
    "drill_type",
    "scenario",
    "commands_executed",
    "observations",
    "slo_observations",
    "release_gate_result",
    "rollback_check",
    "passed_minimum_bar",
    "followup_actions",
    "evidence_links",
    "approvals",
]


def _assert(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def validate_record(payload: dict) -> None:
    for key in REQUIRED_TOP_LEVEL:
        _assert(key in payload, f"missing required field: {key}")

    environment = payload["environment"]
    _assert(environment in {"local-dev", "staging", "prod"}, "invalid environment")
    _assert(isinstance(payload["commands_executed"], list) and payload["commands_executed"], "commands_executed must be non-empty list")
    _assert(isinstance(payload["followup_actions"], list), "followup_actions must be a list")
    _assert(isinstance(payload["evidence_links"], list), "evidence_links must be a list")
    _assert(isinstance(payload["passed_minimum_bar"], bool), "passed_minimum_bar must be bool")

    # Validate ISO date format
    try:
        date.fromisoformat(str(payload["drill_date"]))
    except ValueError as exc:
        raise ValueError("drill_date must be YYYY-MM-DD") from exc

    observations = payload["observations"]
    _assert(isinstance(observations, dict), "observations must be object")
    _assert("state_integrity_ok" in observations and isinstance(observations["state_integrity_ok"], bool), "observations.state_integrity_ok must be bool")
    _assert("eval_completed" in observations and isinstance(observations["eval_completed"], bool), "observations.eval_completed must be bool")

    slo = payload["slo_observations"]
    _assert(isinstance(slo, dict), "slo_observations must be object")
    _assert("turn_error_rate" in slo, "slo_observations.turn_error_rate missing")
    _assert("p95_latency_ms" in slo, "slo_observations.p95_latency_ms missing")

    gate = payload["release_gate_result"]
    _assert(isinstance(gate, dict), "release_gate_result must be object")
    _assert("can_release" in gate and isinstance(gate["can_release"], bool), "release_gate_result.can_release must be bool")

    rollback = payload["rollback_check"]
    _assert(isinstance(rollback, dict), "rollback_check must be object")
    _assert("rollback_triggered" in rollback and isinstance(rollback["rollback_triggered"], bool), "rollback_check.rollback_triggered must be bool")
    _assert("rollback_duration_minutes" in rollback, "rollback_check.rollback_duration_minutes missing")

    approvals = payload["approvals"]
    _assert(isinstance(approvals, dict), "approvals must be object")
    for role in ("runtime_owner", "governance_owner", "quality_owner"):
        _assert(role in approvals, f"approvals.{role} missing")

    # Stricter requirements for non-local records.
    if environment in {"staging", "prod"}:
        _assert(payload["executed_by"] not in {"TBD", "TBD (name)", ""}, "executed_by must be a real owner in staging/prod")
        for role in ("runtime_owner", "governance_owner", "quality_owner"):
            value = str(approvals.get(role, "")).strip()
            _assert(value and value != "TBD", f"approvals.{role} must be a real owner in staging/prod")

        _assert(payload["drill_type"] in {"provider_failure", "rollback", "release_gate"}, "invalid drill_type for staging/prod")
        _assert(isinstance(slo.get("turn_error_rate"), (int, float)), "slo_observations.turn_error_rate must be numeric")
        _assert(isinstance(slo.get("p95_latency_ms"), (int, float)), "slo_observations.p95_latency_ms must be numeric")
        _assert(len(payload["evidence_links"]) >= 1, "staging/prod records require at least one evidence link")
        for link in payload["evidence_links"]:
            _assert(isinstance(link, str) and link.strip(), "evidence_links items must be non-empty strings")


def validate_evidence_dir(evidence_dir: Path) -> dict[str, Any]:
    files = sorted(path for path in evidence_dir.glob("*.json") if not path.name.endswith("_template.json"))
    results: list[dict[str, Any]] = []
    ok = True
    for path in files:
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
            validate_record(payload)
            results.append({"file": str(path), "ok": True})
        except Exception as exc:  # noqa: BLE001
            ok = False
            results.append({"file": str(path), "ok": False, "error": str(exc)})

    return {
        "ok": ok,
        "total_records": len(files),
        "results": results,
    }


def build_markdown_report(report: dict[str, Any], evidence_dir: Path) -> str:
    lines = [
        "# Phase 11 Evidence Validation Report",
        "",
        f"- Evidence directory: `{evidence_dir}`",
        f"- Overall status: `{'pass' if report['ok'] else 'fail'}`",
        f"- Total records: `{report['total_records']}`",
        "",
        "## Record Results",
        "",
    ]
    if not report["results"]:
        lines.append("- No evidence records found.")
    else:
        for item in report["results"]:
            if item["ok"]:
                lines.append(f"- PASS `{item['file']}`")
            else:
                lines.append(f"- FAIL `{item['file']}`: {item['error']}")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Phase 11 production drill evidence record.")
    parser.add_argument("record_path", nargs="?", help="Path to JSON evidence record.")
    parser.add_argument("--evidence-dir", default=None, help="Validate all JSON evidence records in a directory.")
    parser.add_argument("--report-out", default=None, help="Optional markdown report output path.")
    args = parser.parse_args()

    if args.evidence_dir:
        evidence_dir = Path(args.evidence_dir)
        report = validate_evidence_dir(evidence_dir)
        if args.report_out:
            report_path = Path(args.report_out)
            report_path.parent.mkdir(parents=True, exist_ok=True)
            report_path.write_text(build_markdown_report(report, evidence_dir), encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False))
        return 0 if report["ok"] else 1

    if not args.record_path:
        raise SystemExit("record_path is required when --evidence-dir is not used")

    payload = json.loads(Path(args.record_path).read_text(encoding="utf-8"))
    validate_record(payload)
    result = {"ok": True, "record_path": args.record_path}
    if args.report_out:
        report_path = Path(args.report_out)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(
            "# Phase 11 Evidence Validation Report\n\n- Overall status: `pass`\n"
            f"- Record: `{args.record_path}`\n",
            encoding="utf-8",
        )
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
