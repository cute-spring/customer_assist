import json
import subprocess
import sys
from pathlib import Path
import tempfile


ROOT = Path(__file__).resolve().parents[1]


def _base_record(environment: str) -> dict:
    return {
        "record_id": f"drill-20260520-{environment}",
        "environment": environment,
        "drill_date": "2026-05-20",
        "executed_by": "ci-user",
        "owner_role": "Oncall/infra owner",
        "drill_type": "provider_failure",
        "scenario": "test scenario",
        "commands_executed": ["pytest -q"],
        "observations": {
            "vector_status_observed": "success",
            "rerank_status_observed": "success",
            "state_integrity_ok": True,
            "eval_completed": True,
        },
        "slo_observations": {
            "turn_error_rate": 0.0,
            "p95_latency_ms": 10,
            "notes": "ok",
        },
        "release_gate_result": {
            "can_release": True,
            "reason": "ok",
        },
        "rollback_check": {
            "rollback_triggered": False,
            "rollback_duration_minutes": 0,
            "rollback_notes": "ok",
        },
        "passed_minimum_bar": True,
        "followup_actions": [],
        "evidence_links": ["https://example.com/evidence"],
        "approvals": {
            "runtime_owner": "runtime-owner",
            "governance_owner": "governance-owner",
            "quality_owner": "quality-owner",
        },
    }


def test_phase11_readiness_not_ready_without_local_record():
    script = ROOT / "scripts" / "evaluate_phase11_readiness.py"
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / "staging.json").write_text(
            json.dumps(_base_record("staging"), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        result = subprocess.run(
            [sys.executable, str(script), "--dir", str(tmp_path)],
            capture_output=True,
            text=True,
        )
        body = json.loads(result.stdout)
        assert result.returncode != 0
        assert body["readiness_level"] == "not-ready"


def test_phase11_readiness_local_ready_with_only_local_record():
    script = ROOT / "scripts" / "evaluate_phase11_readiness.py"
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / "local.json").write_text(
            json.dumps(_base_record("local-dev"), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        result = subprocess.run(
            [sys.executable, str(script), "--dir", str(tmp_path)],
            check=True,
            capture_output=True,
            text=True,
        )
        body = json.loads(result.stdout)
        assert body["readiness_level"] == "local-ready"
        assert body["meets_target"] is True


def test_phase11_readiness_production_ready_with_all_env_records():
    script = ROOT / "scripts" / "evaluate_phase11_readiness.py"
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        for env in ("local-dev", "staging", "prod"):
            (tmp_path / f"{env}.json").write_text(
                json.dumps(_base_record(env), ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        result = subprocess.run(
            [sys.executable, str(script), "--dir", str(tmp_path)],
            check=True,
            capture_output=True,
            text=True,
        )
        body = json.loads(result.stdout)
        assert body["readiness_level"] == "production-ready"
        assert body["meets_target"] is True


def test_phase11_readiness_fails_when_target_is_production_ready_but_only_local_exists():
    script = ROOT / "scripts" / "evaluate_phase11_readiness.py"
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / "local.json").write_text(
            json.dumps(_base_record("local-dev"), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        result = subprocess.run(
            [sys.executable, str(script), "--dir", str(tmp_path), "--target-level", "production-ready"],
            capture_output=True,
            text=True,
        )
        body = json.loads(result.stdout)
        assert result.returncode != 0
        assert body["readiness_level"] == "local-ready"
        assert body["meets_target"] is False
