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

## Add A New Intent

Edit:
- `app/config/intents.json`

Add one new object in the top-level array, following existing entries. Recommended minimum fields:
- `intent_id` (must be unique)
- `name`
- `description` (non-empty)
- `positive_examples` (at least 2)
- `negative_examples`
- `keywords` (non-empty)
- `strong_triggers`
- `exclusion_keywords`
- `required_slots` (must exist in `app/config/slot_rules.json`)
- `optional_slots`
- `clarification_questions` (for missing slots)
- `related_knowledge`
- `compliance_notes`
- `risk_level` (`low` / `medium` / `high`)
- `status` (`active` / `draft` / `inactive`)
- `priority`

Then run:

```bash
python scripts/validate_intents.py
python scripts/build_intent_index.py
```

Why both steps:
- `validate_intents.py` checks config quality and schema rules.
- `build_intent_index.py` rebuilds keyword/vector indexes used by runtime recall.

Optional but recommended:

```bash
pytest -q
```

If you also want a replayable sample in UI dropdown:
- Add a JSON file under `examples/` with format:

```json
[
  {"speaker": "customer", "text": "..."},
  {"speaker": "agent", "text": "..."}
]
```

- `GET /samples/dialogues` will auto-discover valid `examples/*.json` files.

## Build Intent Index

```bash
python scripts/build_intent_index.py
```

This writes index artifacts under `data/index/`.
Vector backend behavior:
- Local SQLite + `sqlite-vec` (`data/index/vector_index.sqlite`)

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

Default:

```env
EMBEDDING_PROVIDER=fallback
RERANKER_PROVIDER=fallback
```

OpenRouter setup (local-first, optional):

```env
EMBEDDING_PROVIDER=openrouter
RERANKER_PROVIDER=openrouter
OPENROUTER_API_KEY=your_token_here
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
OPENROUTER_EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
OPENROUTER_RERANKER_MODEL=cohere/rerank-v3.5
```

Planned provider portability:
- `EMBEDDING_PROVIDER=gcp` and `RERANKER_PROVIDER=gcp` paths are scaffolded as adapters.
- Current GCP adapters are placeholders to keep interface boundaries stable while we finalize the concrete service contract.
- OpenRouter reranking uses the dedicated `/rerank` API when `RERANKER_PROVIDER=openrouter`.

After switching providers, rebuild index and rerun eval/tests.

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
    ops/
    runtime/
  config/
  intent_ops_governance/
  quality_feedback_loop/
  runtime_core/
  runtime_infrastructure/
  main.py
  schemas.py
  settings.py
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
docs/architecture/
docs/assessments/
docs/plans/
```

## Environment

Copy `.env.example` to `.env` and edit values as needed.
