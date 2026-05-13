# Customer Assist MVP0+

Customer intent recognition assistant MVP0+ for customer support scenarios.

## Current Phase
- Implemented: `P0-0`, `P0-1`
- Next: `P0-2`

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

3. Start backend:

```bash
uvicorn app.main:app --reload
```

4. Verify health API:

```bash
curl http://127.0.0.1:8000/health
```

Expected response:

```json
{"status":"ok","service":"customer-assist-mvp0-plus"}
```

5. Open frontend demo page:

- Open `frontend/index.html` in browser.

## Implemented APIs
- `GET /health`
- `POST /sessions`
- `GET /sessions/{session_id}/state`
- `POST /sessions/{session_id}/state/patch`
- `POST /sessions/{session_id}/transcript`
- `GET /sessions/{session_id}/transcript`

## Environment

Copy `.env.example` to `.env` and adjust if needed.

Key defaults:
- `EMBEDDING_MODE=fallback`
- `RERANKING_MODE=fallback`
