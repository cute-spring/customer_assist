import json
import subprocess
import sys
from pathlib import Path
import tempfile


ROOT = Path(__file__).resolve().parents[1]


def test_generate_phase11_env_evidence_success():
    script = ROOT / "scripts" / "generate_phase11_env_evidence.py"
    with tempfile.TemporaryDirectory() as tmpdir:
        output = Path(tmpdir) / "staging_record.json"
        result = subprocess.run(
            [
                sys.executable,
                str(script),
                "--environment",
                "staging",
                "--output",
                str(output),
                "--executed-by",
                "alice",
                "--drill-type",
                "provider_failure",
                "--scenario",
                "staging provider timeout drill",
                "--commands-executed",
                "pytest -q,python scripts/run_eval.py --cases examples/eval_cases.json",
                "--vector-status-observed",
                "success",
                "--rerank-status-observed",
                "success",
                "--state-integrity-ok",
                "--eval-completed",
                "--turn-error-rate",
                "0.01",
                "--p95-latency-ms",
                "120",
                "--can-release",
                "--release-reason",
                "within thresholds",
                "--passed-minimum-bar",
                "--evidence-links",
                "https://example.com/dashboard,https://example.com/logs",
                "--runtime-owner",
                "alice",
                "--governance-owner",
                "bob",
                "--quality-owner",
                "carol",
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        body = json.loads(result.stdout)
        assert body["ok"] is True
        assert output.exists()


def test_generate_phase11_env_evidence_fails_without_required_owner():
    script = ROOT / "scripts" / "generate_phase11_env_evidence.py"
    with tempfile.TemporaryDirectory() as tmpdir:
        output = Path(tmpdir) / "prod_record.json"
        result = subprocess.run(
            [
                sys.executable,
                str(script),
                "--environment",
                "prod",
                "--output",
                str(output),
                "--executed-by",
                "alice",
                "--drill-type",
                "release_gate",
                "--scenario",
                "prod release gate check",
                "--commands-executed",
                "pytest -q",
                "--vector-status-observed",
                "success",
                "--rerank-status-observed",
                "success",
                "--state-integrity-ok",
                "--eval-completed",
                "--turn-error-rate",
                "0.0",
                "--p95-latency-ms",
                "100",
                "--release-reason",
                "ok",
                "--evidence-links",
                "https://example.com/dashboard",
                "--runtime-owner",
                "alice",
                "--governance-owner",
                "bob",
                # missing --quality-owner
            ],
            capture_output=True,
            text=True,
        )
        assert result.returncode != 0
