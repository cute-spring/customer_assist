import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_phase11_preflight_dry_run_outputs_expected_structure():
    script = ROOT / "scripts" / "run_phase11_preflight.py"
    result = subprocess.run(
        [sys.executable, str(script), "--dry-run"],
        check=True,
        capture_output=True,
        text=True,
    )
    body = json.loads(result.stdout)

    assert body["ok"] is True
    assert body["dry_run"] is True
    assert body["target_level"] == "local-ready"
    assert body["meets_target"] is True
    assert body["readiness_level"] == "dry-run"
    assert isinstance(body["steps"], list)
    assert len(body["steps"]) == 4
    expected_names = [
        "generate_local_evidence",
        "validate_local_evidence",
        "audit_evidence_dir",
        "evaluate_readiness",
    ]
    assert [step["name"] for step in body["steps"]] == expected_names
