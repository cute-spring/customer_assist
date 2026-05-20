from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_phase11_runbook_exists():
    runbook = ROOT / "docs" / "operations" / "production_governance_runbook_20260520.md"
    assert runbook.exists(), f"missing production governance runbook: {runbook}"


def test_phase11_runbook_contains_required_gates_and_rollback_steps():
    runbook = ROOT / "docs" / "operations" / "production_governance_runbook_20260520.md"
    text = runbook.read_text(encoding="utf-8")

    required_markers = [
        "Environment Matrix",
        "Pre-Release Gate Checklist",
        "Rollback Strategy",
        "Failure Drills",
        "pytest -q",
        "python scripts/build_intent_index.py",
        "python scripts/validate_intents.py",
        "python scripts/run_eval.py --cases examples/eval_cases.json",
        "python scripts/validate_phase11_evidence.py docs/operations/evidence/phase11_drill_record_template.json",
        "python scripts/generate_phase11_local_evidence.py --output docs/operations/evidence/phase11_local_drill_record.json",
        "python scripts/validate_phase11_evidence.py docs/operations/evidence/phase11_local_drill_record.json",
        "python scripts/audit_phase11_evidence_dir.py --dir docs/operations/evidence",
        "python scripts/evaluate_phase11_readiness.py --dir docs/operations/evidence",
        "python scripts/run_phase11_preflight.py --evidence-dir docs/operations/evidence",
        "POST /admin/release-gate",
    ]
    for marker in required_markers:
        assert marker in text, f"missing required runbook marker: {marker}"
