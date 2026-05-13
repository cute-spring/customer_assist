# Customer Assist MVP0+

Customer intent recognition assistant MVP0+ for customer support scenarios.

## Current Phase
- Implemented: `P0-0`, `P0-1`, `P0-2`, `P0-3`, `P0-4`
- Next: `P0-5`

## Quick Start

1. Create environment and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Validate intents:

```bash
python scripts/validate_intents.py
```

3. Build intent index (fallback mode):

```bash
python scripts/build_intent_index.py
```

4. Start backend:

```bash
uvicorn app.main:app --reload
```

5. Verify health API:

```bash
curl http://127.0.0.1:8000/health
```

Expected response:

```json
{"status":"ok","service":"customer-assist-mvp0-plus"}
```

6. Open frontend demo page:

```bash
open http://127.0.0.1:8000/
```

## Implemented APIs
- `GET /`
- `GET /health`
- `POST /sessions`
- `GET /sessions/{session_id}/state`
- `POST /sessions/{session_id}/state/patch`
- `POST /sessions/{session_id}/transcript`
- `GET /sessions/{session_id}/transcript`
- `POST /sessions/{session_id}/turns`

## Implemented P0-2 Services
- `ContextBuilder`
- `IntentIndexBuilder`
- `KeywordRecallService`
- `VectorRecallService` (fallback cosine)
- `CandidateMerger`
- `RerankingService` (fallback weighted scoring)

## Implemented P0-3 / P0-4
- Turn orchestration with intent decision, slot extraction, agent assist, and debug trace
- Web demo UI with three panels, session creation, turn input, and sample dialogue replay

## Environment

Copy `.env.example` to `.env` and adjust if needed.

Key defaults:
- `EMBEDDING_MODE=fallback`
- `RERANKING_MODE=fallback`
