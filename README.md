# Customer Assist MVP0+

Customer intent recognition assistant for customer support scenarios. This MVP0+ release focuses on stable fallback-first intent understanding, transparent debug traces, and a runnable demo surface.

## MVP0+ Scope

Implemented phase scope:
- `P0-0`: project scaffold and runtime settings
- `P0-1`: intent config and validation
- `P0-2`: recall/rerank foundations with fallback behavior
- `P0-3`: turn orchestration and conversation state updates
- `P0-4`: Web demo UI + debug visualization
- `P0-5`: delivery assets, evaluation script, tests, and documentation

Not included yet:
- `P1-A` governance service family (quality review, overlap detection, regression governance, enhanced debug/feedback/versioning)

## Install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Start Backend

```bash
uvicorn app.main:app --reload
```

Health check:

```bash
curl http://127.0.0.1:8000/health
```

Expected:

```json
{"status":"ok","service":"customer-assist-mvp0-plus"}
```

## Open Frontend

With backend running:

```bash
open http://127.0.0.1:8000/
```

## Validate Intents

```bash
python scripts/validate_intents.py
```

## Build Intent Index

```bash
python scripts/build_intent_index.py
```

This writes index artifacts under `data/index/`.

## Run Sample Dialogue

CLI file exists at:
- `examples/new_device_transfer_limit_dialogue.json`

Manual replay in Web UI:
1. Open the demo page.
2. Click `Create Session`.
3. Click `Load Sample Dialogue`.
4. Observe left/middle/right panels update incrementally.

## Run Evaluation

```bash
python scripts/run_eval.py --cases examples/eval_cases.json
```

Output shape:

```json
{
  "total_cases": 10,
  "top1_accuracy": 1.0,
  "top3_hit_rate": 1.0,
  "slot_accuracy": 1.0,
  "failed_cases": []
}
```

## Run Tests

```bash
pytest -q
```

## Switch Fallback / Real Model

Configuration file: `.env` (copy from `.env.example`)

Fallback-first default:

```env
EMBEDDING_MODE=fallback
RERANKING_MODE=fallback
```

When real model integrations are added later, switch these values accordingly (for example `real`), then rebuild index and rerun eval/tests.

## API Summary

- `GET /` demo UI
- `GET /health` service health
- `POST /sessions` create a session
- `GET /sessions/{session_id}/state` get conversation state
- `POST /sessions/{session_id}/state/patch` patch conversation state
- `POST /sessions/{session_id}/transcript` append transcript turn
- `GET /sessions/{session_id}/transcript` get transcript
- `POST /sessions/{session_id}/turns` run one turn through recall/rerank/decision/assist/debug pipeline

## Directory Structure

```text
app/
  api/
  config/
  services/
  main.py
scripts/
  validate_intents.py
  build_intent_index.py
  run_eval.py
examples/
  new_device_transfer_limit_dialogue.json
  eval_cases.json
data/index/
frontend/
tests/
docs/plans/
```

## Environment

Copy `.env.example` to `.env` and edit values as needed.
