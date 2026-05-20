#!/usr/bin/env python
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.validate_phase11_evidence import validate_record  # noqa: E402

READINESS_ORDER = {
    "not-ready": 0,
    "local-ready": 1,
    "production-ready": 2,
}


def _collect_records(evidence_dir: Path) -> list[dict]:
    records: list[dict] = []
    for path in sorted(evidence_dir.glob("*.json")):
        if path.name.endswith("_template.json"):
            continue
        payload = json.loads(path.read_text(encoding="utf-8"))
        records.append({"path": str(path), "payload": payload})
    return records


def evaluate_readiness(evidence_dir: Path) -> dict:
    records = _collect_records(evidence_dir)
    validated: list[dict] = []
    failures: list[dict] = []
    counts = {"local-dev": 0, "staging": 0, "prod": 0}

    for item in records:
        path = item["path"]
        payload = item["payload"]
        try:
            validate_record(payload)
            env = payload.get("environment")
            if env in counts:
                counts[env] += 1
            validated.append({"path": path, "environment": env})
        except Exception as exc:  # noqa: BLE001
            failures.append({"path": path, "error": str(exc)})

    if failures:
        readiness = "not-ready"
        reason = "one or more evidence records failed validation"
    elif counts["local-dev"] < 1:
        readiness = "not-ready"
        reason = "missing local-dev validated evidence"
    elif counts["staging"] >= 1 and counts["prod"] >= 1:
        readiness = "production-ready"
        reason = "validated local-dev, staging, and prod evidence are present"
    else:
        readiness = "local-ready"
        reason = "local-dev evidence exists, but staging/prod evidence is incomplete"

    return {
        "ok": not failures,
        "readiness_level": readiness,
        "reason": reason,
        "counts": counts,
        "total_records": len(records),
        "validated_records": validated,
        "failed_records": failures,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate Phase 11 readiness from evidence records.")
    parser.add_argument(
        "--evidence-dir",
        default=None,
        help="Evidence directory containing JSON records.",
    )
    parser.add_argument(
        "--dir",
        default=str(ROOT / "docs" / "operations" / "evidence"),
        help="Evidence directory containing JSON records.",
    )
    parser.add_argument(
        "--target-level",
        default="local-ready",
        choices=["local-ready", "production-ready"],
        help="Minimum readiness level required for success exit code.",
    )
    parser.add_argument(
        "--report-out",
        default=None,
        help="Optional markdown report output path.",
    )
    args = parser.parse_args()

    evidence_dir = Path(args.evidence_dir) if args.evidence_dir else Path(args.dir)
    report = evaluate_readiness(evidence_dir)
    report["target_level"] = args.target_level
    report["meets_target"] = READINESS_ORDER[report["readiness_level"]] >= READINESS_ORDER[args.target_level]

    if args.report_out:
        report_path = Path(args.report_out)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        lines = [
            "# Phase 11 Readiness Report",
            "",
            f"- Evidence directory: `{evidence_dir}`",
            f"- Target level: `{args.target_level}`",
            f"- Current readiness: `{report['readiness_level']}`",
            f"- Meets target: `{'yes' if report['meets_target'] else 'no'}`",
            f"- Reason: {report['reason']}",
            "",
            "## Environment Counts",
            "",
            f"- local-dev: `{report['counts']['local-dev']}`",
            f"- staging: `{report['counts']['staging']}`",
            f"- prod: `{report['counts']['prod']}`",
            "",
        ]
        report_path.write_text("\n".join(lines), encoding="utf-8")

    print(json.dumps(report, ensure_ascii=False))
    return 0 if report["meets_target"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
