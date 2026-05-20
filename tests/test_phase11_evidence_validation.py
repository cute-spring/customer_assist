import json
import subprocess
import sys
from pathlib import Path
import tempfile


ROOT = Path(__file__).resolve().parents[1]


def test_phase11_evidence_template_exists_and_is_valid_json():
    template = ROOT / "docs" / "operations" / "evidence" / "phase11_drill_record_template.json"
    assert template.exists(), f"missing evidence template: {template}"
    payload = json.loads(template.read_text(encoding="utf-8"))
    assert payload["environment"] in {"local-dev", "staging", "prod"}


def test_validate_phase11_evidence_script_accepts_template():
    script = ROOT / "scripts" / "validate_phase11_evidence.py"
    template = ROOT / "docs" / "operations" / "evidence" / "phase11_drill_record_template.json"
    result = subprocess.run(
        [sys.executable, str(script), str(template)],
        check=True,
        capture_output=True,
        text=True,
    )
    body = json.loads(result.stdout)
    assert body["ok"] is True


def test_validate_phase11_evidence_rejects_staging_record_with_tbd_owners():
    script = ROOT / "scripts" / "validate_phase11_evidence.py"
    template = ROOT / "docs" / "operations" / "evidence" / "phase11_drill_record_template.json"
    payload = json.loads(template.read_text(encoding="utf-8"))
    payload["environment"] = "staging"
    payload["executed_by"] = "TBD (name)"
    payload["approvals"]["runtime_owner"] = "TBD"

    with tempfile.TemporaryDirectory() as tmpdir:
        target = Path(tmpdir) / "staging_bad_record.json"
        target.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(script), str(target)],
            capture_output=True,
            text=True,
        )
        assert result.returncode != 0


def test_validate_phase11_evidence_rejects_staging_record_without_evidence_links():
    script = ROOT / "scripts" / "validate_phase11_evidence.py"
    template = ROOT / "docs" / "operations" / "evidence" / "phase11_drill_record_template.json"
    payload = json.loads(template.read_text(encoding="utf-8"))
    payload["environment"] = "staging"
    payload["executed_by"] = "alice"
    payload["evidence_links"] = []
    payload["approvals"]["runtime_owner"] = "alice"
    payload["approvals"]["governance_owner"] = "bob"
    payload["approvals"]["quality_owner"] = "carol"

    with tempfile.TemporaryDirectory() as tmpdir:
        target = Path(tmpdir) / "staging_no_links_record.json"
        target.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(script), str(target)],
            capture_output=True,
            text=True,
        )
        assert result.returncode != 0
