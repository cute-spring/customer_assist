# Customer Assist MVP0+ / P1 Closeout Handoff (2026-05-14)

## 1. Stage Summary

Current plan baseline: `codes_phased_plan_customer_assist_mvp0plus_p1.md`

Assessment result:
- Planned phases through `P1-C` are complete at implementation/test level.
- No concrete `P2` phase definition exists in the current plan document.
- Current execution mode should be handoff/planning input collection, not further unscoped implementation on this branch.

## 2. Completed Phases and Verification Evidence

### 2.1 Completed phases (plan-level)
- `P0-0` project scaffold and runtime baseline: complete
- `P0-1` config/transcript/state baseline: complete
- `P0-2` context/recall/merge/rerank pipeline: complete
- `P0-3` intent decision + slot extraction + agent assist: complete
- `P0-4` Web UI + debug visualization: complete
- `P0-5` tests/eval/README delivery: complete
- `P1-A` first governance batch: complete
- `P1-B` second governance batch: complete
- `P1-C` third enhancement batch: complete

### 2.2 Verification evidence (executed)
- `pytest -q tests/test_p0_5_delivery.py tests/test_p1_a_governance.py tests/test_p1_b_governance.py tests/test_p1_c_enhancements.py`
- Result: `15 passed, 2 warnings in 1.35s` (2026-05-14)

### 2.3 Verification evidence (existing repo audit)
- Existing audit document: `docs/assessments/Project_Status_Audit_20260513.md`
- Recorded evidence includes:
  - `python scripts/validate_intents.py` PASS
  - `python scripts/build_intent_index.py` PASS
  - `python scripts/run_eval.py --cases examples/eval_cases.json` PASS
  - `pytest -q` overall PASS (`31 passed` at audit time)

## 3. Remaining Open Questions (Plan Section 12)

Source: section 12 of `codes_phased_plan_customer_assist_mvp0plus_p1.md`

### 12.1 Business scope
1. Is the first MVP0+ domain confirmed as retail banking support?
2. Is first scope limited to transfer/account/mobile banking/risk control?
3. Should first-batch intent count target 30, 50, or 100?

### 12.2 Intent configuration
4. Can business provide real de-identified customer utterances?
5. Can each intent provide at least 3 positive and 2 negative examples?
6. Are there existing FAQ/SOP IDs for `related_knowledge`?

### 12.3 Model/runtime
7. Must P0 remain fully offline?
8. Is downloading open-source embedding/reranker allowed?
9. Is Mac local runtime still the priority?
10. Is later deployment expected on GCP or internal servers?

### 12.4 Acceptance criteria
11. Is P0 Top-1 Accuracy target of 70% acceptable?
12. Is P0 Top-3 Hit Rate target of 85% acceptable?
13. Is next-question quality evaluated by human business experts?

### 12.5 Frontend experience
14. Is P0 frontend demo-only?
15. Do business users need direct intent editing?
16. Should business-friendly editor stay in `P1-C` scope?

### 12.6 Feedback loop
17. Should agent feedback be record-only (no auto-optimization)?
18. Is feedback export reporting required?
19. Is intent-level feedback aggregation required?

## 4. Current Decision-Closure Assessment

Decision matrix baseline:
- See `docs/assessments/Section12_Decision_Matrix_20260514.md`.
- Current final status snapshot: `1 confirmed`, `18 unresolved`.
- No new stakeholder-approved answers were found in the repo beyond the prior audit and handoff materials.

Priority closure set:
- High-risk items to resolve first: `7`, `8`, `10`, `11`, `12`, `13`.
- Current target closure date for that blocking set: `2026-05-21`.

## 5. Exact Blocking Decisions Before P2 Planning

The following decisions must be confirmed before any formal post-`P1-C` implementation plan is started:

1. Whether pilot/runtime policy must remain fully offline (`7`).
2. Whether open-source embedding/reranker downloads are allowed (`8`).
3. Which deployment path is in scope: local-only, GCP, or internal network (`10`).
4. Whether `Top-1 Accuracy >= 70%` is the accepted baseline (`11`).
5. Whether `Top-3 Hit Rate >= 85%` is the accepted baseline (`12`).
6. What human-review rubric approves next-question quality (`13`).

## 6. Governance Meeting Agenda

Recommended next governance meeting date:
- On or before `2026-05-21`

Agenda:
1. Confirm runtime policy: offline-only vs controlled model download.
2. Confirm deployment path: local demo, GCP, or internal network.
3. Confirm acceptance thresholds and the exact evaluation dataset baseline.
4. Confirm human-review rubric and sampling method for next-question quality.
5. Assign real human owners to all section 12 items and replace current owner aliases.
6. Decide whether unresolved medium-risk items can remain open during pilot-readiness planning.

Expected outputs from the meeting:
1. Signed decisions for items `7`, `8`, `10`, `11`, `12`, `13`.
2. Real human owner names for items `1` to `19`.
3. A go/no-go call on whether `P2-Pilot Readiness and Governance Operations` planning may begin.

## 7. Scope Guardrails for Next Thread

- Continue from current branch baseline; do not redesign MVP0+/P1 architecture.
- Do not add a new implementation phase without converting section 12 answers into explicit requirements first.
- Keep fallback/offline-capable path intact unless new approval explicitly changes runtime policy.

## 8. Next Objective for New Thread / Planning Cycle

Primary next objective:
- Close the blocking decision set for section 12 and update the matrix with evidence, owner names, and decision dates.

Escalation rule:
- If audit or stakeholder input reveals a phase beyond `P1-C`, switch to `$project-execution-advisor` and generate a new plan beginning from section 12 confirmations.

## 9. New Thread Prompt (Copy/Paste)

Use this prompt in the next thread:

```text
Continue work on branch baseline for customer_assist. This is a continuation/handoff task, not a redesign.

Must-read docs:
- /Users/gavinzhang/ws-ai-recharge-2026/customer_assist/codes_phased_plan_customer_assist_mvp0plus_p1.md
- /Users/gavinzhang/ws-ai-recharge-2026/customer_assist/docs/assessments/Project_Status_Audit_20260513.md
- /Users/gavinzhang/ws-ai-recharge-2026/customer_assist/docs/assessments/Thread_Handoff_20260514_P1_Closeout.md
- /Users/gavinzhang/ws-ai-recharge-2026/customer_assist/docs/assessments/Section12_Decision_Matrix_20260514.md

Context baseline:
- P0-0 through P1-C implementation is complete and verified.
- Current section 12 matrix status is 1 confirmed and 18 unresolved.
- The blocking decision set is items 7, 8, 10, 11, 12, 13.

Single next objective:
- Update the section 12 decision matrix with stakeholder-confirmed outcomes for the blocking set first, then determine whether P2 planning is unlocked.

Do-not-do:
- Do not implement new features until section 12 decisions are confirmed.
- Do not expand scope beyond current architecture boundaries.

Expected completion report:
1. Updated status for items 1-19, including real owner names and decision dates where available.
2. Exact outcome for blocking items 7, 8, 10, 11, 12, 13.
3. Whether the P2 planning gate is triggered, with reasons.
4. If not triggered, the remaining blockers and the next governance meeting agenda.
```
