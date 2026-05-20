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


def audit_dir(evidence_dir: Path) -> dict:
    files = sorted(path for path in evidence_dir.glob("*.json") if not path.name.endswith("_template.json"))
    results: list[dict] = []
    ok = True
    for path in files:
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
            validate_record(payload)
            results.append({"file": str(path), "ok": True})
        except Exception as exc:  # noqa: BLE001
            ok = False
            results.append({"file": str(path), "ok": False, "error": str(exc)})

    return {
        "ok": ok,
        "total_records": len(files),
        "results": results,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit all Phase 11 evidence records in a directory.")
    parser.add_argument(
        "--dir",
        default=str(ROOT / "docs" / "operations" / "evidence"),
        help="Evidence directory containing JSON records.",
    )
    args = parser.parse_args()

    report = audit_dir(Path(args.dir))
    print(json.dumps(report, ensure_ascii=False))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
