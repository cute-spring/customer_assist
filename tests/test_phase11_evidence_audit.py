import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_audit_phase11_evidence_dir_skips_template_and_passes():
    script = ROOT / "scripts" / "audit_phase11_evidence_dir.py"
    evidence_dir = ROOT / "docs" / "operations" / "evidence"
    result = subprocess.run(
        [sys.executable, str(script), "--dir", str(evidence_dir)],
        check=True,
        capture_output=True,
        text=True,
    )
    body = json.loads(result.stdout)
    assert body["ok"] is True
    assert body["total_records"] == 0
