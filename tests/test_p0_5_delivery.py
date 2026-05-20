import json
import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_p0_5_required_artifacts_exist():
    required = [
        ROOT / "README.md",
        ROOT / "requirements.txt",
        ROOT / ".env.example",
        ROOT / "examples" / "new_device_transfer_limit_dialogue.json",
        ROOT / "examples" / "eval_cases.json",
        ROOT / "tests",
        ROOT / "scripts" / "run_eval.py",
    ]
    for path in required:
        assert path.exists(), f"missing required P0-5 artifact: {path}"


def test_run_eval_outputs_required_metrics_json():
    command = [
        sys.executable,
        str(ROOT / "scripts" / "run_eval.py"),
        "--cases",
        str(ROOT / "examples" / "eval_cases.json"),
    ]
    env = os.environ.copy()
    env["EMBEDDING_MODE"] = "fallback"
    env["EMBEDDING_PROVIDER"] = "fallback"
    env["RERANKING_MODE"] = "fallback"
    env["RERANKER_PROVIDER"] = "fallback"
    env["OPENROUTER_API_KEY"] = ""
    env["OPENAI_API_KEY"] = ""

    result = subprocess.run(
        command,
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
        env=env,
    )
    metrics = json.loads(result.stdout)

    assert metrics["total_cases"] >= 1
    assert 0.0 <= metrics["top1_accuracy"] <= 1.0
    assert 0.0 <= metrics["top3_hit_rate"] <= 1.0
    assert 0.0 <= metrics["slot_accuracy"] <= 1.0
    assert isinstance(metrics["failed_cases"], list)
