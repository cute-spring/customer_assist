#!/usr/bin/env python
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _run_step(name: str, command: list[str], dry_run: bool) -> dict:
    if dry_run:
        return {"name": name, "ok": True, "skipped": True, "command": command}

    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
    return {
        "name": name,
        "ok": result.returncode == 0,
        "skipped": False,
        "command": command,
        "stdout": (result.stdout or "").strip(),
        "stderr": (result.stderr or "").strip(),
    }


def run_preflight(evidence_dir: Path, executed_by: str, dry_run: bool, target_level: str) -> dict:
    local_record = evidence_dir / "phase11_local_drill_record.json"
    steps = [
        _run_step(
            "generate_local_evidence",
            [
                sys.executable,
                str(ROOT / "scripts" / "generate_phase11_local_evidence.py"),
                "--output",
                str(local_record),
                "--executed-by",
                executed_by,
            ],
            dry_run,
        ),
        _run_step(
            "validate_local_evidence",
            [
                sys.executable,
                str(ROOT / "scripts" / "validate_phase11_evidence.py"),
                str(local_record),
            ],
            dry_run,
        ),
        _run_step(
            "audit_evidence_dir",
            [
                sys.executable,
                str(ROOT / "scripts" / "audit_phase11_evidence_dir.py"),
                "--dir",
                str(evidence_dir),
            ],
            dry_run,
        ),
        _run_step(
            "evaluate_readiness",
            [
                sys.executable,
                str(ROOT / "scripts" / "evaluate_phase11_readiness.py"),
                "--dir",
                str(evidence_dir),
                "--target-level",
                target_level,
            ],
            dry_run,
        ),
    ]

    ok = all(step["ok"] for step in steps)
    readiness_level = "unknown"
    if not dry_run:
        for step in steps:
            if step["name"] == "evaluate_readiness" and step.get("stdout"):
                try:
                    readiness_level = json.loads(step["stdout"]).get("readiness_level", "unknown")
                except json.JSONDecodeError:
                    readiness_level = "unknown"
                break
    else:
        readiness_level = "dry-run"

    meets_target = None
    if not dry_run:
        for step in steps:
            if step["name"] == "evaluate_readiness" and step.get("stdout"):
                try:
                    meets_target = json.loads(step["stdout"]).get("meets_target")
                except json.JSONDecodeError:
                    meets_target = False
                break
    else:
        meets_target = True

    return {
        "ok": ok,
        "dry_run": dry_run,
        "evidence_dir": str(evidence_dir),
        "target_level": target_level,
        "meets_target": meets_target,
        "readiness_level": readiness_level,
        "steps": steps,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Phase 11 preflight checks and output a structured report.")
    parser.add_argument(
        "--evidence-dir",
        default=str(ROOT / "docs" / "operations" / "evidence"),
        help="Directory containing Phase 11 evidence records.",
    )
    parser.add_argument(
        "--executed-by",
        default="local-dev-operator",
        help="Executor identifier for local evidence generation.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Do not execute commands; return planned preflight steps.",
    )
    parser.add_argument(
        "--target-level",
        default="local-ready",
        choices=["local-ready", "production-ready"],
        help="Minimum readiness level required.",
    )
    args = parser.parse_args()

    report = run_preflight(Path(args.evidence_dir), args.executed_by, args.dry_run, args.target_level)
    print(json.dumps(report, ensure_ascii=False))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
