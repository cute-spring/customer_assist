# Handoff: Next Follow-up (2026-05-20)

## Current State

- Four-layer boundary architecture work is largely complete.
- Latest full regression: `pytest -q` => `77 passed, 2 warnings`.
- Requirement-level audit status is now strict completion (`15/15` Proven).
- Phase 11 readiness gate reached `production-ready` with validated `local-dev/staging/prod` evidence.

## What Was Already Built

- Enforceable dependency guards for:
  - `runtime_core`
  - `runtime_infrastructure`
  - `intent_ops_governance`
  - `quality_feedback_loop`
  - application composition boundaries
- Runtime/ops application split with injectable wiring tests.
- Feedback-to-governance E2E loop:
  - `/sessions/{id}/feedback`
  - `/admin/intent-recommendations/from-feedback`
- Phase 11 tooling:
  - `scripts/validate_phase11_evidence.py`
  - `scripts/generate_phase11_local_evidence.py`
  - `scripts/generate_phase11_env_evidence.py`
  - `scripts/audit_phase11_evidence_dir.py`
  - `scripts/evaluate_phase11_readiness.py`
  - `scripts/run_phase11_preflight.py`

## Remaining Work (Only High-Value Items)

1. Keep evidence records fresh for each release window (new staging/prod drills + SLO snapshots).
2. Re-run readiness ladder after runtime/ops changes.

## Exact Resume Commands

```bash
python scripts/run_phase11_preflight.py --evidence-dir docs/assessments/evidence --target-level production-ready
```

```bash
python scripts/generate_phase11_env_evidence.py \
  --environment staging \
  --output docs/operations/evidence/phase11_staging_record.json \
  --executed-by <name> \
  --drill-type provider_failure \
  --scenario "<scenario>" \
  --commands-executed "<cmd1>,<cmd2>" \
  --vector-status-observed <status> \
  --rerank-status-observed <status> \
  --state-integrity-ok \
  --eval-completed \
  --turn-error-rate <float> \
  --p95-latency-ms <float> \
  --release-reason "<text>" \
  --passed-minimum-bar \
  --evidence-links "<dashboard_link>,<log_link>" \
  --runtime-owner <name> \
  --governance-owner <name> \
  --quality-owner <name>
```

```bash
python scripts/generate_phase11_env_evidence.py \
  --environment prod \
  --output docs/operations/evidence/phase11_prod_record.json \
  --executed-by <name> \
  --drill-type release_gate \
  --scenario "<scenario>" \
  --commands-executed "<cmd1>,<cmd2>" \
  --vector-status-observed <status> \
  --rerank-status-observed <status> \
  --state-integrity-ok \
  --eval-completed \
  --turn-error-rate <float> \
  --p95-latency-ms <float> \
  --release-reason "<text>" \
  --passed-minimum-bar \
  --evidence-links "<dashboard_link>,<log_link>" \
  --runtime-owner <name> \
  --governance-owner <name> \
  --quality-owner <name>
```

```bash
python scripts/validate_phase11_evidence.py --evidence-dir docs/assessments/evidence --report-out docs/assessments/evidence/validation_report_latest.md
python scripts/evaluate_phase11_readiness.py --evidence-dir docs/assessments/evidence --target-level production-ready --report-out docs/assessments/evidence/readiness_production_ready_latest.md
```

## Done Criteria for Next Session

- Regression remains passing.
- Evidence validation passes.
- Readiness remains `production-ready`.
