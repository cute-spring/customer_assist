# Customer-Assist MVP0+ Execution Plan (Strict Phase Gates)

Source plan: `codes_phased_plan_customer_assist_mvp0plus_p1.md`

## Execution Rule
Do not start the next phase until current phase gate is PASS.

## P0-0 Gate
- Objective: Project skeleton and runnable base.
- Deliverables:
  - `app/main.py`
  - `app/settings.py`
  - `app/schemas.py`
  - `requirements.txt`
  - `.env.example`
  - `README.md` (initial)
  - `frontend/index.html`
  - `GET /health`
- Required commands:
  - `uvicorn app.main:app --reload`
  - `curl http://localhost:8000/health`
- Acceptance checks:
  - Service starts
  - `/health` returns `status=ok`
  - Frontend page opens
  - README has startup instructions
- Done evidence:
  - To be filled after execution

## P0-1 Gate
- Objective: Config, transcript, and state basics.
- Deliverables: intent loader/validator, transcript store, state manager, session/state/transcript APIs.
- Required commands: `python scripts/validate_intents.py`
- Acceptance checks: validation passes; state version increments.
- Done evidence: pending.

## P0-2 Gate
- Objective: Recall and reranking pipeline.
- Deliverables: context builder, index builder, keyword recall, vector fallback, merger, reranking fallback.
- Required commands: `python scripts/build_intent_index.py`
- Acceptance checks: expected top3 contains required intents for sample query.
- Done evidence: pending.

## P0-3 Gate
- Objective: Decision, slots, assist, full turns API.
- Deliverables: decision service, slot extractor, assist generator, debug collector, `/sessions/{id}/turns`.
- Required commands: API integration run with example dialogue.
- Acceptance checks: expected intent evolution and slot updates.
- Done evidence: pending.

## P0-4 Gate
- Objective: Demo UI + debug visualization.
- Deliverables: 3-column UI with sample replay.
- Required commands: manual UI run.
- Acceptance checks: stepwise state/intent/debug progression visible.
- Done evidence: pending.

## P0-5 Gate
- Objective: Test + eval + docs hardening.
- Deliverables: tests, eval cases, run_eval, complete README.
- Required commands:
  - `pip install -r requirements.txt`
  - `python scripts/validate_intents.py`
  - `python scripts/build_intent_index.py`
  - `uvicorn app.main:app --reload`
  - `python scripts/run_eval.py`
  - `pytest`
- Acceptance checks: all commands succeed.
- Done evidence: pending.

## P1-A / P1-B / P1-C
Implemented only after P0 complete PASS.

---

## P0-0 Execution Evidence (2026-05-13)
- `python -m py_compile app/main.py app/settings.py app/schemas.py` -> PASS
- FastAPI test client `/health` check -> PASS
  - status_code: `200`
  - body: `{"status":"ok","service":"customer-assist-mvp0-plus"}`
- Gate decision: `PASS`

Next allowed phase: `P0-1`

## P0-1 Execution Evidence (2026-05-13)
- `python scripts/validate_intents.py` -> PASS
  - result: `validation_passed=true`
- `pytest -q tests/test_api_sessions.py` -> PASS
  - result: `2 passed`
- Gate decision: `PASS`

Next allowed phase: `P0-2`

## P0-2 Execution Evidence (2026-05-13)
- `pytest -q tests/test_context_builder.py tests/test_candidate_merger.py tests/test_p0_2_pipeline.py` -> PASS
  - result: `3 passed`
- `python scripts/build_intent_index.py` -> PASS
  - result:
    - `intent_count=10`
    - `keyword_index_status=success`
    - `vector_index_status=success`
    - `embedding_mode=fallback`
- Sample query top3 check (`手机银行，今天换了新手机登录，然后转账提示账户存在安全风险`) -> PASS
  - top3: `risk_control_new_device_transfer_limit`, `risk_control_account_limit`, `account_transfer_restriction`
- Gate decision: `PASS`

Next allowed phase: `P0-3`

## P0-3 Execution Evidence (2026-05-13)
- `pytest -q tests/test_intent_decision.py tests/test_slot_extractor.py tests/test_turns_pipeline.py` -> PASS
  - result: `3 passed`
- `pytest -q tests` -> PASS
  - result: `8 passed`
- Dialogue progression verification -> PASS (`tests/test_turns_pipeline.py`)
  - `我转账转不出去` -> `transfer_failure_general`/`account_transfer_restriction`
  - `提示账户存在安全风险` -> `risk_control_account_limit`
  - `我今天换了新手机登录` -> `risk_control_new_device_transfer_limit`
  - `能不能马上解除` -> primary intent unchanged, `customer_goal=release_limit`
- Debug contract check -> PASS
  - includes `query_text`, candidates, `switch_reason`, and `full_transcript_sent_to_model=false`
- Gate decision: `PASS`

Next allowed phase: `P0-4`

## P0-4 Execution Evidence (2026-05-13)
- `pytest -q tests/test_frontend_demo.py` -> PASS
  - result: `2 passed`
- `pytest -q tests` -> PASS
  - result: `10 passed`
- Live server smoke check -> PASS
  - `GET /` served the demo page at `http://127.0.0.1:8000/`
  - `/static/app.js` and `/static/style.css` served successfully
- Browser demo verification -> PASS
  - three-column layout rendered in Chrome
  - `Load Sample Dialogue` replayed all 4 turns
  - state progressed to `state_version=5`
  - final primary intent remained `risk_control_new_device_transfer_limit`
  - final slots included `customer_goal=release_limit`
  - debug flag showed `full_transcript_sent_to_model=false`
- Gate decision: `PASS`

Next allowed phase: `P0-5`
