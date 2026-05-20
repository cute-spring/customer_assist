import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_generate_phase11_local_evidence_and_validate(tmp_path):
    output = tmp_path / "phase11_local_drill_record.json"

    gen = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "generate_phase11_local_evidence.py"),
            "--output",
            str(output),
            "--executed-by",
            "ci-test",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    gen_body = json.loads(gen.stdout)
    assert gen_body["ok"] is True
    assert output.exists()

    payload = json.loads(output.read_text(encoding="utf-8"))
    assert payload["environment"] == "local-dev"
    assert payload["executed_by"] == "ci-test"

    validate = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "validate_phase11_evidence.py"), str(output)],
        check=True,
        capture_output=True,
        text=True,
    )
    validate_body = json.loads(validate.stdout)
    assert validate_body["ok"] is True
